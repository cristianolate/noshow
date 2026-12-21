## 15. Ejecución local

### 15.1 Requisitos

Docker + Docker Compose v2, Python 3.11, Node.js LTS vigente, `make`.

### 15.2 `.env.example`

```
POSTGRES_USER=noshow
POSTGRES_PASSWORD=noshow_dev
POSTGRES_DB=noshow
DATABASE_URL=postgresql+psycopg://noshow:noshow_dev@localhost:5432/noshow
DATABASE_URL_TEST=postgresql+psycopg://noshow:noshow_dev@localhost:5432/noshow_test
CLOCK_MODE=simulado
RELOJ_INICIAL=2026-12-16T08:00:00-03:00
ZONA_HORARIA=America/Santiago
DATA_DIR=../data
CORS_ORIGINS=http://localhost:8100,http://localhost:4200
LOG_LEVEL=INFO
```

### 15.3 `docker-compose.yml` (desarrollo)

- Servicio `db`: `postgres:15-alpine`, puerto `5432:5432`, volumen `pgdata`, healthcheck `pg_isready`, script init que crea también `noshow_test`.
- Servicio `backend` (perfil `full`): build `backend/`, comando `uvicorn app.main:app --host 0.0.0.0 --port 8000`, depende de `db` healthy.
- Servicio `web` (perfil `full`): Caddy con `deploy/Caddyfile.local` sirviendo `frontend/www` y proxy `/api` → `backend:8000`, puerto `8080:80`.

### 15.4 Makefile (objetivos obligatorios)

| Objetivo | Acción |
|---|---|
| `make db` | `docker compose up -d db` |
| `make backend-install` | crea venv e instala `backend` con extras dev |
| `make migrate` | `alembic upgrade head` |
| `make import` | `python -m app.cli importar --dir ../data --reset` |
| `make api` | `uvicorn app.main:app --reload --port 8000` |
| `make front-install` | `cd frontend && npm ci` |
| `make front` | `cd frontend && npm start` (`ng serve`/`ionic serve` con `proxy.conf.json`, puerto 8100) |
| `make test` | pruebas backend sin rendimiento + cobertura |
| `make test-perf` | `pytest -m rendimiento` |
| `make test-front` | pruebas frontend |
| `make lint` | `ruff check` + `ruff format --check` + lint frontend |
| `make full` | `cd frontend && npm run build` + `docker compose --profile full up --build` (prod-like en `http://localhost:8080`) |

Camino feliz local: `make db backend-install migrate import` → `make api` (terminal 1) → `make front-install front` (terminal 2) → abrir `http://localhost:8100`.

CLI adicional (`app/cli.py`): `importar`, `reloj --fijar <ISO>`, `reloj --reiniciar`, `sembrar-rendimiento --n 5000` (para demos de la pregunta de defensa).

---

