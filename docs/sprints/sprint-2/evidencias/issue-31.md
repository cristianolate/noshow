# Evidencia issue #31 (S2-12): auditoría

## Qué se hizo
- `MiddlewareAuditoria`: un evento por request a `/api/*` (también errores), salvo las 4 exclusiones de §22.7. Escritura en transacción separada mediante `EscritorAuditoria` inyectable (D60): `EscritorSesionPropia` en producción, `EscritorSavepoint` en pruebas.
- `auditar()` en los servicios (Patient expuestos; Appointment, Slot y Task tocados); máx. 500 con `entidades_truncadas`.
- `GET /api/auditoria` (solo jefa): filtros `desde`, `hasta`, `usuario_id`, `paciente_id` (`entidades @>`), `accion`, paginación, orden `registrado_en DESC`.

## Archivos
`backend/app/auditoria.py`, `middleware_auditoria.py`, `servicios/auditoria.py`, `api/rutas_auditoria.py`, `main.py`, `seguridad.py`, servicios (citas, cupos, ofertas, historial_ofertas, recordatorios), `tests/conftest.py`, `tests/integracion/test_auditoria.py`; ajuste del conteo de consultas en `test_agenda.py` y `test_historial_ofertas.py` (se ignora el INSERT de auditoría).

## Pruebas
`pytest -m "not rendimiento"`: 269 passed. `ruff check` y `ruff format`: limpios.

## Decisiones
D84 (en `docs/DECISIONES.md`).

Resumen para cierre: Auditoría con un evento por request en transacción separada (D60) y `GET /api/auditoria` solo para la jefa; 269 pruebas en verde en esa corrida.
