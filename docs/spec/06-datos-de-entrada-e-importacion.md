## 6. Datos de entrada e importación

### 6.1 Archivos y columnas esperadas

Copiar los archivos entregados a `data/` **sin modificarlos**.

| Archivo | Columnas esperadas (según enunciado) |
|---|---|
| `agenda.csv` (~150 citas, 3 días) | `cita_id`, `fecha_hora`, `duracion_min`, `profesional_id`, `box`, especialidad (nombre) y su código, tipo de consulta, `paciente_id`, tipo de identificador, `estado` |
| `lista_espera.csv` (~40 personas) | `paciente_id`, especialidad y su código, `prioridad` (Alta/Media/Baja), `fecha_ingreso`, `centro_id` |
| `centros.csv` (2 centros) | centro, código DEIS (inventado), región, comuna |
| `historial_asistencia.csv` (6 meses) | `paciente_id`, `fecha`, estado final |
| `ejemplos_aceptacion.json` | casos de CA1–CA5 con resultado esperado |
| `CODIGOS_N231.md` | códigos NT N°231: especialidad, consulta clínica, tipo de identificador, región, comuna |
| `LEEME.txt` | aviso de datos ficticios, diccionario de columnas, fecha de referencia 16-12-2026 |

### 6.2 ⛔ PUNTO DE VERIFICACIÓN DE DATOS (Fase 1, antes de escribir el importador)

1. Leer `LEEME.txt`, `CODIGOS_N231.md`, los encabezados y 5 filas de cada CSV, y la estructura completa de `ejemplos_aceptacion.json`.
2. Escribir en `app/importador/mapeo_columnas.py` el mapeo **nombre real de columna → campo interno** de cada archivo. Ningún otro módulo debe usar nombres de columna de los CSV.
3. Determinar el **centro de cada cita** (necesario para R4 y para R6 por centro). Reglas, en este orden:
   - (a) si `agenda.csv` tiene columna de centro → usarla;
   - (b) si `LEEME.txt` documenta cómo derivarlo (p. ej., prefijo de `box` o de `profesional_id`) → aplicar esa regla y citarla en `README › Decisiones`;
   - (c) **si no se puede derivar con certeza: DETENERSE y preguntar al usuario.** No inventar una asignación.
4. Verificar los valores reales de `estado` en `agenda.csv` y de estado final en `historial_asistencia.csv`, y los formatos de fecha. Si aparece un valor que no se puede mapear inequívocamente a la tabla de 6.4: **DETENERSE y preguntar.**
5. Registrar en `README › Decisiones` el resultado de esta verificación.

### 6.3 Catálogos NT N°231 (S3)

- Parsear `CODIGOS_N231.md` (tablas Markdown) con `catalogos_n231.py` y generar `app/semillas/catalogos_n231.json` con la forma:
  ```json
  {
    "especialidad":       [{"codigo": "...", "glosa": "..."}],
    "tipo_consulta":      [{"codigo": "...", "glosa": "..."}],
    "tipo_identificador": [{"codigo": "...", "glosa": "..."}],
    "region":             [{"codigo": "...", "glosa": "..."}],
    "comuna":             [{"codigo": "...", "glosa": "...", "region_codigo": "..."}]
  }
  ```
  Si el parseo automático no es fiable por el formato del archivo, generar el JSON una sola vez a partir del archivo, revisarlo y versionarlo; el JSON versionado es la semilla oficial. Los códigos se copian **sin modificaciones** (como texto, preservando ceros a la izquierda).
- La tabla `especialidad` usa el **código oficial N°231 como clave primaria** y es referenciada por FK desde `cita`, `cupo` y `lista_espera`.
- El importador **rechaza** (y reporta) cualquier fila cuyo código de especialidad no exista en el catálogo. Si el código en el CSV no coincide con el catálogo pero el nombre sí, **no** corregir automáticamente: reportar.

### 6.4 Normalización

| Dato | Regla |
|---|---|
| Fechas-hora de agenda | Aceptar ISO (`2026-12-16T10:00`, `2026-12-16 10:00`) o `dd-mm-aaaa HH:MM`. Si viene sin offset, localizar en `America/Santiago`. |
| Fechas sin hora | Aceptar `YYYY-MM-DD` o `dd-mm-aaaa`. |
| Estados de cita | minúsculas, sin tildes, espacios→`_`: `agendada`, `confirmada`, `llego` (acepta «llegó»), `atendida`, `cancelada`, `no_asistio` (acepta «no asistió», «no_asistió», «no-asistio»). |
| Prioridad | `Alta`, `Media`, `Baja` (insensible a mayúsculas/tildes) → se guarda con mayúscula inicial. |
| Estado final del historial | Mismo normalizador que estados de cita. |
| IDs | Se guardan como texto, recortando espacios. |

### 6.5 Comportamiento del importador

Comando: `python -m app.cli importar --dir ../data [--reset]`.

Orden: catálogos → centros → pacientes → profesionales (derivados de agenda) → citas → lista de espera → historial → usuarios semilla → reloj inicial.

- Las citas se insertan **tal como vienen** (sin pasar por la máquina de estados), con `origen='importada'`, `fecha_hora_fin = fecha_hora + duracion_min`.
- Citas importadas en estado `cancelada` **no generan cupo** (no hay registro del momento de cancelación). Decisión documentada.
- Si una cita importada viola R6 (solape de box con otra cita en estado ocupante), **no se inserta** y se reporta.
- Filas inválidas se omiten y se reportan; el importador **nunca** aborta por una fila individual.
- Al terminar imprime y guarda `data/reporte_importacion.json`:
  ```json
  {"archivo": {"leidas": 0, "insertadas": 0, "rechazadas": [{"fila": 12, "motivo": "..."}]}}
  ```
- `--reset`: ejecuta `alembic downgrade base && alembic upgrade head` antes de importar (necesario porque las ofertas no pueden borrarse, ver R5).
- Idempotencia: sin `--reset`, si ya hay datos importados, el comando termina con error explicativo y no modifica nada.

---

