# Evidencia — #30 [S2-11] Recordatorios priorizados y panel de la jefa

## Qué se hizo
- `GET/POST /api/recordatorios` (§13): solo citas `agendada`, fecha por defecto = día siguiente a la referencia, orden `en_riesgo DESC, inasistencias_90d DESC, fecha_hora, cita_id`, `prioridad_recordatorio`, `motivo`, `ultimo_recordatorio`. `confirma` sobre `agendada` reutiliza `citas.transicionar` (R1, con historial); sobre otro estado solo registra.
- `GET /api/panel/resumen` y `/serie-diaria` (§12) con D55 (`cancelaciones_tardias` solo con `cancelada_en`; nuevo KPI `cancelaciones_sin_registro` que no suma a horas, minutos ni causas). Ambos llaman a `expirar_vencidos`.
- `GET /api/pacientes/{id}/riesgo` y riesgo en lote (una consulta; sin N+1, verificado con contador de sentencias).
- Permisos: secretaria 403 en panel; jefa 403 al registrar recordatorio.

## Archivos
`backend/app/servicios/panel.py`, `backend/app/servicios/recordatorios.py`, `backend/app/api/rutas_panel.py`, `backend/app/main.py`; pruebas `backend/tests/integracion/test_panel.py`, `test_recordatorios.py`.

## Pruebas
14 pruebas nuevas (escenario manual con valores exactos para cada KPI, serie con ceros, permisos, N+1). Suite completa: 263 passed. `ruff check` y `ruff format` limpios. Nota: se ejecuta desde `backend/` con el Python del venv.

## Decisiones
D81, D82, D83 (en `docs/DECISIONES.md`).

Resumen para cierre: Recordatorios §13 y panel §12 con `cancelaciones_sin_registro` (D55) y riesgo por paciente sin N+1; 263 pruebas en verde en esa corrida.
