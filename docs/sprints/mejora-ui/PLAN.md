# Plan: rediseño de la UI (spec §23, issues UI-1 a UI-8)

## Context
`docs/spec/23-rediseno-ui.md` pide una UI moderna, usable desde 360 px, con menú lateral colapsable y paleta inspirada en la agenda de UC CHRISTUS, antes del Sprint 3 (despliegue). Base: `main` en `4d65841` (PR #36 fusionado). Hoy: `ion-split-pane when="md"` sin colapso, tema Ionic por defecto con `dark.system.css`, KPIs en flex sin grilla, tablas con scroll horizontal, Auditoría muestra «—» en Usuario (el backend envía `usuario: {usuario_id, nombre}` y el front lee `usuario_id`), y `e2e/app.spec.ts` sigue siendo la plantilla de Ionic.

**Límites:** sin cambios de API, BD ni R1–R7; se conservan todos los `data-testid` y `data-cita` (el tour, `tour/pasos.ts`, depende de ellos), roles/guards, pie fijo y textos es-CL.

**Decisiones del usuario (esta sesión):**
- Puerto configurable queda como **D94** (rama `fix-puerto-api-configurable`): primero push + PR de esa rama. Las decisiones de UI se registran **desde D95**.
- E2E Playwright con **API mockeada** (`page.route` + fixtures JSON), sin BD ni API levantada.

## Preparación
1. Push de `fix-puerto-api-configurable` y PR a `main` (lo fusiona el usuario).
2. Rama `mejora-ui` desde `origin/main`. `docs/sprints/mejora-ui/{PLAN.md,issues.json}` con UI-1…UI-8 (formato de `sprint-2/issues.json`, milestone «Mejora UI»), crear issues con `python scripts/gh_issues.py crear docs/sprints/mejora-ui/issues.json`. `ESTADO.md` → fase implementación, issue en curso.
3. Cada issue: prueba primero (Vitest o Playwright) → falla → implementar → pasa; commit `feat(ui): … (Refs #n)`; evidencia en `docs/sprints/mejora-ui/evidencias/issue-n.md`.

## Issues

**UI-1 — Usuario en Auditoría** (sin dependencias)
- `core/modelos.ts`: `EventoAuditoria.usuario: { usuario_id: number; nombre: string | null } | null` (reemplaza `usuario_id`). Verificar con `backend/tests/contrato/test_contrato_frontend.py` (comprueba interfaces contra OpenAPI).
- `auditoria/auditoria.page.ts:78`: mostrar `e.usuario?.nombre ?? '—'`; fecha `dd-MM-yyyy HH:mm` (reusar `compartido/formato-fecha.ts`, agregar `fechaHoraCl` si falta); «Entidades» como «45 entidades» desplegable (`<details>`).
- Prueba: `auditoria.spec.ts` con evento con `usuario` → muestra nombre; fecha formateada; conteo de entidades.

**UI-2 — Tema, tipografía y estilos globales**
- `theme/variables.scss`: variables de la tabla de la spec (primary/secondary/tertiary con rgb/shade/tint, `--app-accent`, `--app-primary-hover`, `--app-primary-soft`, fondo `#F5F5F7`, texto `#373737`), escala de espaciado 4 px, `--app-radius: 8px`, una sombra `--app-shadow`.
- Fuentes locales: dependencias `@fontsource/montserrat` (600) e `@fontsource/inter` (400/600) importadas en `global.scss`; Montserrat en títulos, Inter en cuerpo.
- `global.scss`: quitar `dark.system.css` y `color-scheme: light dark` de `index.html`; quitar la regla que oculta `.usuario` en móvil y la de `table { overflow-x: auto }` (la reemplaza `tabla-datos`); `ion-button { text-transform: none }`; foco visible (`:focus-visible` con `--app-accent`); táctiles ≥ 44 px.
- Prueba: Vitest que lee el CSS calculado (`getComputedStyle(document.documentElement)` tras cargar estilos) o prueba Playwright de variables; contraste verificado con script de cálculo en la evidencia.

**UI-3 — Layout, menú colapsable y barra superior** (dep. UI-2)
- `layout/layout.component.*`: señal `menuColapsado` persistida en `localStorage['noshow.menu']` con `try/catch` (servicio pequeño `layout/preferencia-menu.ts`); en ≥ 992 px 240 px ⇄ 72 px; 768–991 px inicia colapsado (72 px) y es expandible; < 768 px `ion-menu` overlay con ☰. Cambiar `--side-width/--side-min-width/--side-max-width` del split-pane por clase.
- Botón «Colapsar menú»/«Expandir menú» al pie del menú con `aria-expanded`; colapsado: íconos centrados con `title` y `aria-label`; activo con `--app-primary-soft` y barra izquierda primaria de 3 px.
- Barra superior: ☰ solo móvil, título, reloj (con «(simulado)»), «Ver tour» y usuario; bajo 768 px: ☰, título y botón avatar → `ion-popover` con usuario, rol, reloj y «Ver tour» (mantener `data-testid="ver-tour"` y `"usuario"` en el elemento visible según ancho).
- Contenido: ancho máximo 1.280 px centrado.
- Pruebas: `layout.spec.ts` (alternar, persistencia, `localStorage` que lanza, `aria-expanded`); Playwright de teclado y anchos en UI-8.

**UI-4 — Componentes compartidos** (dep. UI-2), en `frontend/src/app/compartido/`
- `barra-filtros` (nuevo): contenido proyectado; una fila en ≥ 768 px; en móvil botón «Filtros (n)» que abre `ion-modal`; botón «Limpiar» (output).
- `kpi-card` (ajuste) + contenedor `.kpi-grid` (2 columnas móvil, `auto-fit` ≥ 3 en escritorio).
- `chips-estado` (nuevo): chips con contador y `aria-pressed`; conserva `data-testid="filtro-estados"` y `filtro-<estado>`; estado no solo por color (texto + conteo).
- `estado-chip` (ajuste): informativo, sin apariencia de botón.
- `tabla-datos` (estilo común): clase/directiva que en < 768 px convierte filas en tarjetas etiqueta–valor vía `data-label` en `td`.
- `filtro-fechas` (ajuste): «Desde»/«Hasta» en la misma fila si caben.
- Componente `estado-vista` (cargando / vacío con sugerencia / error con «Reintentar») para las cuatro vistas de datos.
- Pruebas: `compartido.spec.ts` ampliado (contador, `aria-pressed`, «Filtros (n)», Limpiar, Reintentar).

**UI-5 — Agenda y Cupo** (dep. UI-3, UI-4)
- `agenda/agenda.page.ts`: controles en `barra-filtros` (una fila ≥ 992 px); 3 KPIs (Total, Pacientes en riesgo, Cupos abiertos); conteos por estado en `chips-estado` («Atendida 39»); placeholder «Buscar por código de paciente»; filas compactas (≥ 4 citas visibles en 1366×768); en móvil acciones bajo los datos (sin `slot="end"`), envolviendo.
- `cupo/cupo.page.ts`: cabecera resumida en una tarjeta; «Ofrecer a …» única acción primaria; candidatos con `tabla-datos` (tarjetas en móvil, primera destacada); «Aceptó/Rechazó/No contestó» apiladas < 768 px.
- Pruebas: ajustar `agenda.spec.ts` (3 KPIs, conteos en chips, placeholder) y `cupo.spec.ts` (una primaria, primer candidato destacado).

**UI-6 — Recordatorios e Historial** (dep. UI-3, UI-4)
- `recordatorios.page.ts`: fila con prioridad, hora, paciente, especialidad, motivo, último intento; «Confirmó» primaria, otras dos secundarias.
- `historial.page.ts`: `barra-filtros`; «Exportar CSV» junto al total; paginación con margen inferior para no quedar bajo el pie.
- Pruebas: ajustar `recordatorios.spec.ts` y `historial.spec.ts`.

**UI-7 — Panel, Auditoría y Selección de usuario** (dep. UI-1, UI-4)
- `panel.page.ts`: KPIs en `.kpi-grid`; gráficos con colores leídos de las variables CSS (helper en `panel/formato.ts`), `responsive: true, maintainAspectRatio: false`, dos por fila ≥ 1200 px.
- `auditoria.page.ts`: `tabla-datos` + `barra-filtros`.
- `seleccionar-usuario.page.ts`: tarjetas centradas (máx. 480 px) con nombre, rol e ícono.
- Pruebas: ajustar `panel.spec.ts` (colores de la paleta), `seleccionar-usuario.spec.ts`.

**UI-8 — Responsive, tour y §11** (dep. UI-5 a UI-7)
- `playwright.config.ts`: proyectos 390, 820 y 1440 px (Chromium), reemplazar `Pixel 7`.
- `e2e/fixtures/*.json` + `e2e/api-mock.ts` (`page.route('**/api/**')`) con usuarios, catálogos, agenda, cupo, recordatorios, historial, panel, auditoría (datos ficticios con la forma de los tipos de `modelos.ts`).
- Reemplazar `e2e/app.spec.ts` por: sin scroll horizontal (`scrollWidth <= clientWidth`) en cada pantalla y ancho; menú colapsa/expande y persiste tras recargar; navegación por teclado con foco visible; acceso a usuario/reloj/tour en los tres anchos; ≥ 4 citas visibles en 1366×768; tour completo en ambos roles con menú expandido y colapsado.
- Docs: `DECISIONES.md` D95+ (soporte ≥ 360 px en vez de ≥ 768 px, §11.3; conteos por estado en los chips en vez de tarjetas, §11.4; fuentes con @fontsource; sin modo oscuro; E2E mockeado; colapsado por defecto entre 768–991 px). Como `ESPECIFICACION.md` no se edita (bloqueado), la actualización de §11 va en `docs/spec/11-*.md` con nota de referencia a §23, y en el README (capturas/recorrido si aplica).

## Archivos críticos
`frontend/src/theme/variables.scss`, `frontend/src/global.scss`, `frontend/src/index.html`, `frontend/src/app/layout/layout.component.{html,scss,ts}`, `frontend/src/app/compartido/*`, páginas `agenda`, `cupo`, `recordatorios`, `historial`, `panel`, `auditoria`, `seleccionar-usuario`, `frontend/src/app/core/modelos.ts`, `frontend/playwright.config.ts`, `frontend/e2e/*`, `frontend/package.json` (@fontsource), `docs/DECISIONES.md`.

Reusar: `compartido/formato-fecha.ts` (`fechaCl`), `compartido/estado-chip.component.ts` (`ESTADOS_CITA`, `infoEstado`), `layout/menu.ts` (`opcionesMenu`, `PIE_FIJO`), `tour/pasos.ts` (selectores a conservar), `agenda/acciones.ts` (`botonesAccion`).

## Verificación
- Por issue: `python scripts/tareas.py front-test` (Vitest) y `npm run lint` en `frontend/`.
- Final: `npm run build` sin warnings de presupuesto; `npx playwright test` (3 anchos, API mockeada); `python scripts/tareas.py test` (backend intacto, incluye contrato `modelos.ts`↔OpenAPI tras UI-1).
- Manual: `NOSHOW_API_PORT=8001` + `tareas.py api` y `tareas.py front`, recorrido en 390/820/1440 px y tour en ambos roles con menú expandido y colapsado.
- Cierre: `/revisar`, `/verificar`, `/documentar`, PR `mejora-ui` → `main` con `Closes #n` (lo fusiona el usuario).
