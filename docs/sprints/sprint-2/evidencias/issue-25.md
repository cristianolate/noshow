# Evidencia issue #25 (S2-06)

## Qué se hizo
Seguridad por cabecera `X-Usuario-Id` (401 `USUARIO_REQUERIDO`/`USUARIO_INVALIDO`), matriz de permisos declarativa y reutilizable (`permiso(recurso)`, 403 `ROL_NO_AUTORIZADO`), formato de error único (también 405 y 422), rutas `GET /api/usuarios`, `GET /api/catalogos` (con `fechas_con_agenda` desde la BD, D33) y reloj (GET, PUT, POST `/reiniciar`, 409 `RELOJ_NO_EDITABLE` en modo real). `Reloj` con `editable`, `fijar` y `reiniciar`; el offset se persiste y se restaura al arrancar.

## Archivos
`backend/app/seguridad.py` (nuevo), `backend/app/api/rutas_sistema.py`, `backend/app/reloj.py`, `backend/app/errores.py`, `backend/app/main.py`; pruebas `tests/integracion/test_seguridad.py`, `test_reloj.py`, `test_catalogos.py` y una prueba con datos reales en `test_importacion_real.py`.

## Pruebas
`pytest -m "not rendimiento"`: 175 passed. `ruff check` limpio. Incluye matriz parametrizada recurso x usuario, fechas 16/17/18-12 con los datos reales importados.

## Decisiones
D74 (en `docs/DECISIONES.md`).

Resumen para cierre: Seguridad por cabecera con matriz declarativa, formato de error único y rutas de usuarios, catálogos y reloj; 175 pruebas en verde en esa corrida.
