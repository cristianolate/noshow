## 5. Arquitectura y estructura del repositorio

### 5.1 Arquitectura

```
[Navegador: Angular+Ionic SPA]
        │  HTTPS  (mismo origen)
        ▼
[Caddy] ── /api/*  ──► [FastAPI (uvicorn, 1 worker)] ──► [PostgreSQL 15]
        └─ /*      ──► archivos estáticos de la SPA (www/)
```

- En producción la SPA y la API comparten origen → no se necesita CORS.
- En desarrollo local la SPA corre con `ng serve`/`ionic serve` y usa `proxy.conf.json` para redirigir `/api` a `http://localhost:8000`.
- Capas del backend: `api` (rutas, sin lógica) → `servicios` (casos de uso, transacciones) → `dominio` (reglas puras, sin BD) + `modelos` (ORM).
- Toda regla de negocio se implementa en `dominio/` o `servicios/`; las restricciones críticas (R5 inmutabilidad, R6 box) además se refuerzan **en la base de datos**.

### 5.2 Estructura de carpetas (obligatoria)

```
noshow/
├── README.md
├── ESPECIFICACION.md                # este documento
├── Makefile
├── .env.example
├── docker-compose.yml               # desarrollo local
├── docker-compose.prod.yml          # producción (VM GCP)
├── data/                            # archivos entregados por el desafío (sin modificar)
│   ├── agenda.csv
│   ├── lista_espera.csv
│   ├── centros.csv
│   ├── historial_asistencia.csv
│   ├── ejemplos_aceptacion.json
│   ├── CODIGOS_N231.md
│   └── LEEME.txt
├── backend/
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/0001_esquema_inicial.py
│   ├── app/
│   │   ├── main.py                  # crea FastAPI, registra routers y manejadores de error
│   │   ├── config.py                # Settings (pydantic-settings)
│   │   ├── db.py                    # engine, SessionLocal, get_db
│   │   ├── reloj.py                 # Reloj del sistema (sección 9)
│   │   ├── errores.py               # ErrorNegocio + handlers
│   │   ├── seguridad.py             # usuario actual (X-Usuario-Id) y roles
│   │   ├── modelos/                 # SQLAlchemy ORM (un archivo por agregado)
│   │   ├── esquemas/                # Pydantic (request/response)
│   │   ├── dominio/
│   │   │   ├── estados.py           # R1
│   │   │   ├── liberacion.py        # R2
│   │   │   ├── lista_espera.py      # R3 (clave de orden + texto «motivo»)
│   │   │   └── riesgo.py            # R7 (ventana)
│   │   ├── servicios/
│   │   │   ├── agenda.py
│   │   │   ├── citas.py
│   │   │   ├── cupos.py
│   │   │   ├── ofertas.py
│   │   │   ├── riesgo.py
│   │   │   ├── recordatorios.py
│   │   │   ├── auditoria.py
│   │   │   └── panel.py
│   │   ├── fhir/                    # fachada HL7 FHIR R4 (sección 22)
│   │   │   ├── sistemas.py          # URIs canónicas de CodeSystems e identificadores
│   │   │   ├── mapeos.py            # tablas de mapeo estado interno → código FHIR
│   │   │   ├── convertidores.py     # modelo interno → recurso FHIR
│   │   │   ├── capability.py        # CapabilityStatement
│   │   │   └── outcome.py           # OperationOutcome
│   │   ├── middleware_auditoria.py  # registro de eventos (sección 22.7)
│   │   ├── api/
│   │   │   ├── rutas_sistema.py
│   │   │   ├── rutas_usuarios.py
│   │   │   ├── rutas_catalogos.py
│   │   │   ├── rutas_agenda.py
│   │   │   ├── rutas_citas.py
│   │   │   ├── rutas_cupos.py
│   │   │   ├── rutas_ofertas.py
│   │   │   ├── rutas_recordatorios.py
│   │   │   ├── rutas_auditoria.py
│   │   │   ├── rutas_fhir.py
│   │   │   └── rutas_panel.py
│   │   ├── importador/
│   │   │   ├── mapeo_columnas.py    # ÚNICO lugar con nombres de columnas de los CSV
│   │   │   ├── normalizacion.py     # fechas, estados, prioridades, códigos
│   │   │   ├── catalogos_n231.py    # parser de CODIGOS_N231.md
│   │   │   └── importar.py          # orquestación + reporte
│   │   ├── semillas/
│   │   │   ├── usuarios.json
│   │   │   └── catalogos_n231.json  # generado desde CODIGOS_N231.md (ver 6.3)
│   │   └── cli.py                   # comandos Typer
│   └── tests/
│       ├── conftest.py
│       ├── unit/
│       ├── integracion/
│       ├── aceptacion/
│       ├── fhir/
│       └── rendimiento/
├── frontend/                        # proyecto Ionic Angular standalone
│   ├── proxy.conf.json
│   └── src/app/...
└── deploy/
    ├── Caddyfile
    ├── Caddyfile.local
    ├── setup-vm.sh
    └── DESPLIEGUE.md
```

---

