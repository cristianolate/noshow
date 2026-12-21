# Plan del Sprint 1 — Frontend (contract-first, API simulada)

Fecha: 2026-12-21 · Modelo: Opus (modo Plan) · Rama: `sprint-1-frontend` (se crea desde `main`, que ya tiene el PR #1 fusionado)

## Contexto
El usuario pidió desarrollar primero el frontend y después el backend (K1, H12). La SPA Angular + Ionic de §11 tiene que andar completa con `npm start` contra una **API simulada en memoria** que cumpla exactamente los contratos de §10. Así, en el Sprint 2 basta con apagar el simulador (`environment.useMock=false`). Todavía no existe `frontend/`. Al aprobar el plan se generan `PLAN.md`, `issues.json`, las decisiones D26 en adelante y se actualiza `ESTADO.md`.

## 1. Objetivo y criterio de término
- `python scripts/tareas.py front-install && python scripts/tareas.py front` levanta la app en :8100 desde Git Bash, sin backend.
- Las 7 rutas de §11.1 funcionan con guards por rol. El guion de demo corregido (D27) se recorre entero en la UI con el simulador.
- `npm run build` (producción) sale sin errores ni warnings de presupuesto, y las pruebas de §14.6 pasan en ChromeHeadless.

## 2. Decisiones (respondidas por el usuario) → `docs/DECISIONES.md`
| # | Decisión | Hallazgo |
|---|---|---|
| D26 | `RELOJ_INICIAL = 2026-12-16T12:00:00-03:00` (LEEME prevalece sobre el 08:00 de §9), en el simulador y en el backend | H1 → decidido |
| D27 | Guion de demo §14.7 corregido: reloj 16-12 12:00 → cancelar **CIT-0068** (17-12 10:00, PROF-01, Cardiología) → libera → candidatos PAC-022, PAC-014 → ofrecer → PAC-022 rechaza → PAC-014 acepta → REC visible. Paso 6: reloj 17-12 09:31 → cancelar **CIT-0069** → no libera (MENOS_DE_60_MIN). Paso 8: PAC-052 en CIT-0049 (16-12 14:00) | H4 → decidido |
| D28 | El simulador replica el flujo de la demo completo en memoria: R1, R2, R3/R4 (condiciones 1–6 + texto de motivo §8.4), R5 (ofrecer, siguiente automática, aceptar crea `REC-000001` confirmada, expiración), R7, recordatorios §13, panel §12 calculado sobre el estado en memoria y auditoría con los eventos que genera el propio simulador. **No** es la implementación oficial de las reglas: R1–R7 se implementan en `app/dominio/` en S2 | H12 → decidido |
| D29 | Versiones fijadas sin `^`: `@ionic/angular` **8.8.x**, Angular **21.x**, `ng2-charts` **10.x**, `chart.js` 4.x, `driver.js` 1.4.x | — |
| D30 | Runner de pruebas: el que genere la plantilla de Ionic (lo esperado es Karma + Jasmine con ChromeHeadless). Si trae Vitest, se ajusta `test-front` en `scripts/tareas.py` | — |
| D31 | CEN-02 se mantiene sin agenda: la UI muestra un estado vacío explicativo («Este centro no tiene citas en la fecha seleccionada») | H10 → decidido (aplica la propuesta) |
| D32 | Fixtures del simulador: `scripts/generar_fixtures.py` (solo stdlib) lee `data/` y escribe `frontend/src/app/mock/fixtures.json` (versionado). Usa las glosas oficiales N231 por código (anticipa H8) y los usuarios de §10.2 con centros CEN-01/CEN-02 | — |
| D33 | `fechas_con_agenda` = fechas reales del CSV (16, 17 y 18-12), no el ejemplo 15–17 de §10.3 | nueva |
| D34 | H7 (cancelaciones sin registro) se decide en S2. En S1, `modelos.ts` declara `cancelaciones_sin_registro?` como opcional y el panel muestra la tarjeta solo si viene | H7 (UI) |

## 3. Inconsistencias detectadas
| # | Descripción | Evidencia | Propuesta |
|---|---|---|---|
| I1 | §9 dice 08:00 y el LEEME dice 12:00 | `docs/spec/09…md`, `data/LEEME.txt:2` | D26 |
| I2 | CIT-0017 y CIT-0018 están `atendida`, lo que hace imposible el guion §14.7 | `data/agenda.csv` | D27 |
| I3 | Ejemplo `fechas_con_agenda` 15–17 vs. datos 16–18 | §10.3, LEEME | D33 |
| I4 | La spec pide Ionic 8, pero npm `latest` ya es 9.1 | `npm view` | D29 |
| I5 | §14.7 paso 2 dice «reloj 08:00» | §14.7 | Lo reemplaza el guion D27 (README en S3) |

## 4. Issues del sprint
| Clave | Título | Depende | Tam. | Spec | Criterios de aceptación |
|---|---|---|---|---|---|
| S1-01 | Andamiaje: `.editorconfig`, objetivos front de `tareas.py` revisados, README mínimo, rama | — | S | §5.2, H11 | `python scripts/tareas.py ayuda` lista front-install/front/test-front/build-front; funciona en Git Bash |
| S1-02 | Proyecto Ionic Angular standalone (D29), locale `es-CL`, `proxy.conf.json` (/api→:8000), environments con `useMock` | S1-01 | M | §4.3, §11.2 | `npm start` en :8100; `npm run build` limpio; `package.json` sin `^`; `DatePipe` formatea `dd-MM-yyyy` |
| S1-03 | Contratos `core/modelos.ts` fieles a §10, §12 y §13 | S1-02 | M | §10, §12, §13 | Tabla de revisión 1:1 endpoint→interfaz en el PR; tipos literales para estados, respuestas y códigos de error |
| S1-04 | Generador de fixtures (`scripts/generar_fixtures.py`) + `fixtures.json` | S1-03 | M | §6 (lectura), D32 | 153 citas, 40 entradas de lista, historial y catálogos; glosas N231 oficiales; correr el script dos veces da el mismo JSON |
| S1-05 | API simulada: interceptor `mock-api` + estado en memoria + reloj simulado que avanza | S1-03, S1-04 | L | §8, §9, §10, §12, §13, D28 | Pruebas unitarias del simulador: CA1 (orden PAC-022, PAC-014, PAC-031), CA2 (rechaza → siguiente, 2 ofertas), CA3 (09:30 → no libera), CA4 (409 TRANSICION_INVALIDA con formato §10.1), CA5 (PAC-052 en riesgo); 401/403 según matriz §10.2 |
| S1-06 | Núcleo: `api.service`, `usuario.service` (signal + localStorage), interceptores usuario y error, guards, `reloj.service` (60 s) | S1-03 | M | §11.2 | Pruebas: el interceptor añade `X-Usuario-Id`; con 401 limpia el usuario y redirige; los guards bloquean por rol |
| S1-07 | Layout: split-pane, menú por rol, barra con `reloj-sistema` (modal fijar/reiniciar), pie fijo | S1-06 | M | §11.3, §9 | El menú cambia según el rol; el reloj muestra «Mié 16-12-2026 12:00 (simulado)»; cambiar o reiniciar la hora se refleja en la agenda |
| S1-08 | Componentes compartidos: `estado-chip`, `riesgo-badge`, `kpi-card`, `filtro-fechas`, `tabla-ofertas` | S1-03 | M | §11.9, §14.6 | Pruebas de `estado-chip` (etiqueta y color de los 6 estados) en verde |
| S1-09 | Página Seleccionar usuario | S1-06, S1-07 | S | §11.1, §10.2 | Secretaria → `/agenda`, jefa → `/panel`; ruta `**` redirige bien |
| S1-10 | Página Agenda (HU1/HU2) | S1-05, S1-07, S1-08 | L | §11.4 | Botones solo desde `acciones_permitidas` (prueba unitaria de la función de mapeo); «No asistió» solo si `ahora >= fecha_hora`; alert de cancelación con motivos; toasts verde y amarillo; chip «Cupo»; estado vacío CEN-02 (D31); la jefa no ve acciones |
| S1-11 | Página Cupo (HU3/HU4) | S1-10 | L | §11.5 | Flujo CA2 en la UI: ofrecer → rechazó → toast «Se pasó a PAC-014» → aceptó → banner REC; toggle de excluidos; línea de tiempo; la jefa la ve en solo lectura |
| S1-12 | Página Historial de ofertas + Exportar CSV | S1-08 | M | §11.7, §10.10 | Filtros y paginación; el CSV descargado tiene BOM, separador `;` y las columnas de §10.10 |
| S1-13 | Página Recordatorios (S2) | S1-05, S1-08 | M | §13 | Orden §13 (CIT-0054 / PAC-209 primero para el 17-12); «Confirmó» pasa la cita a confirmada; leyenda visible |
| S1-14 | Página Panel (S1/HU5) con ng2-charts | S1-05, S1-08 | L | §12 | 5 KPI con línea base ~20 %; barras por día; causas de pérdida; embudo; tabla por especialidad; últimas 20 ofertas → `/ofertas` |
| S1-15 | Página Auditoría (jefa) | S1-05 | S | §10.12 | Tabla paginada con filtros; la secretaria no tiene acceso (guard) |
| S1-16 | Tour guiado Driver.js por rol + botón «Ver tour» | S1-10…S1-14 | M | K5, D27 | Secretaria: agenda → cancelar CIT-0068 → cupo → ofrecer; jefa: panel → historial; textos es-CL |
| S1-17 | Accesibilidad, responsive ≥ 768 px, textos es-CL y presupuesto de build | todos | S | §3, §11.3, §14.6 | Revisión manual documentada en `docs/sprints/sprint-1/evidencias/`; build de producción sin warnings |

Cada `cuerpo` de `issues.json` trae: Contexto, Secciones de spec, Criterios de aceptación (checklist), Pruebas esperadas y Fuera de alcance. Etiquetas: `sprint-1`, `frontend`, `tipo:*`.

## 5. Orden y paralelismo
S1-01 → S1-02 → S1-03 → {S1-04 → S1-05} ∥ {S1-06 → S1-07 → S1-09} ∥ S1-08 → S1-10 → S1-11 → {S1-12, S1-13, S1-14, S1-15} → S1-16 → S1-17.
Camino crítico: S1-03 → S1-05 → S1-10 → S1-11 → S1-16.

## 6. Riesgos y mitigaciones
- `ionic start` puede instalar Angular 22 → justo después de crear el proyecto se fijan Angular 21 y ng2-charts 10 y se verifican con `npm ls`.
- El simulador puede desviarse de §10 o de S2 → un solo `modelos.ts` tipa el simulador y los servicios; en S2 una prueba de contrato compara `openapi.json` con `modelos.ts` (H12).
- La lógica duplicada del simulador puede confundirse con la oficial → queda en `src/app/mock/` con un encabezado que lo aclara; S2 tiene un issue para retirarlo.
- ChromeHeadless en Windows → usar el Chrome instalado (`CHROME_BIN` si hace falta) y documentarlo en el README.
- El reloj simulado avanza en tiempo real → el simulador guarda el offset en `localStorage`, y «Reiniciar» vuelve a D26.

## 7. DoD del sprint
- [ ] Todos los issues cerrados con comentario de evidencia
- [ ] `/revisar` sin hallazgos críticos abiertos
- [ ] `/verificar` en verde (pruebas, lint, build)
- [ ] `/documentar` ejecutado (informe del sprint + bitácora)
- [ ] PR `sprint-1-frontend` → `main` con checklist completo

## Archivos a escribir tras la aprobación
- `docs/sprints/sprint-1/PLAN.md` (este plan, formato `PLANTILLA_PLAN.md`)
- `docs/sprints/sprint-1/issues.json` (formato del docstring de `scripts/gh_issues.py`, 17 issues)
- `docs/DECISIONES.md`: filas D26–D34
- `docs/HALLAZGOS.md`: H1, H4, H10 y H12 → `decidido (D-n)`
- `docs/sprints/ESTADO.md`: fase «issues por crear»

## Verificación del plan
- `python -c "import json;json.load(open('docs/sprints/sprint-1/issues.json',encoding='utf-8'))"` valida el JSON.
- `python scripts/gh_issues.py tabla docs/sprints/sprint-1/issues.json` muestra los 17 issues con sus dependencias.
- Siguiente paso para el usuario: `/model sonnet`, modo Auto, `/clear`, `/sprint-issues 1`.
