# Issue #12 — [S1-11] Página Cupo (HU3, HU4)

## Qué se hizo
Página `/cupos/:id` (guard de usuario): cabecera con cuenta regresiva, «A quién ofrecer» (criterio_orden, tabla de candidatos con fila 1 destacada, toggle de excluidos), botón «Ofrecer a {PAC}», tarjeta «Oferta en curso» (Aceptó/Rechazó/No contestó + observación), toast «Se pasó a {PAC}», banner «Cupo recuperado…», línea de tiempo con `tabla-ofertas`, aviso para los 409 de aceptación. La jefa ve todo en solo lectura.

## Archivos
- `frontend/src/app/cupo/visibilidad.ts`, `cupo.page.ts`, `cupo.spec.ts`
- `frontend/src/app/app.routes.ts` (ruta `cupos/:id`)

## Pruebas
`ng test`: 90 pruebas OK (visibilidad por estado/rol, banner, envío de respuesta). `npm run lint` y `ng build` OK. La cita REC con badge «Recuperada» en la agenda ya la cubre la página Agenda (#11) y el simulador crea `origen='recuperada'`.

## Decisiones
D44 (en `docs/DECISIONES.md`).

## Commits
Ver `git log` (feat(frontend): página Cupo, Refs #12).

Resumen para cierre: Página Cupo con oferta, rechazo, aceptación y banner de recuperación. Las pruebas de la fase pasan; la cita REC se verifica con el simulador.
