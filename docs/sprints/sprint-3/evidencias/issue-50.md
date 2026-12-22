# Evidencia S3-02 (#50) — Contenedores de producción

**Hecho:** Dockerfile multi-etapa (python:3.11-slim, usuario no root, uvicorn 1 worker), `docker-compose.prod.yml` (db/backend/web según §16.2), `deploy/Caddyfile` literal, `deploy/initdb/01-app.sh` (rol NOSUPERUSER dueño de la BD + `btree_gist`), `.env.prod.example`, excepción en `.gitignore`.

**Archivos:** `backend/Dockerfile`, `backend/.dockerignore`, `docker-compose.prod.yml`, `deploy/Caddyfile`, `deploy/initdb/01-app.sh`, `.env.prod.example`, `.gitignore`, `backend/tests/test_despliegue.py`.

**Pruebas:** `test_despliegue.py` (verificación estática) 5 passed; ruff OK; `docker compose -f docker-compose.prod.yml --env-file .env.prod.example config -q` válido localmente. Build de imagen y humo real quedan para CI (S3-03).

**Decisiones:** D113 (rol de aplicación vía initdb).

Resumen para cierre: Contenedores de producción listos (Dockerfile multi-etapa, compose, Caddyfile e initdb con rol NOSUPERUSER). El CI corrigió la sintaxis del Caddyfile antes de que el compose arrancara.
