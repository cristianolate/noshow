# Issue #22 — [S2-03] Migración 0001 (esquema §7) y modelos ORM

## Qué se hizo
- Alembic en `backend/` (`alembic.ini`, `alembic/env.py` con URL desde `app.config`, plantilla) y `versions/0001_esquema_inicial.py` con el DDL de §7 completo: `btree_gist`, catálogos, maestros, `cita` con `cita_box_sin_solape` (R6), `historial_estado_cita`, `lista_espera` (`prioridad_orden` generada, `idx_lista_espera_orden`), `cupo`, `oferta` con triggers de inmutabilidad (UPDATE/DELETE/TRUNCATE), `historial_asistencia`, `recordatorio`, `evento_auditoria`, `configuracion`, secuencia `seq_cita_recuperada`. Triggers append-only en `historial_estado_cita` y `evento_auditoria`. `downgrade` elimina todo.
- Modelos SQLAlchemy 2.0 (`Mapped[]`) en `app/modelos/`, un archivo por agregado.
- `app/errores.py`: `traducir_integridad` (BOX_OCUPADO, OFERTA_INMUTABLE).
- `app/semillas/cargar.py`: carga idempotente de catálogos N231 y usuarios.
- `tests/conftest.py`: `alembic upgrade head` una vez por sesión, semilla con commit (CEN-01/02, usuarios, catálogos), SAVEPOINT por prueba, `reloj_fijo`, fábricas `crear_centro`, `crear_cita`, `crear_entrada_lista`, `crear_historial`.
- `pyproject.toml`: E501 ignorado solo en `alembic/versions/*` (DDL copiado de la spec).

## Pruebas
`tests/integracion/test_box.py`, `test_inmutabilidad_ofertas.py`, `test_append_only.py`, `test_migracion.py` (upgrade, downgrade base limpio, re-upgrade, índices/constraints, `prioridad_orden`). Resultado: 60 passed (`python scripts/tareas.py test`), `ruff check` y `ruff format --check` limpios. `python scripts/tareas.py migrate` aplica 0001 sobre la BD de desarrollo.
La parte «DELETE /api/ofertas/{id} → 405» queda para S2-08.

## Decisiones
D69, D70.

Resumen para cierre: Migración 0001 con el DDL de §7, triggers append-only y modelos ORM; `upgrade` y `downgrade` limpios y 60 pruebas en verde, incluidas box R6 e inmutabilidad de ofertas.
