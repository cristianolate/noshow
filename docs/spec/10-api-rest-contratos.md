## 10. API REST (contratos)

Prefijo: `/api`. JSON UTF-8. Documentación automática en `/api/docs` (Swagger) y `/api/openapi.json`.

### 10.1 Errores (formato único)

```json
{"error": {"codigo": "TRANSICION_INVALIDA", "mensaje": "No se puede pasar de 'atendida' a 'no_asistio'.", "detalle": {"estado_actual": "atendida", "estado_solicitado": "no_asistio", "permitidos": []}}}
```

| HTTP | Códigos |
|---|---|
| 401 | `USUARIO_REQUERIDO`, `USUARIO_INVALIDO` |
| 403 | `ROL_NO_AUTORIZADO` |
| 404 | `NO_ENCONTRADO` |
| 409 | `TRANSICION_INVALIDA`, `BOX_OCUPADO`, `CUPO_NO_DISPONIBLE`, `CUPO_VENCIDO`, `OFERTA_PENDIENTE_EXISTENTE`, `OFERTA_YA_RESPONDIDA`, `PACIENTE_CON_CITA_A_ESA_HORA`, `RELOJ_NO_EDITABLE`, `OFERTA_INMUTABLE` |
| 422 | validación de esquema (formato FastAPI, envuelto en el formato único con código `VALIDACION`) |

### 10.2 Usuario actual (sin login real)

- Todas las rutas salvo `GET /api/salud` y `GET /api/usuarios` exigen cabecera `X-Usuario-Id: <int>` de un usuario activo.
- Semilla `app/semillas/usuarios.json` (nombres ficticios):

| usuario_id | nombre | rol | centro_id |
|---|---|---|---|
| 1 | Carolina Muñoz | secretaria | 1er centro de `centros.csv` |
| 2 | Javiera Soto | secretaria | 2º centro de `centros.csv` |
| 3 | Patricia Rojas | jefa | NULL (todos) |

Matriz de permisos:

| Recurso | secretaria | jefa |
|---|---|---|
| Agenda, citas, cupos, candidatos, ofertas (lectura) | ✅ | ✅ |
| Transiciones de cita, ofrecer, responder oferta, registrar recordatorio | ✅ | ❌ 403 |
| Panel (`/api/panel/*`) | ❌ 403 | ✅ |
| Reloj (GET/PUT) | ✅ | ✅ |

### 10.3 Sistema, usuarios, catálogos

- `GET /api/salud` → `{"estado": "ok", "bd": "ok"}`
- `GET /api/usuarios` → `[{"usuario_id": 1, "nombre": "Carolina Muñoz", "rol": "secretaria", "centro_id": "..."}]`
- `GET /api/sistema/reloj` → `{"ahora": "...", "fecha_referencia": "2026-12-16", "modo": "simulado", "editable": true}`
- `PUT /api/sistema/reloj` body `{"ahora": "<ISO>"}` → mismo objeto.
- `POST /api/sistema/reloj/reiniciar` → mismo objeto.
- `GET /api/catalogos` →
  ```json
  {"centros": [{"centro_id": "...", "nombre": "...", "codigo_deis": "...", "region": {"codigo": "...", "glosa": "..."}, "comuna": {"codigo": "...", "glosa": "..."}}],
   "especialidades": [{"codigo": "...", "glosa": "..."}],
   "estados_cita": [{"valor": "agendada", "etiqueta": "Agendada"}],
   "motivos_cancelacion": [{"valor": "paciente_avisa", "etiqueta": "Paciente avisa"}],
   "fechas_con_agenda": ["2026-12-15", "2026-12-16", "2026-12-17"]}
  ```

### 10.4 Agenda (HU1)

`GET /api/agenda?fecha=YYYY-MM-DD&centro_id=...&agrupar_por=profesional|box`

- `fecha` default: fecha de referencia. `centro_id` default: centro del usuario; si es NULL, el primero. `agrupar_por` default `profesional`.
- Incluye **todas** las citas del día (todos los estados), ordenadas por `fecha_hora`, luego `cita_id`.

```json
{
  "fecha": "2026-12-16", "centro_id": "C1", "agrupado_por": "profesional",
  "ahora": "2026-12-16T09:12:00-03:00", "fecha_referencia": "2026-12-16",
  "resumen": {"total": 52, "por_estado": {"agendada": 20, "confirmada": 10, "llego": 3, "atendida": 12, "cancelada": 4, "no_asistio": 3},
              "cupos_abiertos": 2, "pacientes_en_riesgo": 5},
  "grupos": [
    {"clave": "PROF-07", "etiqueta": "PROF-07 · Cardiología",
     "citas": [{
       "cita_id": "CIT-0031", "fecha_hora": "2026-12-16T10:00:00-03:00", "fecha_hora_fin": "2026-12-16T10:30:00-03:00",
       "duracion_min": 30, "profesional_id": "PROF-07", "box": "B3", "centro_id": "C1",
       "especialidad": {"codigo": "...", "glosa": "Cardiología"},
       "tipo_consulta": {"codigo": "...", "glosa": "..."},
       "paciente": {"paciente_id": "PAC-052", "tipo_identificador": {"codigo": "...", "glosa": "..."}},
       "estado": "agendada", "origen": "importada",
       "riesgo_inasistencia": {"en_riesgo": true, "inasistencias_90d": 2, "fechas": ["2026-10-05", "2026-11-20"], "fecha_referencia": "2026-12-16"},
       "acciones_permitidas": ["confirmada", "cancelada", "no_asistio"],
       "cupo": null
     }]}
  ]
}
```

- `cupo` (si la cita generó cupo): `{"cupo_id": 12, "estado": "ofreciendo"}`.

### 10.5 Citas (HU2)

- `GET /api/citas/{cita_id}` → objeto cita (mismo formato que en agenda).
- `GET /api/citas/{cita_id}/historial` → `[{"estado_origen": "agendada", "estado_destino": "confirmada", "momento": "...", "usuario": {"usuario_id": 1, "nombre": "..."}, "observacion": null}]`
- `POST /api/citas/{cita_id}/transiciones`
  - Body: `{"estado_destino": "cancelada", "motivo_cancelacion": "enfermedad", "observacion": "Llamó a las 8:10"}` (`motivo_cancelacion` solo aplica a `cancelada`; se ignora en otros destinos).
  - 200:
    ```json
    {"cita": { ... },
     "cupo_liberado": true,
     "cupo": {"cupo_id": 12, "estado": "disponible"},
     "motivo_no_liberado": null}
    ```
    Con cancelación a 30 min: `cupo_liberado=false`, `cupo=null`, `motivo_no_liberado="MENOS_DE_60_MIN"`. Con `no_asistio`: `motivo_no_liberado="NO_ASISTIO_NO_LIBERA"`. Otros destinos: ambos `null`/`false`.
  - 409 `TRANSICION_INVALIDA` (CA4).

### 10.6 Cupos

- `GET /api/cupos?fecha=&centro_id=&estado=` → `[{"cupo_id": 12, "cita_origen_id": "...", "fecha_hora": "...", "duracion_min": 30, "profesional_id": "...", "box": "...", "especialidad": {...}, "estado": "ofreciendo", "ofertas_realizadas": 1, "oferta_pendiente": {"oferta_id": 5, "paciente_id": "PAC-022"}}]`
- `GET /api/cupos/{id}` → cupo + `ofertas` (todas, por `orden_en_cupo`) + `oferta_pendiente` + `cita_recuperada` (si existe).

### 10.7 Candidatos (HU3)

`GET /api/cupos/{id}/candidatos?limite=20&incluir_excluidos=false`

```json
{
  "cupo": {"cupo_id": 12, "estado": "disponible", "...": "..."},
  "criterio_orden": "Prioridad clínica (Alta > Media > Baja); a igual prioridad, fecha de ingreso más antigua; desempate: identificador del paciente.",
  "total_elegibles": 3,
  "candidatos": [
    {"posicion": 1, "lista_espera_id": 7, "paciente_id": "PAC-022", "prioridad": "Alta",
     "fecha_ingreso": "2026-11-28", "dias_en_espera": 18,
     "riesgo_inasistencia": {"en_riesgo": false, "inasistencias_90d": 0, "fechas": [], "fecha_referencia": "2026-12-16"},
     "motivo": "Prioridad Alta; en lista de espera desde 28-11-2026 (18 días). Misma prioridad que PAC-014; ingresó antes (28-11-2026 vs 01-12-2026)."}
  ],
  "excluidos": []
}
```

Si el cupo está `recuperado` o `expirado`: 200 con `candidatos: []` y `total_elegibles: 0`.

### 10.8 Ofrecer

`POST /api/cupos/{id}/ofertas` (body vacío o `{"observacion": "..."}`)

- 201: `{"oferta": {oferta completa}, "cupo": {...}}`
- 200 sin elegibles: `{"oferta": null, "cupo": {"estado": "sin_candidatos", ...}}`
- 409: `CUPO_NO_DISPONIBLE` (recuperado/expirado), `CUPO_VENCIDO` (`ahora >= fecha_hora`), `OFERTA_PENDIENTE_EXISTENTE`.

Oferta completa:
```json
{"oferta_id": 5, "cupo_id": 12, "paciente_id": "PAC-022", "lista_espera_id": 7, "orden_en_cupo": 1,
 "prioridad": "Alta", "fecha_ingreso": "2026-11-28", "motivo": "...",
 "ofrecida_en": "...", "ofrecida_por": {"usuario_id": 1, "nombre": "Carolina Muñoz"},
 "respuesta": "pendiente", "respondida_en": null, "respondida_por": null, "observacion": null}
```

### 10.9 Responder oferta (HU4)

`POST /api/ofertas/{id}/respuesta` body `{"respuesta": "acepta|rechaza|no_contesta", "observacion": "opcional"}`

200:
```json
{"oferta": {...respondida...},
 "cupo": {...},
 "siguiente_oferta": {...} | null,
 "cita_creada": {...} | null}
```

### 10.10 Historial de ofertas (HU5)

- `GET /api/ofertas?desde=&hasta=&centro_id=&especialidad_codigo=&respuesta=&paciente_id=&pagina=1&tamano=50` → `{"total": 123, "pagina": 1, "tamano": 50, "items": [{oferta completa + "cupo": {fecha_hora, profesional_id, box, especialidad}}]}` ordenado por `ofrecida_en DESC, oferta_id DESC`. Filtros de fecha sobre la fecha local de `ofrecida_en`.
- `GET /api/ofertas/export.csv` (mismos filtros, sin paginación): CSV UTF-8 con BOM, separador `;`, columnas: `oferta_id;cupo_id;fecha_cupo;hora_cupo;especialidad_codigo;especialidad;profesional_id;box;paciente_id;prioridad;fecha_ingreso;orden_en_cupo;ofrecida_en;ofrecida_por;respuesta;respondida_en;respondida_por;observacion`.

### 10.11 Panel, riesgo y recordatorios

- `GET /api/panel/resumen` y `GET /api/panel/serie-diaria`: sección 12.
- `GET /api/pacientes/{paciente_id}/riesgo?fecha_referencia=` → objeto de riesgo.
- `GET /api/recordatorios` y `POST /api/recordatorios`: sección 13.

### 10.12 Auditoría y FHIR

- `GET /api/auditoria?desde=&hasta=&usuario_id=&paciente_id=&accion=&pagina=&tamano=` (solo jefa): eventos de `evento_auditoria`, orden `registrado_en DESC`. El filtro `paciente_id` busca con `entidades @> '[{"tipo":"Patient","id":"..."}]'`.
- Fachada FHIR R4 bajo `/api/fhir/*`: sección 22.5.
- Matriz de permisos ampliada: `/api/fhir/*` lectura para ambos roles, salvo `/api/fhir/AuditEvent` y `/api/auditoria` (solo jefa).

---

