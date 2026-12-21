# Issue #17 (S1-16) — Tour guiado con Driver.js por rol

## Qué se hizo
- Botón «Ver tour» en la barra superior (visible con usuario elegido).
- Tour de la secretaria (D27): agenda → cancelar CIT-0068 → chip de cupo → candidatos → ofrecer → historial.
- Tour de la jefa: panel (gráfico, embudo, enlace) → historial (filtros, exportar CSV).
- Se puede cerrar (X / Esc) y repetir; `cerrar()` destruye la instancia y no modifica datos.

## Archivos
- `frontend/src/app/tour/{pasos.ts,tour.service.ts,tour.spec.ts}`
- `frontend/src/app/layout/layout.component.{ts,html}`, `frontend/src/global.scss`

## Pruebas
- `python scripts/resumen_pruebas.py -- npm --prefix frontend run test:unit`: 116/116 OK (4 nuevas). ESLint limpio; `ng build` OK.
- Recorrido manual con capturas: PENDIENTE (no se pudo capturar desde esta sesión no interactiva). Pasos: `npm start`, elegir «Carolina Muñoz» → «Ver tour»; repetir con «Patricia Rojas».

## Decisiones
- D49 (ver `docs/DECISIONES.md`).

## Commits
Ver `git log` (Refs #17).

Resumen para cierre: Tour de Driver.js por rol con botón «Ver tour» y pruebas en verde. El recorrido manual con capturas quedó pendiente.
