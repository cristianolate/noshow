## 4. Stack y librerías

### 4.1 Backend

| Componente | Elección | Versión |
|---|---|---|
| Lenguaje | Python | **3.11** (fijo) |
| Framework | FastAPI | última 0.11x estable |
| Servidor ASGI | `uvicorn[standard]` | estable |
| ORM | SQLAlchemy 2.0 (**modo síncrono**, estilo 2.0 con `Mapped[]`) | ≥ 2.0 |
| Driver | `psycopg[binary]` (psycopg 3) | ≥ 3.1 |
| Migraciones | Alembic | estable |
| Validación/config | Pydantic v2 + `pydantic-settings` | v2 |
| CLI | Typer | estable |
| Zona horaria | `zoneinfo` (stdlib) + paquete `tzdata` | — |
| CSV | módulo `csv` de la stdlib (sin pandas) | — |
| Modelos FHIR | `fhir.resources` (submódulo `fhir.resources.R4B`, estructuralmente compatible con R4 para los recursos usados) | última estable |
| Pruebas | `pytest`, `pytest-cov`, `httpx` (TestClient) | — |
| Lint/format | `ruff` (lint + format) | — |

Gestión de dependencias: `backend/pyproject.toml` con dependencias fijadas (`==`). Instalación con `pip install -e ".[dev]"`.

### 4.2 Base de datos

- **PostgreSQL 15** (imagen `postgres:15-alpine`). Extensión requerida: `btree_gist` (para la restricción de exclusión de R6).

### 4.3 Frontend

| Componente | Elección |
|---|---|
| Framework | Angular (versión estable vigente soportada por `@ionic/angular` 8), **componentes standalone**, signals donde simplifique |
| UI | Ionic 8 (`@ionic/angular`), sin Capacitor (solo web) |
| HTTP | `HttpClient` de Angular con interceptores |
| Gráficos | `chart.js` + `ng2-charts` |
| Fechas | `DatePipe` con locale `es-CL` registrado; sin librerías extra |
| Pruebas | el runner que genere el CLI de Angular para esa versión |
| Lint | `@angular-eslint` (opcional si el CLI no lo trae) |

Creación del proyecto: `npx @ionic/cli start frontend blank --type=angular-standalone --no-git` (si la bandera cambió en la versión vigente del CLI, usar la equivalente para Angular standalone). Fijar versiones exactas en `package.json` (sin `^`) después de crear.

### 4.4 Infraestructura

- Local: Docker + Docker Compose.
- Producción: Google Cloud **Compute Engine e2-micro (nivel Always Free)** con Docker Compose (PostgreSQL + backend + Caddy). Detalle en sección 16.
- Proxy/HTTPS: **Caddy 2** (TLS automático con Let's Encrypt usando un hostname `sslip.io`).

---

