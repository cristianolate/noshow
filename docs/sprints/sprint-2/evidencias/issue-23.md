# Issue #23 — [S2-04] Importador §6.5, CLI Typer y reloj inicial

## Qué se hizo
- `app/importador/importar.py`: `importar_datos` en el orden de §6.5 (catálogos, centros, pacientes, profesionales, citas, lista de espera, historial, usuarios, reloj). SAVEPOINT por fila: R6 y duplicados se rechazan y reportan; nunca aborta por una fila. Especialidad inexistente se rechaza; glosa distinta es advertencia (D53); historial sin deduplicar con advertencia informativa (D54). Reporte en `data/reporte_importacion.json`. Sin `--reset` con datos: `ErrorImportacion` sin cambios; con `--reset`: `alembic downgrade base` + `upgrade head`.
- `app/reloj.py`: `guardar_offset` y `leer_offset` (`configuracion.reloj_offset_segundos`).
- `app/cli.py` (Typer): `importar --dir --reset`, `reloj --fijar <ISO> | --reiniciar`.
- `pyproject.toml`: marcador `datos_reales`.

## Pruebas
`tests/integracion/test_importador.py` (CSV mínimos en `tests/datos/`: conteos, normalización, R6, especialidad inexistente, glosa, duplicado, cancelada sin cupo, formato del reporte, reloj, reimportar sin/con reset, CLI) y `test_importacion_real.py` (`datos_reales`: 153 citas, 2 centros, 3 usuarios, 40 en lista, 396 historial, PAC-206 duplicado informado e insertado). Resultado: 77 passed (`python scripts/tareas.py test`); `ruff check` y `format --check` limpios. `python scripts/tareas.py import` importa en `noshow` y repetirlo sin `--reset` interno se prueba en `test_reimportar_sin_reset_falla_sin_cambios`.

## Decisiones
D71, D72.

## Commits
Ver `git log` (feat(importador): importador §6.5, CLI y reloj inicial, Refs #23).

Resumen para cierre: Importador §6.5 con CLI Typer y reloj inicial; los datos reales quedan con 153 citas, 2 centros y 3 usuarios, y el duplicado de PAC-206 queda informado e insertado.
