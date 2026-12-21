# Issue #8 — S1-07 Layout, menú por rol, reloj y pie

## Qué se hizo
Marco de la app con `ion-split-pane` + `ion-menu` filtrado por rol, barra superior (título, `app-reloj-sistema`, usuario y rol) y pie fijo (§11.3). El reloj muestra «Mié 16-12-2026 12:00 (simulado)»; si `editable` abre modal con `ion-datetime`, «Fijar hora» y «Reiniciar»; con `editable=false` no hay botón.

## Archivos
`frontend/src/app/layout/` (`menu.ts`, `formato-reloj.ts`, `reloj-sistema.component.ts`, `layout.component.{ts,html,scss}`, `layout.spec.ts`) y `frontend/src/app/app.routes.ts` (Layout como raíz).

## Pruebas
`ng test --no-watch`: 7 archivos, 61 pruebas OK (menú por rol, formato del reloj, `editable=false`, pie). `npm run lint` y `ng build` OK.

## Decisiones
D40 (ver `docs/DECISIONES.md`).

## Commits
Ver `git log` (feat(frontend) layout, Refs #8).

Resumen para cierre: Layout con split-pane, menú por rol, reloj «Mié 16-12-2026 12:00 (simulado)» y pie fijo. Sus pruebas pasan en verde.
