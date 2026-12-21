# Evidencia issue #26 (S2-07)

## Qué se hizo
`GET /api/agenda` (defaults de §10.4, agrupación por profesional o box, resumen, riesgo R7 en lote, `acciones_permitidas`, `cupo`), `GET /api/citas/{id}`, `GET /api/citas/{id}/historial` y `POST /api/citas/{id}/transiciones` (R1 con `SELECT … FOR UPDATE`, historial por transición, cancelación con motivo por defecto `sin_informacion`, `cancelada_en` y creación del cupo en la misma transacción cuando R2 libera). `expirar_vencidos()` se invoca al inicio de la agenda.

## Archivos
`backend/app/api/rutas_agenda.py`, `backend/app/servicios/{agenda,citas,riesgo,cupos}.py`, `backend/app/main.py`; pruebas `tests/integracion/{test_agenda,test_api_transiciones,test_cancelacion_cupo}.py` y `tests/aceptacion/test_criterios_aceptacion.py` (CA3, CA4, CA5).

## Pruebas
`pytest -m "not rendimiento"`: 198 passed; `ruff check` y `ruff format` limpios en lo tocado. La agenda usa 4 consultas SQL (usuario, expiración, citas, riesgo; contador de eventos SQLAlchemy). Flujo completo deja 3 filas de historial (D65).

## Decisiones
D75 (en `docs/DECISIONES.md`).

Resumen para cierre: Agenda, historial y transiciones R1 con bloqueo de fila y cancelación con cupo R2; la agenda usa 4 consultas SQL y el flujo deja 3 filas de historial (D65).
