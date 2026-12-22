# Issue #49 (S3-01): endurecimiento previo a exponer la API

## Qué se hizo (D111)
- `/api/panel/resumen` y `/api/panel/serie-diaria`: rango `desde..hasta` > 366 días responde 422 (`VALIDACION`, formato §10.1).
- `observacion` con `max_length=500` en ofertas, respuestas, transiciones y recordatorios (422 con `body.observacion`).
- `importar --reporte <ruta>` escribe el reporte en esa ruta; sin la opción conserva D64 (`<dir>/reporte_importacion.json`).

## Archivos
`backend/app/api/rutas_panel.py`, `rutas_cupos.py`, `rutas_agenda.py`, `backend/app/cli.py`, `backend/tests/integracion/test_endurecimiento.py`.

## Pruebas
- Nuevas (fallaban antes: 8 fallos): `test_endurecimiento.py`.
- Suite completa: 317 passed (sin rendimiento); `ruff check app tests` limpio.
- La prueba de `--reporte` verifica que la ruta llega a `importar_datos` (monkeypatch); la escritura en la ruta ya existía en el importador (`ruta_reporte`). No se probó contra carpeta de solo lectura real (Windows).

## Decisiones
Sin nuevas; aplica D111.

## Commits
Ver `git log` (Refs #49).

Resumen para cierre: Se aplicaron el tope de 366 días al rango del panel, el límite de 500 caracteres en observacion y importar con --reporte; la revisión extendió el tope a un solo extremo (D123). Pendiente de cierre en GitHub.
