# Evidencia S3-03 (#51) — CI en GitHub Actions

**Hecho:** `.github/workflows/ci.yml` (en `pull_request` y `push` a `main`/`sprint-*`) con tres jobs:
- `backend`: servicio `postgres:15`, crea `noshow`, `noshow_test`, `noshow_test_importacion` con `btree_gist`; `ruff check`, `ruff format --check`, `pytest -m "not rendimiento"`.
- `frontend`: `npm ci`, `npm run lint`, `npm run test:unit`, `npm run build`, Playwright (Chromium) e2e con API mockeada.
- `humo-compose`: `docker compose -f docker-compose.prod.yml up -d --build` con `DOMINIO=http://localhost`; `curl` a `/api/salud` espera 200.

**Pruebas:** el workflow es la prueba; sintaxis YAML validada localmente. Enlace a la ejecución verde: ver el check del PR del sprint (se completa al ejecutar el PR).

**Para el usuario (PR):** en GitHub, Settings > Branches > regla de `main` > «Require status checks to pass» y marcar `backend`, `frontend` y `humo-compose`.

**Decisiones:** D114.

**Ejecución verde:** https://github.com/cristianolate/noshow/actions/runs/51013510314 (backend, frontend y humo-compose en success).

**Hallazgos corregidos por el CI:** `ruff format` pendiente en 2 archivos; BD de CI en UTC rompía 2 pruebas (se fija `PGTZ=America/Santiago`); el `Caddyfile` de S3-02 tenía sintaxis inválida en `handle /api/*` (una línea) y Caddy no arrancaba. El humo ahora corre `alembic upgrade head` antes del `curl`.

Resumen para cierre: CI de GitHub Actions con jobs backend, frontend y humo-compose en verde (run 51013510314); `VERIFICACION.md` registra además las ejecuciones verdes de `b719b07` y `e6e03a9`.
