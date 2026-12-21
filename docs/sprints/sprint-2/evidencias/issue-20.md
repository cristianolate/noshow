# Issue #20 — [S2-01] Andamiaje del backend FastAPI con PostgreSQL local

## Qué se hizo
Se creó `backend/` (pyproject con versiones exactas, config, db, reloj base, errores con formato §10.1, `main.py`, `GET /api/salud`, conftest con SAVEPOINT por prueba). `db-crear` ahora crea las 3 BD (D59) con `btree_gist`.

## Archivos
`backend/pyproject.toml`, `backend/app/{config,db,reloj,errores,main}.py`, `backend/app/api/rutas_sistema.py`, `backend/tests/{conftest.py,integracion/test_salud.py,unitarias/test_reloj.py}`, `scripts/tareas.py`.

## Pruebas y resultado
- `python scripts/tareas.py test`: 5 pasadas (salud ok, BD caída -> `bd: error`, error 404 en formato único, reloj inicial 2026-12-16T12:00-03:00).
- `python scripts/tareas.py lint`: ruff check y format sin errores (y lint del frontend OK).
- `backend-install` y `db-crear` ejecutados en Git Bash (segunda corrida idempotente, sin contraseñas en la salida).
- `api`: en esta máquina el puerto 8000 está ocupado por un servicio ajeno (`Manager.exe`, PID 7856), por lo que uvicorn falla con Errno 13; se verificó el mismo comando en el puerto 8011: `{"estado":"ok","bd":"ok"}`. En una máquina con 8000 libre no hay cambio.

## Decisiones
D66, D67 (en `docs/DECISIONES.md`).

## Commits
Ver `git log` (Refs #20).

Resumen para cierre: Andamiaje FastAPI con PostgreSQL local, `db-crear` con las 3 BD y `/api/salud` en verde (5 pruebas). En este equipo la API se verificó en el puerto 8011 porque el 8000 lo ocupa otro servicio.
