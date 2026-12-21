# Verificación del Sprint 2 (backend + integración) — 2026-12-21

Rama `sprint-2-backend`. Ejecutado con el Python del venv (`backend/.venv/Scripts/python.exe`) vía `scripts/resumen_pruebas.py`. Log completo: `.logs/ultima_ejecucion.log`.

| Verificación | Comando | Resultado | Evidencia |
|---|---|---|---|
| Lint backend | `ruff check backend` | OK, sin errores | salida "All checks passed!" |
| Formato backend | `ruff format --check backend` | OK | exit 0 |
| Pruebas backend + cobertura | `pytest -m "not rendimiento" --cov=app` | 303 pasadas, 0 falladas, 2 deseleccionadas (rendimiento), 14 warnings (deprecación de httpx/starlette y alembic, no de la app) | cobertura total `app` 93 % |
| Umbral dominio + servicios | `coverage report --include="app/dominio/*,app/servicios/*" --fail-under=85` | 97 % (689 sentencias, 18 sin cubrir), umbral cumplido | `evidencias/issue-35.md` |
| Rendimiento | `pytest -m rendimiento` | 2 pasadas, 0 falladas; p95 = 53,2 ms (mediana 42,5, máx. 56,3) < 150 ms | `evidencias/issue-33.md` (medición previa 64,4 ms) |
| Criterios de aceptación CA1–CA5 y `test_ejemplos_json.py` | `pytest tests/aceptacion tests/contrato` | 16 pasadas (incluye contrato), 0 falladas, sin skips | `backend/tests/aceptacion/` |
| N+1 (6 endpoints) | incluido en la suite (`tests/integracion/test_consultas_n1.py`) | pasa; conteo igual con 3 y 15 filas | `evidencias/issue-35.md` |
| Contrato `modelos.ts` vs `/api/openapi.json` | `pytest tests/contrato` (D62) | 3 pasadas; además `GET /api/openapi.json` responde | `tests/contrato/test_contrato_frontend.py` |
| Lint frontend | `npm run lint` (en `frontend/`) | OK, sin hallazgos | exit 0 |
| Pruebas unitarias frontend | `npm run test:unit` | 16 archivos, 104 pasadas, 0 falladas | salida de Vitest |
| Build de producción | `npm run build` | OK; sin warnings ni errores de presupuesto; inicial 1,22 MB bruto / 232,61 kB transferido | salida de build |
| Guion D27 contra la API real | `demo_d27.py http://localhost:8001/api` (API en puerto 8001, BD dev reimportada antes y después) | 14/14 pasos OK, "TODO OK" | `evidencias/issue-34.md` |
| Trazabilidad | `evidencias/issue-20.md` … `issue-35.md` | 16 archivos, todos con contenido (S2-01 a S2-16) | `docs/sprints/sprint-2/evidencias/` |

## Totales
- Backend: 303 pasadas / 0 falladas (+2 de rendimiento pasadas). Frontend: 104 pasadas / 0 falladas.
- Cobertura: 93 % total `app`; 97 % en dominio + servicios (umbral 85 %).
- p95 candidatos con 5.000 en lista: 53,2 ms (umbral 150 ms).

## Definición de terminado (PLAN §7)
- [ ] Issues S2-01…S2-16 cerrados: la evidencia existe (16/16), pero en GitHub los issues siguen abiertos (se cierran con el PR).
- [x] `/revisar` sin críticos abiertos: `REVISION.md` tiene 0 críticas; las 2 altas están resueltas (D92) o aceptadas (D93). Las 7 medias y 6 bajas siguen pendientes de decisión del usuario.
- [x] `/verificar` en verde (este documento).
- [x] Cobertura ≥ 85 % en dominio y servicios.
- [ ] `/documentar` pendiente.
- [ ] PR `sprint-2-backend` → `main` pendiente.

## Fallas
Ninguna.

## Limitaciones
- No hubo recorrido manual en navegador (ni del tour D49) con la API real: no hay navegador automatizable; el demo D27 se verificó por HTTP contra la API.
- Puerto 8000 ocupado por Manager.exe; la API se levantó en el 8001 y se detuvo al terminar.
- La verificación reimportó la BD de desarrollo (`--reset`); queda en estado inicial.
- Los warnings de pytest son de dependencias (httpx/starlette, alembic).
