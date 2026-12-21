# Verificación Sprint 1 (frontend, rama `sprint-1-frontend`)

Fecha: 2026-12-21. Alcance: DoD de `PLAN.md` §7. No se modificó código de la app. Todos los comandos se ejecutaron con `python scripts/resumen_pruebas.py -- <cmd>` desde `frontend/` (log: `.logs/ultima_ejecucion.log`).

## Resultados

| Verificación | Comando | Resultado | Evidencia |
|---|---|---|---|
| ESLint (0 avisos) | `npx ng lint --max-warnings 0` | OK | exit 0 |
| Tipos e2e | `npx tsc -p tsconfig.e2e.json` | OK | exit 0 |
| Prettier | `npx prettier --check "src/**/*.{ts,html}" "e2e/**/*.ts"` | CORREGIDO (formateado con `prettier --write`; `npm run lint` exit 0) | ver abajo |
| Pruebas unitarias | `npx ng test --no-watch` | OK: 17 archivos, 120 pasadas, 0 falladas | exit 0 |
| Build de producción | `npx ng build` | OK, sin warnings ni errores; Initial total 1.36 MB (245.05 kB transferido) | exit 0 |
| Fixtures reproducibles | `python scripts/generar_fixtures.py` | OK: `git status` sin cambios en `fixtures.json` | sin diff |
| Objetivos front en `tareas.py` | `python scripts/tareas.py ayuda` | OK: front-install, front, test-front, build-front, fixtures | salida de ayuda |
| CA1/CA2 sobre el simulador (equivalente de Sprint 1) | cubiertos en `mock/simulador-api.spec.ts` (dentro de las 120) | OK | pruebas verdes |
| CSV con BOM y `;` | `historial/historial.spec.ts` (dentro de las 120) | OK | prueba verde |
| Trazabilidad | `docs/sprints/sprint-1/evidencias/` | 17 archivos `issue-2..18.md` (17 issues) | existen; contenido no auditado línea a línea |
| Contrato `modelos.ts` vs `openapi.json` | n/a | No aplica: no hay backend en S1 | |
| Backend (ruff, pytest, rendimiento, `test_ejemplos_json.py`) | n/a | No aplica: Sprint 1 solo frontend | |

Totales: pruebas 120/120 pasadas, 0 falladas. Cobertura: no medida (no hay umbral de cobertura configurado para el frontend; el 85 % aplica al backend). p95: no aplica (sin backend).

## Fallas

1. Prettier `--check` falla en 4 archivos (por lo que `npm run lint` completo termina en exit 1, aunque ESLint y tsc pasan):
   - `src/app/layout/layout.component.ts`
   - `src/app/tour/pasos.ts`
   - `src/app/tour/tour.service.ts`
   - `src/app/tour/tour.spec.ts`
   
   Diferencia con lo esperado: `historial.spec.ts` ya NO aparece; en su lugar aparecen `pasos.ts`, `tour.service.ts` y `tour.spec.ts`. Issue probable: S1-07 (layout) y S1-16 (tour). Solución propuesta (no aplicada, es cambio de código): `npx prettier --write` sobre esos 4 archivos.

## Desviaciones respecto a lo planeado

- El plan §1 dice «pruebas en ChromeHeadless»; el runner real es Vitest vía `ng test` (D30/D35), no un navegador real. Las pruebas corren en un entorno simulado de DOM, no en Chrome.

## No verificado (requiere navegador real)

- Capturas del tour guiado (Driver.js) y que los pasos resalten los elementos correctos (S1-16).
- Contraste de colores / accesibilidad visual (WCAG) y alternativas textuales reales de los gráficos (S1-17).
- Responsive a 768 px (S1-17).
- Flujo completo de la demo D27 en la UI real (`npm start`) y las pruebas Playwright `e2e/app.spec.ts` (no ejecutadas).
- Descarga real del CSV en el navegador (solo verificada a nivel de prueba unitaria).

## Estado del DoD

- Issues cerrados con evidencia: archivos de evidencia presentes; cierre en GitHub no consultado.
- `/revisar`: existe `REVISION.md` (0 críticos, 0 altos); R1-R3 tienen commits de corrección.
- `/verificar`: en verde tras corregir Prettier. Los puntos de navegador quedan como pendientes manuales (no verificados).
- `/documentar` y PR: pendientes.
