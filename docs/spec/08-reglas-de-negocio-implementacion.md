## 8. Reglas de negocio → implementación

### 8.1 R1 — Máquina de estados de la cita

Definición única en `app/dominio/estados.py`:

```python
TRANSICIONES: dict[str, frozenset[str]] = {
    "agendada":   frozenset({"confirmada", "cancelada", "no_asistio"}),
    "confirmada": frozenset({"llego", "cancelada", "no_asistio"}),
    "llego":      frozenset({"atendida"}),
    "atendida":   frozenset(),
    "cancelada":  frozenset(),
    "no_asistio": frozenset(),
}
ESTADOS_OCUPANTES = frozenset({"agendada", "confirmada", "llego", "atendida"})

def validar_transicion(origen: str, destino: str) -> None:
    """Lanza ErrorNegocio('TRANSICION_INVALIDA', 409) si destino not in TRANSICIONES[origen]."""

def acciones_permitidas(estado: str) -> list[str]:
    """Lista ordenada de destinos válidos; la UI dibuja botones solo con esto."""
```

Reglas estrictas derivadas del enunciado:

- La cadena principal es lineal: `agendada → confirmada → llego → atendida`. **No** existe `agendada → llego` (decisión literal; documentar en README).
- Transición al mismo estado: inválida.
- Toda transición rechazada responde **HTTP 409** con código `TRANSICION_INVALIDA` y detalle `{estado_actual, estado_solicitado, permitidos}` (CA4).
- Toda transición aceptada inserta una fila en `historial_estado_cita` con `momento = reloj.ahora()` y el usuario.
- El backend **no** valida la hora para `llego`/`no_asistio` (el enunciado no lo exige); la UI solo muestra «No asistió» cuando `ahora >= fecha_hora` (ayuda visual, sección 11.4).
- Las transiciones se ejecutan con `SELECT ... FOR UPDATE` sobre la cita.

### 8.2 R2 — Liberación de cupo

`app/dominio/liberacion.py`:

```python
ANTICIPACION_MINIMA = timedelta(minutes=60)

def libera_cupo(estado_destino: str, fecha_hora: datetime, ahora: datetime) -> tuple[bool, str | None]:
    if estado_destino == "no_asistio":
        return False, "NO_ASISTIO_NO_LIBERA"
    if estado_destino != "cancelada":
        return False, None
    if fecha_hora - ahora >= ANTICIPACION_MINIMA:
        return True, None
    return False, "MENOS_DE_60_MIN"
```

- Exactamente 60 minutos antes → **libera**. 59 min 59 s → no libera. Cancelación después de la hora de inicio → no libera (diferencia negativa).
- Al liberar, en la **misma transacción** de la cancelación se crea la fila `cupo` con `estado='disponible'`, `liberado_en=ahora` y los datos copiados de la cita.
- Si no libera, **no** se crea cupo y no se puede ofrecer (CA3).
- La cancelación exige `motivo_cancelacion` (default `sin_informacion` si no se envía) y guarda `cancelada_en = ahora`.

### 8.3 R3 — Orden de la lista de espera

Clave de orden (única definición, `app/dominio/lista_espera.py`):

```python
def clave_orden(e) -> tuple:
    return (PRIORIDAD_ORDEN[e.prioridad],  # Alta=1, Media=2, Baja=3
            e.fecha_ingreso,               # más antigua primero
            e.paciente_id,                 # desempate determinista (decisión propia)
            e.lista_espera_id)
```

- La consulta SQL de candidatos usa `ORDER BY prioridad_orden, fecha_ingreso, paciente_id, lista_espera_id` (idéntico). Una prueba de propiedad verifica que el orden SQL coincide con `sorted(..., key=clave_orden)` sobre datos aleatorios.
- El riesgo de inasistencia **se muestra** en la lista de candidatos pero **no altera el orden** (R3 es estricta).

### 8.4 R4 — Elegibilidad de candidatos

Una entrada de `lista_espera` es **elegible** para un cupo si y solo si:

1. `estado = 'activa'`;
2. `especialidad_codigo = cupo.especialidad_codigo`;
3. `centro_id = cupo.centro_id`;
4. el paciente **no** tiene ninguna cita en estado ocupante que se solape con `[cupo.fecha_hora, cupo.fecha_hora_fin)` (en cualquier centro);
5. el paciente **no** recibió ya una oferta para este mismo cupo (cualquier respuesta) — implementa el «pasa a la siguiente» de R5;
6. el paciente **no** tiene una oferta `pendiente` en otro cupo cuyo intervalo se solape con este (evita ofrecer dos horas simultáneas a la vez).

Consulta de referencia (`servicios/cupos.py`):

```sql
SELECT le.*
FROM lista_espera le
WHERE le.estado = 'activa'
  AND le.especialidad_codigo = :esp
  AND le.centro_id = :centro
  AND NOT EXISTS (SELECT 1 FROM oferta o WHERE o.cupo_id = :cupo_id AND o.paciente_id = le.paciente_id)
  AND NOT EXISTS (SELECT 1 FROM cita c
                  WHERE c.paciente_id = le.paciente_id
                    AND c.estado IN ('agendada','confirmada','llego','atendida')
                    AND tstzrange(c.fecha_hora, c.fecha_hora_fin, '[)') && tstzrange(:ini, :fin, '[)'))
  AND NOT EXISTS (SELECT 1 FROM oferta o2 JOIN cupo k ON k.cupo_id = o2.cupo_id
                  WHERE o2.paciente_id = le.paciente_id AND o2.respuesta = 'pendiente'
                    AND o2.cupo_id <> :cupo_id
                    AND tstzrange(k.fecha_hora, k.fecha_hora_fin, '[)') && tstzrange(:ini, :fin, '[)'))
ORDER BY le.prioridad_orden, le.fecha_ingreso, le.paciente_id, le.lista_espera_id
LIMIT :limite;
```

Además se calcula `total_elegibles` (mismo `WHERE`, `COUNT(*)`) y, si `incluir_excluidos=true`, la lista de entradas activas de la misma especialidad y centro que fallan 4, 5 o 6, con `motivo_exclusion` ∈ {`TIENE_CITA_A_ESA_HORA`, `YA_OFRECIDO_EN_ESTE_CUPO`, `OFERTA_PENDIENTE_EN_CUPO_SIMULTANEO`}.

#### Texto «por qué» (motivo) — determinista

Para el candidato en posición `p` (1-based) con `n = total_elegibles`:

- Base: `«Prioridad {P}; en lista de espera desde {dd-mm-aaaa} ({d} días).»` donde `d = fecha_referencia − fecha_ingreso`.
- Si `p = 1` y `n = 1`: añadir `«Única persona elegible.»`
- Si `p = 1` y `n > 1`, comparar con el candidato 2 (`q`):
  - prioridades distintas → `«Va antes que {q.paciente_id} por prioridad clínica ({P} sobre {Q}).»`
  - misma prioridad, fechas distintas → `«Misma prioridad que {q.paciente_id}; ingresó antes ({f_p} vs {f_q}).»`
  - todo igual → `«Empata con {q.paciente_id} en prioridad y fecha; desempate por identificador.»`
- Si `p > 1`, comparar con el candidato `p−1` (`r`) con frases simétricas: `«Después de {r.paciente_id} por prioridad clínica…»`, `«Misma prioridad que {r.paciente_id}, pero ingresó después ({f_p} vs {f_r}).»`, etc.
- Si el paciente está en riesgo: añadir `«Atención: riesgo de inasistencia ({k} inasistencias en 90 días).»` (informativo).

El motivo mostrado al ofrecer se guarda como snapshot en `oferta.motivo`.

### 8.5 R5 — Flujo de ofertas

Estados del cupo:

```
disponible ──(ofrecer)──► ofreciendo ──(acepta)──► recuperado
     │                        │  ▲
     │                        │  └─(rechaza / no_contesta y hay siguiente elegible: nueva oferta automática)
     │                        └──(rechaza / no_contesta y NO hay siguiente)──► sin_candidatos
     └──(ofrecer y NO hay elegibles)──► sin_candidatos
sin_candidatos ──(ofrecer, si ahora hay elegibles)──► ofreciendo
{disponible, ofreciendo, sin_candidatos} ──(ahora >= fecha_hora)──► expirado
```

Operaciones (todas con `SELECT ... FOR UPDATE` sobre la fila `cupo`, y llamando antes a `expirar_vencidos()`):

1. **Ofrecer** (`POST /api/cupos/{id}/ofertas`): permitido si `estado ∈ {disponible, sin_candidatos}`, no hay oferta pendiente y `ahora < cupo.fecha_hora`. Toma el **primer elegible** (la secretaria no elige a otra persona: el orden es obligatorio) y crea `oferta(respuesta='pendiente', orden_en_cupo = max+1, posicion_en_lista = 1, snapshots, motivo)`. Cupo → `ofreciendo`. Si no hay elegibles: cupo → `sin_candidatos`, respuesta 200 con `oferta: null`.
2. **Responder** (`POST /api/ofertas/{id}/respuesta`): solo si `respuesta='pendiente'` (si no → 409 `OFERTA_YA_RESPONDIDA`).
   - `rechaza` / `no_contesta`: se registra la respuesta; **en la misma transacción** se crea automáticamente la oferta al siguiente elegible (cupo sigue `ofreciendo`) o, si no hay, cupo → `sin_candidatos`. (CA2)
   - `acepta`: se revalida R4(4) y R6. Si falla → 409 (`PACIENTE_CON_CITA_A_ESA_HORA` o `BOX_OCUPADO`) y la oferta **sigue pendiente** (la UI indica registrar «rechaza» con observación). Si pasa: se registra la respuesta; se crea la cita `REC-{nextval:06d}` con `origen='recuperada'`, `estado='confirmada'` (la persona confirmó por teléfono), mismos centro/profesional/box/especialidad/hora/duración, `tipo_consulta_codigo` copiado de la cita de origen, `cupo_origen_id`; se inserta `historial_estado_cita (NULL → confirmada, observacion='Cupo recuperado #{cupo_id}')`; la entrada de lista de espera pasa a `estado='asignada'`, `asignada_cupo_id`; cupo → `recuperado`, `cerrado_en=ahora`, `cita_recuperada_id`.
3. **Expirar** (`expirar_vencidos(ahora)`): para todo cupo con `estado ∈ {disponible, ofreciendo, sin_candidatos}` y `fecha_hora <= ahora`: oferta pendiente → `respuesta='expirada'`, `respondida_en=ahora`, `respondida_por=NULL`; cupo → `expirado`, `cerrado_en=ahora`. Se invoca al inicio de: `GET /api/agenda`, `GET /api/cupos*`, `POST /api/cupos/{id}/ofertas`, `POST /api/ofertas/{id}/respuesta`, `GET /api/panel/*`.
4. **Inmutabilidad:** no existe endpoint de borrado ni edición de ofertas. La BD lo refuerza con triggers (sección 7). Un intento directo de `DELETE`/`UPDATE` indebido debe fallar (prueba en 14).

Una cita recuperada que luego se cancela con ≥ 60 min genera un **nuevo** cupo (otra fila) siguiendo el mismo flujo.

### 8.6 R6 — Box sin solape

- Restricción de exclusión `cita_box_sin_solape` (sección 7): misma `centro_id` + `box` + intervalos `[inicio, fin)` solapados, solo entre estados ocupantes. Citas consecutivas (10:00–10:30 y 10:30–11:00) **sí** se permiten.
- El servicio verifica antes de insertar/reactivar y responde 409 `BOX_OCUPADO`; si aun así la BD rechaza (carrera), se captura `IntegrityError`/`ExclusionViolation` con nombre de constraint `cita_box_sin_solape` y se traduce a 409 `BOX_OCUPADO`.

### 8.7 R7 — Riesgo de inasistencia

- `fecha_referencia` = fecha local del reloj del sistema (sección 9), salvo que un endpoint reciba `fecha_referencia` explícita.
- Ventana: `[fecha_referencia − 90 días, fecha_referencia]`, **ambos extremos inclusive**. Para 2026-12-16 la ventana es 2026-09-17 … 2026-12-16.
- Eventos: unión (con eliminación de duplicados por `(paciente_id, fecha)`) de:
  - `historial_asistencia` con `estado_final='no_asistio'`;
  - `cita` con `estado='no_asistio'` (fecha local de `fecha_hora`).
- `en_riesgo = conteo >= 2`.
- Cálculo en lote (una sola consulta para todos los pacientes de una vista; prohibido N+1):

```sql
WITH eventos AS (
  SELECT paciente_id, fecha FROM historial_asistencia
   WHERE estado_final = 'no_asistio' AND fecha BETWEEN :ini AND :ref AND paciente_id = ANY(:ids)
  UNION
  SELECT paciente_id, (fecha_hora AT TIME ZONE 'America/Santiago')::date FROM cita
   WHERE estado = 'no_asistio' AND paciente_id = ANY(:ids)
     AND (fecha_hora AT TIME ZONE 'America/Santiago')::date BETWEEN :ini AND :ref
)
SELECT paciente_id, COUNT(*) AS inasistencias, ARRAY_AGG(fecha ORDER BY fecha) AS fechas
FROM eventos GROUP BY paciente_id;
```

- Objeto devuelto en la API: `{"en_riesgo": bool, "inasistencias_90d": int, "fechas": ["2026-10-05", "2026-11-20"], "fecha_referencia": "2026-12-16"}`.
- CA5: PAC-052 con inasistencias el 05-10 y 20-11 → al abrir la agenda del 16-12 aparece con la marca.

---

