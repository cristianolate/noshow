# Issue #13 — S1-12 Historial de ofertas y exportación CSV

## Qué se hizo
Página `/historial` (HU5, §11.7/§10.10): filtros (fechas, centro, especialidad, respuesta, paciente), tabla con `tabla-ofertas`, paginación (50) y «Exportar CSV» que descarga `export.csv` con BOM, `;` y columnas del simulador (§10.10), con los mismos filtros y sin paginación. Orden `ofrecida_en DESC, oferta_id DESC` lo entrega el simulador (ya cubierto).

## Archivos
- frontend/src/app/historial/{consulta.ts,historial.page.ts,historial.spec.ts}
- frontend/src/app/app.routes.ts (ruta `historial` con usuarioGuard)

## Pruebas
`ng test --no-watch`: 96 pasan (construcción de parámetros, BOM, paginación, carga inicial). ESLint y Prettier limpios.

## Decisiones
D45 (BOM re-antepuesto en la descarga).

## Commits
23017c9

Resumen para cierre: Historial con filtros, paginación y CSV con BOM y `;`. Las pruebas de la fase pasan; la descarga real en navegador no está verificada.
