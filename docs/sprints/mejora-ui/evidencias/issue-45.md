# Evidencia — #45 [UI-8] Pruebas responsive, tour y actualización de §11

## Cambios
- `frontend/e2e/app.spec.ts` eliminado (buscaba el texto de la plantilla de Ionic).
- `frontend/e2e/fixtures.ts`: datos ficticios y `mockearApi` (`page.route('**/api/**')`); `iniciarSesion` siembra `noshow.usuario` y `noshow.menu`.
- `frontend/e2e/responsive.spec.ts`: Agenda, Cupo, Recordatorios, Historial (secretaria) y Panel, Auditoría, Historial (jefa), más Selección de usuario y barra superior; sin desplazamiento horizontal de la página ni del `ion-content`.
- `frontend/e2e/tour.spec.ts`: tour completo (6 pasos secretaria, 5 jefa) con menú expandido y colapsado; el popover queda dentro de la ventana.
- `frontend/playwright.config.ts`: proyectos `movil-390`, `tablet-820`, `escritorio-1440`; locale `es-CL`, zona `America/Santiago`.
- `frontend/src/global.scss`: `tabla-datos` con `overflow-wrap: anywhere` (corrige desborde de Auditoría a 820 px).
- `docs/spec/11-frontend-angular-ionic.md`: §11.3 (≥ 360 px) y §11.4 (conteos en chips, 3 indicadores).

## Pruebas
- Primera ejecución: falló Auditoría a 820 px (31 px de desborde). Tras el ajuste: Playwright 39/39 en verde (3 proyectos).
- Unitarias 143/143; `npm run lint` (eslint, typecheck:e2e, prettier) y `npm run build` sin errores.
- Se instaló el Chromium de Playwright que faltaba (`npx playwright install chromium`).

## Decisiones
- D101, D102 y D103 (ver `docs/DECISIONES.md`).

## Pendiente
- Recorrido manual en navegador real (heredado).

Resumen para cierre: E2E con Playwright y API mockeada en 390, 820 y 1440 px (39/39), tour en ambos roles con el menú expandido y colapsado, y §11 actualizada; el desborde de Auditoría a 820 px quedó corregido.
