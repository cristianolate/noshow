# Issue #28 — S2-09 Historial de ofertas y exportación CSV

## Qué se hizo
- `GET /api/ofertas` con filtros desde/hasta (fecha local de `ofrecida_en`), centro, especialidad, respuesta y paciente; orden `ofrecida_en DESC, oferta_id DESC`; `total`, paginación y `cupo` anidado.
- `GET /api/ofertas/export.csv`: mismos filtros sin paginación, BOM, `;`, 18 columnas; D63 neutraliza fórmulas con `'`.
- La ruta `export.csv` se declara antes de `/ofertas/{oferta_id:int}`.

## Archivos
- `backend/app/servicios/historial_ofertas.py` (nuevo), `backend/app/api/rutas_cupos.py`
- `backend/tests/integracion/test_historial_ofertas.py` (nuevo, 7 pruebas)

## Pruebas
Fallaban (404/405) antes de implementar. Después: 7 de historial OK; suite completa 241 passed; ruff sin errores.

## Decisiones
D79 (en `docs/DECISIONES.md`).

Resumen para cierre: Historial de ofertas paginado y CSV con BOM, `;` y neutralización de fórmulas (D63); las 7 pruebas nuevas fallaban antes de implementar.
