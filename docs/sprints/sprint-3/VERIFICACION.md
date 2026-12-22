# Verificación del Sprint 3

Fecha: 2026-12-22 · Rama `sprint-3-docs-deploy` · Producción: https://34-122-210-49.sslip.io (solo GET).

## Verificaciones técnicas

| Verificación | Comando | Resultado | Evidencia |
|---|---|---|---|
| ruff check | `python -m ruff check .` (backend) | OK | All checks passed |
| ruff format | `python -m ruff format --check .` (backend) | CORREGIDO (2026-12-22, `ruff format`; 112 archivos OK): 1 archivo sin formatear | `backend/tests/test_despliegue.py:135` (commit f5482d0, #53) |
| pytest backend | `pytest backend -m "not rendimiento" --cov=app` | OK: 344 pasadas, 0 falladas, 2 deseleccionadas | `.logs/ultima_ejecucion.log` |
| Cobertura | `--cov=app` | OK: 93 % total (umbral 85 %) | idem |
| Rendimiento | `pytest backend -m rendimiento` | OK: 2 pasadas; p95 = 45,9 ms (mediana 34,3, máx 57,3; umbral 150 ms) | `backend/tests/rendimiento/test_lista_5000.py` |
| CA1–CA5, ejemplos JSON, contrato, datos | `pytest backend/tests/aceptacion backend/tests/contrato backend/tests/datos` | OK: 16 pasadas, 0 falladas | `backend/tests/aceptacion/` |
| Frontend lint | `npm run lint` | OK | log |
| Frontend unitarias | `npm run test:unit` | OK: 151 pasadas / 20 archivos | log |
| Frontend build | `npm run build` | OK: 0 warnings; inicial 1,22 MB bruto / 236,38 kB transferido | log |
| CI de la rama | `gh run list/view` | OK: run 51033580820 (commit b719b07) verde: backend, frontend, fhir-validate, humo-compose. El run 51035064976 (HEAD e6e03a9) terminó success | gh |
| Trazabilidad | `ls docs/sprints/sprint-3/evidencias` | OK: issue-48.md a issue-58.md (11 de 11) | `docs/sprints/sprint-3/evidencias/` |

Totales: backend 344 + 2 rendimiento + 16 aceptación (incluidas en las 344) pasadas, 0 falladas; frontend 151 pasadas, 0 falladas; cobertura 93 %; p95 45,9 ms.

## Producción (solo GET)

| Verificación | Resultado | Evidencia |
|---|---|---|
| `GET /api/salud` | OK: `{"estado":"ok","bd":"ok"}` | curl |
| Raíz `/` sirve la SPA | OK: 200 text/html | curl -I |
| Cabeceras P8 | OK: CSP, HSTS, X-Frame-Options DENY, nosniff, Referrer-Policy no-referrer | curl -I |
| Redirección 80 a 443 | OK: 308 a https | curl -I http:// |
| `/api/fhir/metadata` | OK: 401 sin cabecera `X-Usuario-Id`, 200 con ella | curl |

## DoD del PLAN (sección 7)

| Criterio | Estado | Evidencia |
|---|---|---|
| Issues S3-00 a S3-10 cerrados con evidencia | FALLA | Evidencias existen (11 archivos), pero en GitHub solo #48 está cerrado; #49 a #58 siguen abiertos. Pendiente cerrarlos (`/sprint-cerrar`) |
| CI verde | OK | Ver tabla técnica; PR #59 fusionado con CI verde en `main` (run 51028945015) |
| CI requerido en `main` | FALLA | `gh api .../branches/main/protection` responde 404: `main` no está protegida (lo configura el usuario) |
| CD desplegó al menos una fusión | OK | Run Deploy 51028945149 en `main`, success (push de la fusión del PR #59) |
| URL pública HTTPS con cabeceras P8 | OK | Tabla de producción |
| `/revisar` sin críticos | OK | `docs/sprints/sprint-3/REVISION.md`; alto y 6 medios corregidos, 6 bajos diferidos (según ESTADO.md) |
| `/verificar` en verde | FALLA parcial | Todo verde salvo `ruff format --check` (1 archivo de pruebas) |
| `/documentar` ejecutado | NO VERIFICABLE | Pendiente según ESTADO.md (próximo paso tras verificar) |
| PR `sprint-3-docs-deploy` a `main` | OK con salvedad | PR #59 figura MERGED, pero la rama tiene 81 commits posteriores (correcciones de revisión) sin PR nuevo; la VM sigue la rama del sprint |

## Fallas

1. (CORREGIDA) `ruff format --check`: `backend/tests/test_despliegue.py` sin formatear (commit f5482d0, issue #53). Solución probable: `ruff format backend/tests/test_despliegue.py`. CI no lo detecta porque no ejecuta format --check, o lo omite.
2. Issues #49 a #58 abiertos pese a tener evidencia.
3. `main` sin protección de rama ni check `ci` requerido (issues #51/#53).
4. Los commits posteriores al merge del PR #59 necesitan un nuevo PR hacia `main`.
5. Nota: no se ejecutó `demo_d27.py` ni `gcloud` contra producción (según instrucción), por lo que la demo 14/14 de S3-10 no se re-verificó aquí.

Estado: NO verificado completo hasta corregir las fallas 1 a 3.

## Actualización 2026-12-22
- Falla 1 corregida: `ruff format` aplicado; `ruff check` y `ruff format --check` limpios (112 archivos), `test_despliegue.py` 15 pasadas.
- Falla 2 (issues #49–#58 abiertos): se cierran en `/sprint-cerrar` tras el PR (la skill indica no cerrar issues antes).
- Falla 3 (protección de `main`, checks `backend`, `frontend`, `humo-compose`): acción manual del usuario en GitHub (Settings > Branches).
- Aclaración: el PR #59 fue la fusión de prueba del CD (Deploy en `main` en verde); `main` quedó en e15c574. La rama va 13 commits por delante, así que se necesita un PR nuevo.
- **Aceptación del usuario (2026-12-22):** acepta avanzar a documentación con las fallas 2 (issues #49–#58 abiertos; se cierran en `/sprint-cerrar`) y 3 (protección de `main`; acción manual en GitHub) abiertas.
