## 13. Recordatorios priorizados (S2)

`GET /api/recordatorios?fecha=YYYY-MM-DD&centro_id=`

- `fecha` default: día siguiente a la fecha de referencia (si no hay citas ese día, la UI permite elegir otra).
- Incluye citas del día en estado **`agendada`** (las `confirmada` ya no requieren recordatorio).
- Orden: `en_riesgo DESC`, `inasistencias_90d DESC`, `fecha_hora ASC`, `cita_id ASC`.
- Cada ítem: datos de la cita + `riesgo_inasistencia` + `prioridad_recordatorio` (1..n) + `motivo` (p. ej. «Riesgo de inasistencia: 2 inasistencias en 90 días» / «1 inasistencia en 90 días» / «Sin inasistencias recientes») + `ultimo_recordatorio` (`{resultado, registrado_en, usuario}` o null).

`POST /api/recordatorios` body `{"cita_id": "...", "resultado": "confirma|no_contesta|mensaje_dejado", "observacion": "..."}`:
- Inserta fila en `recordatorio` (simulado: no se envía nada).
- Si `resultado='confirma'` y la cita está `agendada`: ejecuta la transición `agendada → confirmada` (mismo servicio de R1, con historial). Si la cita ya no está `agendada`, registra el recordatorio igualmente y no transiciona.
- 201: `{"recordatorio": {...}, "cita": {...}}`.

UI: lista ordenada con número de prioridad, badge de riesgo, hora, paciente, especialidad, último intento; botones «Confirmó», «No contestó», «Dejé mensaje». Leyenda superior: «Orden: primero pacientes con riesgo de inasistencia, luego por cantidad de inasistencias recientes y hora de la cita. No se envían mensajes reales.»

---

