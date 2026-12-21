# Informe del Sprint 1 — Frontend (API simulada)

Fecha: 2026-12-21 · Rama: `sprint-1-frontend` · Fuentes: `PLAN.md`, `REVISION.md`, `VERIFICACION.md`, `issues.json`, `evidencias/`, `docs/DECISIONES.md`, `docs/proceso/CORRECCIONES.md`, `docs/proceso/BITACORA.md` y `git log main..HEAD`.

## Resumen

- Frontend Angular 21 + Ionic 8 con las 7 páginas de §11.1 (seleccionar usuario, agenda, cupo, historial, recordatorios, panel, auditoría), contra una API simulada en memoria (PLAN §1).
- 17 issues (#2–#18) con commit y evidencia en `evidencias/`. Decisiones nuevas D26–D50 (25) en `docs/DECISIONES.md`.
- Revisión: 0 críticos, 0 altos. De 8 hallazgos, 4 corregidos antes de verificar y 4 diferidos.
- Verificación: 120/120 pruebas, ESLint sin avisos, `tsc` e2e OK, build de producción sin warnings (1,36 MB). Prettier fallaba en 4 archivos y se corrigió en `5546be7`.
- Pendiente: recorrido en navegador real (tour, 768 px, contraste, demo D27 en la UI), PR a `main` (lo aprueba y fusiona el usuario) y cierre de issues en GitHub.

## Issues

| Clave | # | Título | Estado | Evidencia |
|---|---|---|---|---|
| S1-01 | 2 | Andamiaje del repositorio para el frontend | Listo en rama | `evidencias/issue-2.md` |
| S1-02 | 3 | Proyecto Ionic Angular standalone con versiones fijadas | Listo en rama | `evidencias/issue-3.md` |
| S1-03 | 4 | Contratos TypeScript `core/modelos.ts` fieles a §10 | Listo en rama | `evidencias/issue-4.md` |
| S1-04 | 5 | Generador de fixtures desde `data/` para el simulador | Listo en rama | `evidencias/issue-5.md` |
| S1-05 | 6 | API simulada en memoria (interceptor `mock-api`) | Listo en rama | `evidencias/issue-6.md` |
| S1-06 | 7 | Núcleo: servicios, interceptores y guards | Listo en rama | `evidencias/issue-7.md` |
| S1-07 | 8 | Layout: split-pane, menú por rol, reloj del sistema y pie | Listo en rama | `evidencias/issue-8.md` |
| S1-08 | 9 | Componentes compartidos | Listo en rama | `evidencias/issue-9.md` |
| S1-09 | 10 | Página Seleccionar usuario | Listo en rama | `evidencias/issue-10.md` |
| S1-10 | 11 | Página Agenda (HU1, HU2) | Listo en rama | `evidencias/issue-11.md` |
| S1-11 | 12 | Página Cupo (HU3, HU4) | Listo en rama | `evidencias/issue-12.md` |
| S1-12 | 13 | Página Historial de ofertas y exportación CSV (HU5) | Listo en rama | `evidencias/issue-13.md` |
| S1-13 | 14 | Página Recordatorios priorizados (S2) | Listo en rama | `evidencias/issue-14.md` |
| S1-14 | 15 | Página Panel de la jefa (S1, HU5) | Listo en rama | `evidencias/issue-15.md` |
| S1-15 | 16 | Página Auditoría (jefa) | Listo en rama | `evidencias/issue-16.md` |
| S1-16 | 17 | Tour guiado con Driver.js por rol | Listo; recorrido manual con capturas pendiente | `evidencias/issue-17.md` |
| S1-17 | 18 | Accesibilidad, responsive y presupuesto de build | Listo; revisión en navegador pendiente | `evidencias/issue-18.md` |

«Listo en rama» significa commit y evidencia escritos. El cierre en GitHub no se consultó (`VERIFICACION.md`).

## Decisiones tomadas

Detalle completo en `docs/DECISIONES.md`. Sprint 1 agregó D26–D50 (origen: «sprint-1» o «usuario»). H1, H4, H10 y H12 quedaron decididos (`PLAN.md`, `ESTADO.md`).

| # | Decisión (resumen) | Origen |
|---|---|---|
| D26 | Reloj inicial 16-12-2026 12:00 (-03:00); prevalece el LEEME sobre §9 | usuario |
| D27 | Guion de demo §14.7 corregido (CIT-0068, CIT-0069, PAC-052) | usuario |
| D28 | El simulador replica el flujo de demo en memoria; no es la implementación oficial | usuario |
| D29 | Versiones fijadas sin `^` (Ionic 8.8, Angular 21, ng2-charts 10, chart.js 4, driver.js 1.4) | usuario |
| D30 | Runner de pruebas: el que trae la plantilla | usuario |
| D31 | CEN-02 sin agenda, con estado vacío explicativo | sprint-1 |
| D32 | Fixtures generados por `scripts/generar_fixtures.py` (solo stdlib) | sprint-1 |
| D33 | `fechas_con_agenda` = 16, 17 y 18-12 (datos reales) | sprint-1 |
| D34 | H7 se decide en S2; `cancelaciones_sin_registro?` opcional | sprint-1 |
| D35 | Runner Vitest (`ng test --no-watch`), sin ChromeHeadless | sprint-1 / S1-02 |
| D36 | Sin Capacitor; ESLint 10; `@angular/cdk` fijado por peer de ng2-charts | sprint-1 / S1-02 |
| D37 | Simulador como clase pura (`SimuladorApi`) con interceptor delgado | sprint-1 |
| D38 | `CUPO_VENCIDO` y fechas de auditoría (`registrado_en` vs `momento_sistema`) | sprint-1 |
| D39 | Interceptores encadenados; roles en `route.data`; redirección de `rolGuard` | sprint-1 / S1-06 |
| D40 | Layout como ruta raíz; menú por rol; reloj con `Intl` en America/Santiago | sprint-1 / S1-07 |
| D41 | Componentes compartidos y formato de fechas dd-mm-aaaa | sprint-1 / S1-08 |
| D42 | `/seleccionar-usuario` fuera del layout; comodín `**` con `rutaPorRol` | sprint-1 / S1-09 |
| D43 | Agenda: `ion-select` de fecha y dos `ion-alert` encadenados (aparte de §11.4). Pendiente de aprobación en el PR | sprint-1 / S1-10 |
| D44 | Cupo: visibilidad de «Ofrecer» y avisos persistentes para los 409 | sprint-1 / S1-11 |
| D45 | Historial: BOM re-antepuesto en el Blob del CSV | sprint-1 |
| D46 | Recordatorios: orden de la API; «Confirmó» saca la cita de la lista | sprint-1 |
| D47 | Panel: enlace a `/historial` (no `/ofertas`); porcentajes es-CL. Pendiente de aprobación en el PR | sprint-1 / S1-14 |
| D48 | Auditoría: filtros, página de 50, guard de jefa | sprint-1 |
| D49 | Tour: pasos por `data-testid`, sin ejecutar acciones ni modificar datos | sprint-1 / S1-16 |
| D50 | Accesibilidad: `lang="es-CL"`, `aria-label`, tablas con scroll bajo 768 px | sprint-1 / S1-17 |

## Hallazgos de revisión

Fuente: `REVISION.md` (2026-12-21, revisión estática, sin ejecutar pruebas). Resultado: 0 críticos, 0 altos, 3 medios, 5 bajos.

**Corregidos antes de verificar**

| Id | Sev. | Hallazgo | Commit |
|---|---|---|---|
| R1 | medio | `/agenda` y `/home` sin `usuarioGuard`; se movió al padre `LayoutComponent` | `9c1d8df` |
| R2 | medio | CSV con nombre fijo `export.csv` y `<a>` fuera del DOM; ahora `ofertas_AAAA-MM-DD.csv` | `7ecb2b4` |
| R3 | medio | D43 y D47 solo estaban en DECISIONES; se registraron en HALLAZGOS para aprobar en el PR | `efee236` |
| R8 | bajo | `<canvas>` del panel sin alternativa textual; se agregaron `role="img"` y `aria-label` | `575230b` |

**Diferidos**

| Id | Hallazgo | Destino |
|---|---|---|
| R4 | Rol en `localStorage` manipulable; los guards son solo de cliente | S2: el backend valida el rol por `X-Usuario-Id` |
| R5 | Un 403 solo muestra toast | Opcional |
| R6 | Simulador y `fixtures.json` van en el bundle de producción | Opcional (`import()` dinámico) |
| R7 | `OFERTA_PENDIENTE_EXISTENTE` y `CUPO_NO_DISPONIBLE` muestran toast genérico | Opcional |

`REVISION.md` también deja para S2 prefijar con `'` los valores de `observacion` que empiecen con `=`, `+`, `-` o `@` en el CSV.

## Resultados de verificación

Fuente: `VERIFICACION.md` (2026-12-21), todos los comandos vía `scripts/resumen_pruebas.py` desde `frontend/`.

| Verificación | Resultado |
|---|---|
| ESLint (`ng lint --max-warnings 0`) | 0 avisos, exit 0 |
| Tipos e2e (`tsc -p tsconfig.e2e.json`) | OK |
| Prettier | Fallaba en 4 archivos (`layout.component.ts`, `tour/pasos.ts`, `tour/tour.service.ts`, `tour/tour.spec.ts`); corregido en `5546be7` |
| Pruebas unitarias (`ng test --no-watch`) | 17 archivos, **120 pasadas, 0 falladas** |
| Build de producción (`ng build`) | OK, sin warnings; inicial 1,36 MB (245,05 kB transferidos) |
| Fixtures reproducibles | Sin diff en `fixtures.json` tras regenerar |
| `python scripts/tareas.py ayuda` | OK: front-install, front, test-front, build-front, fixtures |
| Cobertura | No medida (sin umbral para frontend) |
| p95 y contrato `openapi.json` vs `modelos.ts` | No aplica en S1 (sin backend) |

Nota: `VERIFICACION.md` marca Prettier como «CORREGIDO» en la tabla, pero su sección «Fallas» dice «no aplicada». El commit `5546be7` confirma la corrección.

**No verificado (requiere navegador real)**

- Tour con Driver.js: capturas y que los pasos resalten los elementos correctos (#17).
- Contraste, alternativas textuales reales de los gráficos y responsive a 768 px (#18).
- Demo D27 completa en la UI con `npm start`.
- Pruebas Playwright `e2e/app.spec.ts`: no ejecutadas.
- Descarga real del CSV en el navegador (solo probada a nivel unitario).

## Uso de IA en el sprint

Fuentes: `docs/proceso/BITACORA.md`, `prompts.jsonl`, `cambios.jsonl`, `CORRECCIONES.md` y `git log`.

- **Solicitudes:** la bitácora cuenta 27. Solo 7 son del usuario: una instrucción de navegador (02:57, rama `main`, antes del sprint) y seis comandos: `/sprint-planificar 1` (modo plan), `/sprint-issues 1`, `/sprint-implementar 1`, `/revisar 1`, `/verificar 1` y `/documentar 1`. Las otras 20 son reportes de subagentes que el hook registró como solicitudes, así que la cifra de 27 no mide el trabajo del usuario.
- **Modelos por fase:** declarados en `.claude/skills/*/SKILL.md` y `.claude/agents/*.md`: planificación Opus; issues, implementación, revisión, verificación y cierre Sonnet; documentación Haiku. El log no guarda el modelo por solicitud (`docs/proceso/README.md`). Modelo efectivo usado: pendiente de verificar.
- **Ediciones:** `cambios.jsonl` tiene 6 escrituras. Dentro del repo, 4: `simulador-api.ts` y `mock-api.interceptor.ts` (agente implementador), `REVISION.md` y `VERIFICACION.md`. Las otras 2 están fuera del repo (plan y un script en scratch). Las evidencias listan más archivos de los que registró el hook. Causa: pendiente de verificar.
- **Commits:** la bitácora cuenta 29 asistidos (con trailer de Claude) y 2 del usuario, ambos previos al sprint (`98ae932`, `d632b65`).
- **Correcciones del usuario:** ninguna en `CORRECCIONES.md` (tabla vacía). Ningún commit del sprint sin trailer.
- **Errores de la IA detectados** (por revisión y verificación, no por el usuario): R1 (falta `usuarioGuard` en `/agenda` y `/home`), R2 (CSV con nombre fijo y enlace fuera del DOM), R8 (gráficos sin alternativa textual), R3 (decisiones D43 y D47 sin registro en HALLAZGOS) y Prettier en 4 archivos.
- **Validación:** pruebas escritas antes de la implementación según las evidencias de los issues #3, #6 y #7; revisión estática (`REVISION.md`); verificación por comandos (`VERIFICACION.md`).

## Pendientes para el siguiente sprint

1. Abrir el PR `sprint-1-frontend` → `main` con el checklist de `PLAN.md` §7. El usuario lo aprueba y fusiona (K2). Aprobar D43 y D47.
2. Recorrido en navegador real: tour con capturas (#17); 768 px, contraste y alternativas de gráficos (#18); demo D27 en la UI; Playwright `e2e/app.spec.ts`; descarga CSV real.
3. Cerrar los issues en GitHub con el comentario de evidencia (`/sprint-cerrar 1`). Estado: no consultado.
4. Diferidos de revisión: R4 (validación de rol en backend), R5, R6, R7 y prefijo `'` en el CSV (ver sección de hallazgos).
5. S2: retirar el simulador (D28, D37), agregar la prueba de contrato `openapi.json` vs `modelos.ts` (`PLAN.md` §6) y decidir H7 (D34).
6. Pendiente de verificar: cobertura del frontend (no medida) y el modelo efectivo por solicitud.
7. Registros de proceso: `cambios.jsonl` incompleto (causa pendiente de verificar).
