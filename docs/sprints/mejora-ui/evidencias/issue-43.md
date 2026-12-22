# Evidencia — #43 [UI-6] Recordatorios e Historial

## Cambios
- `frontend/src/app/recordatorios/recordatorios.page.ts`: fila con prioridad, hora (`data-testid="hora"`), paciente, especialidad, motivo y último intento; «Confirmó» botón sólido con texto (primaria), «No contestó» y «Dejé mensaje» en contorno; acciones a ancho completo en móvil.
- `frontend/src/app/historial/historial.page.ts`: filtros dentro de `app-barra-filtros` (con «Limpiar» y conteo de activos), «Exportar CSV» junto al total (`resumen-resultados`), paginación centrada con margen inferior de 72 px.
- Pruebas: `recordatorios.spec.ts` e `historial.spec.ts` ajustados (fila completa, acción primaria, barra de filtros, exportar junto al total, limpiar).

## Pruebas
- Frontend: 133/133 pasan; eslint, typecheck:e2e y prettier sin errores.
- Pendiente: verificación visual en 390/820/1440 px (UI-8).

## Decisiones
- D98 (ver `docs/DECISIONES.md`).

Resumen para cierre: Recordatorios con «Confirmó» como única acción primaria, e Historial con barra de filtros y «Exportar CSV» junto al total. Frontend 133/133 en ese momento.
