# Evidencia #41 (UI-4) — Componentes compartidos

## Qué se hizo
- Nuevos en `frontend/src/app/compartido/`: `barra-filtros` (fila ≥ 768 px; «Filtros (n)» + `ion-modal` en móvil; «Limpiar»), `chips-estado` (contador, `aria-pressed`, conserva `filtro-estados` y `filtro-<estado>`), `estado-vista` (cargando, vacío, error con «Reintentar», datos).
- `estado-chip` informativo (sin cursor ni eventos de puntero).
- `src/global.scss`: `.kpi-grid` (2 columnas móvil, `auto-fit` ≥ 768 px) y `table.tabla-datos` (tarjetas etiqueta–valor bajo 768 px vía `td[data-label]`).
- `filtro-fechas` ya mostraba «Desde»/«Hasta» en una fila (sin cambios).
- `agenda.page.ts` adopta `barra-filtros`, `chips-estado`, `estado-vista` y `.kpi-grid`; se conservan todos los `data-testid` y `data-cita`.

## Pruebas
- `compartido.spec.ts` ampliado (chips con contador/aria-pressed/emisión; barra-filtros desktop y móvil; estado-vista con Reintentar).
- `ng test`: 18 archivos, 130 pruebas OK. `npm run lint` OK. `ng build` OK.
- Nota: las pruebas nuevas se escribieron junto con los componentes, sin ciclo rojo previo explícito.

## Decisiones
- D97 (en `docs/DECISIONES.md`).

Resumen para cierre: Componentes compartidos `barra-filtros`, `chips-estado`, `estado-vista` y `tabla-datos` con `kpi-grid`, usados por Agenda; pruebas ampliadas y en verde.
