# Evidencia — #44 [UI-7] Panel, Auditoría y Selección de usuario

## Cambios
- `frontend/src/app/panel/panel.page.ts` y `formato.ts`: indicadores en `.kpi-grid`; gráficos con `PALETA` (colores del tema), una columna bajo 1200 px y dos desde 1200 px.
- `frontend/src/app/auditoria/auditoria.page.ts`: filtros en `app-barra-filtros` (con «Limpiar» y conteo), tabla con clase `tabla-datos` y `data-label` por celda (tarjetas bajo 768 px), paginación centrada sin cortarse por el pie.
- `frontend/src/app/seleccionar-usuario/seleccionar-usuario.page.ts`: tarjetas centradas (máx. 480 px) con ícono, nombre y rol; se conserva `data-testid="usuario-opcion"`.
- Pruebas ajustadas: `panel.spec.ts`, `auditoria.spec.ts`, `seleccionar-usuario.spec.ts` (fallaban antes de implementar).

## Pruebas
- Frontend: 143/143 pasan; eslint, typecheck:e2e y prettier sin errores.
- Pendiente: verificación visual en 390/820/1440 px (UI-8).

## Decisiones
- D100 (ver `docs/DECISIONES.md`).

Resumen para cierre: Panel, Auditoría y Selección de usuario con grilla de indicadores, paleta del tema, filtros en barra y tarjetas. Frontend 143/143 en ese momento.
