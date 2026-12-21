# Issue #9 — S1-08 Componentes compartidos

## Qué se hizo
Componentes standalone en `frontend/src/app/compartido/`: `estado-chip` (6 estados, etiqueta y color §11.4), `riesgo-badge` (solo si `en_riesgo`, tooltip con fechas dd-mm-aaaa), `kpi-card`, `filtro-fechas` y `tabla-ofertas` (`ion-grid`, vacía con «Sin ofertas»), más `formato-fecha.ts`.

## Pruebas
`compartido.spec.ts` (7 pruebas). Suite completa: 68 pruebas OK. ESLint y Prettier limpios; `ng build` OK.

## Decisiones
D41 (ver `docs/DECISIONES.md`).

## Commits
Ver `git log` (Refs #9).

Resumen para cierre: Componentes compartidos: `estado-chip` con los 6 estados, `riesgo-badge`, `kpi-card`, `filtro-fechas` y `tabla-ofertas`. Sus 7 pruebas pasan en verde.
