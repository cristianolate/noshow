# Evidencia issue #32 (S2-13): fachada FHIR R4 de solo lectura

## Qué se hizo
- `app/fhir/`: `sistemas.py`, `mapeos.py` (tablas de estado de cita, cupo, oferta, lista de espera y prioridad), `convertidores.py` (11 recursos), `consultas.py` (búsquedas, paginación, registro de tipos), `capability.py`, `outcome.py`.
- `api/rutas_fhir.py`: `/api/fhir/metadata`, búsqueda y lectura por id de cada tipo; `AuditEvent` solo jefa; parámetros desconocidos → 400 `not-supported`; 406 por `Accept`/`_format`; `application/fhir+json`.
- `errores.py`: bajo `/api/fhir` los errores (401/403/404/405/422) salen como `OperationOutcome`.

## Archivos
`backend/app/fhir/*`, `backend/app/api/rutas_fhir.py`, `backend/app/errores.py`, `backend/app/main.py`, `backend/tests/fhir/*`.

## Pruebas
`tests/fhir`: 24 passed (mapeos, validación con `fhir.resources.R4B`, API, coherencia D56 con 2 Task y PAC-052). Suite completa `-m "not rendimiento"`: 293 passed. `ruff check` y `ruff format`: limpios.

## Decisiones
D85, D86, D87 (`docs/DECISIONES.md`).

## Commits
66b7728

Resumen para cierre: Fachada FHIR R4 de solo lectura con 11 tipos de recurso validados con `fhir.resources.R4B`; 24 pruebas FHIR en verde, incluida la coherencia D56.
