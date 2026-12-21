# Sprint 1 — Frontend (contract-first, con API simulada)

Rama: `sprint-1-frontend` · Milestone: «Sprint 1 — Frontend» · Etiqueta: `sprint-1`

## Objetivo
SPA Angular + Ionic 8 completa (todas las páginas de §11) funcionando con `npm start`, **contra una API simulada** que respeta exactamente los contratos de §10, de modo que en el Sprint 2 baste apagar el simulador.

## Secciones de la spec a leer
§2 (alcance), §3 (convenciones), §4.3, §5.2 (carpeta `frontend/`), §9 (reloj en UI), §10 (contratos), §11, §12 (solo UI y forma de la respuesta), §13 (UI), §14.6, §14.7 (con la corrección H4).

## Backlog sugerido (el planificador lo ajusta)
| Clave | Issue | Criterio de término |
|---|---|---|
| S1-01 | Andamiaje del repo: estructura §5.2, `.gitignore`, `.editorconfig`, `scripts/tareas.py` (objetivos front), README mínimo | `python scripts/tareas.py front-install` funciona en Git Bash |
| S1-02 | Proyecto Ionic Angular standalone, versiones fijadas sin `^`, locale `es-CL`, `proxy.conf.json` | `npm start` levanta en :8100; `npm run build` limpio |
| S1-03 | Contratos: `core/modelos.ts` fiel a §10 (incluye FHIR solo si la UI lo usa) | Revisión 1:1 contra §10 documentada en el PR |
| S1-04 | API simulada: interceptor `mock-api` activable por `environment.useMock`, fixtures generados desde `data/` por un script (`scripts/generar_fixtures.py`), estado en memoria con máquina de estados R1, liberación R2, orden R3/R4 simplificado, errores con formato §10.1 | Flujo CA1–CA5 reproducible en la UI sin backend |
| S1-05 | Núcleo: `api.service`, `usuario.service` (signals), interceptores usuario/error, guards, `reloj.service` | Pruebas unitarias de interceptor y guards |
| S1-06 | Layout: split-pane, menú por rol, barra con `reloj-sistema` (modal cambiar/reiniciar hora), pie de página | Menú cambia según rol |
| S1-07 | Página Seleccionar usuario | Redirección por rol |
| S1-08 | Página Agenda (HU1/HU2): filtros, resumen, agrupación, acciones solo desde `acciones_permitidas`, alert de cancelación, toasts | Pruebas de mapeo acciones→botones |
| S1-09 | Página Cupo (HU3/HU4): candidatos con motivo, excluidos, oferta en curso, línea de tiempo | Flujo CA2 en la UI |
| S1-10 | Página Historial de ofertas + exportar CSV | Filtros y paginación |
| S1-11 | Página Recordatorios (S2) | Orden y acciones |
| S1-12 | Página Panel (S1/HU5) con ng2-charts | KPIs y gráficos con datos simulados |
| S1-13 | Página Auditoría (jefa) | Tabla paginada con filtros §10.12 |
| S1-14 | Componentes compartidos (`estado-chip`, `riesgo-badge`, `kpi-card`, `filtro-fechas`, `tabla-ofertas`) + pruebas | Pruebas §14.6 en verde |
| S1-15 | Tour guiado con **Driver.js** por rol (secretaria: agenda → cancelar → cupo → ofrecer; jefa: panel → historial) con botón «Ver tour» | Tour recorre la demo corregida (H4) |
| S1-16 | Accesibilidad y responsive ≥ 768 px; textos es-CL | Revisión manual documentada |

## Decisiones que el planificador debe presentar
- H1 (hora inicial del reloj simulado), H4 (guion de demo), H10 (CEN-02 vacío), H12 (alcance del simulador: ¿cuánta lógica R1–R7 replica?).
- Versión de Angular compatible con Ionic 8 vigente y versión de Driver.js.
- Runner de pruebas que genere el CLI (Karma/Jasmine o Jest/Vitest) y cómo correrlo en Windows sin navegador visible (ChromeHeadless).

## Fuera de este sprint
Backend real, BD, FHIR, despliegue.
