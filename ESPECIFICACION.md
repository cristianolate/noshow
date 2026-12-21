# ESPECIFICACIÓN TÉCNICA — «No-show: cupos que no se pierden» (agenda ambulatoria)

> **Para Claude Code:** este documento es la fuente de verdad del proyecto. Impleméntalo en el orden de la sección 18 (fases). Cuando algo no esté especificado aquí, elige la opción más simple que no contradiga ninguna regla y regístrala en `README.md › Decisiones`. Las únicas situaciones en que debes **detenerte y preguntar** al usuario están marcadas con **⛔ PUNTO DE VERIFICACIÓN**.

---

## 0. Índice

1. Objetivo y contexto
2. Alcance (obligatorio, «suma si…», fuera de alcance)
3. Glosario y convenciones
4. Stack y librerías
5. Arquitectura y estructura del repositorio
6. Datos de entrada e importación
7. Modelo de datos (DDL PostgreSQL 15)
8. Reglas de negocio → implementación
9. Reloj del sistema y fecha de referencia
10. API REST (contratos)
11. Frontend Angular + Ionic
12. Panel de la jefa (definición de métricas)
13. Recordatorios priorizados
14. Pruebas
15. Ejecución local
16. Despliegue en GCP (capa más económica)
17. README requerido
18. Plan de implementación por fases (con criterios de término)
19. Registro de decisiones y supuestos
20. Respuesta preparada: lista de espera de 5.000 personas
21. Matriz de trazabilidad (requisito → implementación → prueba)
22. Estándares de la industria de la salud (HL7 FHIR R4, CL Core, NT N°231, auditoría, marco legal)

---

## 1. Objetivo y contexto

Herramienta web para la **secretaria de admisión** de un centro médico ambulatorio ficticio que permite:

- ver la agenda del día por profesional y por box, con el estado de cada cita;
- registrar llegada, inasistencia, cancelación, etc., respetando una máquina de estados estricta;
- cuando se libera un cupo, saber **a quién ofrecérselo primero y por qué**, registrar la respuesta (aceptó / rechazó / no contestó) y pasar automáticamente a la siguiente persona;
- dejar **registro inmutable** de cada oferta.

Y para la **jefa del centro**: un panel con cupos liberados, recuperados, causas de pérdida e historial de ofertas.

Contexto del problema: se pierde ~1 de cada 5 horas de consulta; la lista de espera supera 6 semanas; hoy no hay orden ni registro de ofertas.

Todos los datos son **100 % ficticios**. Fecha de referencia oficial del dataset: **16-12-2026**. Zona horaria: **America/Santiago**.

---

## 2. Alcance

### 2.1 Obligatorio (historias de usuario)

| ID | Historia | Sección |
|---|---|---|
| HU1 | Secretaria ve la agenda del día por profesional y box, con estado de cada cita | 10.4, 11.4 |
| HU2 | Secretaria registra que alguien llegó, no asistió o canceló | 8.1, 10.5 |
| HU3 | Al liberarse un cupo, secretaria ve a quién ofrecerlo primero y por qué | 8.3–8.4, 10.7 |
| HU4 | Secretaria registra aceptó / rechazó / no contestó y pasa a la siguiente | 8.5, 10.8–10.9 |
| HU5 | Jefa ve cupos liberados, recuperados e historial de ofertas | 12, 10.10–10.11 |

### 2.2 «Suma si…» (TODO es obligatorio en este proyecto)

| ID | Ítem | Sección |
|---|---|---|
| S1 | Panel de la jefa con cupos liberados y recuperados | 12 |
| S2 | Recordatorios priorizados según riesgo de inasistencia | 13 |
| S3 | Uso en el modelo de los códigos oficiales de especialidad de la Norma Técnica N°231 | 6.3, 7 |
| S4 | URL desplegada para probar | 16 |

### 2.2 bis Requisito adicional del cliente: estándares de salud

| ID | Ítem | Sección |
|---|---|---|
| E1 | Fachada **HL7 FHIR R4** de solo lectura (Appointment, Slot, Schedule, Patient, Practitioner, PractitionerRole, Organization, Location, ServiceRequest, Task, AuditEvent) con mapeo explícito del modelo interno | 22.3–22.5 |
| E2 | Alineamiento con la **Guía de Implementación CL Core (HL7 Chile)** en lo que los datos permitan, sin declarar conformidad no verificada | 22.2, 22.6 |
| E3 | Terminología oficial **NT N°231 (MINSAL)** en todos los `CodeableConcept` de especialidad, tipo de consulta, tipo de identificador, región y comuna | 6.3, 22.4 |
| E4 | **Registro de auditoría** inmutable de accesos y cambios, compatible con FHIR AuditEvent (enfoque IHE ATNA) | 22.7 |
| E5 | Controles de **privacidad y seguridad** acordes al marco legal chileno de datos de salud | 22.8 |

### 2.3 Entregables obligatorios

1. Aplicación con interfaz (frontend) y API (backend).
2. Pruebas de las transiciones de estado y de la regla de la lista de espera (más las de la sección 14).
3. `README.md` con: cómo ejecutar, decisiones, qué quedó fuera, cómo se usó y validó la IA (sección 17).

### 2.4 Fuera de alcance (NO implementar)

- Login real: el usuario **elige su nombre de una lista** (sección 10.2). Sin contraseñas, sin JWT.
- Envío real de llamadas, SMS, WhatsApp o correos. Las llamadas/recordatorios solo se **registran**.
- Integración con ficha clínica.
- Creación/edición de pacientes, profesionales, boxes o de la lista de espera desde la UI (vienen de la importación).
- Agendamiento de citas nuevas desde la UI **excepto** la cita que se crea automáticamente al aceptar una oferta (sección 8.5).
- Escritura vía FHIR (create/update/delete), operaciones `$book`/`$find`, SMART on FHIR/OAuth2, mensajería HL7 v2 (SIU) y conectividad con servidores FHIR externos. La fachada FHIR es **solo lectura** (sección 22).
- Certificación formal de conformidad con perfiles CL Core (ver regla de `meta.profile` en 22.6).

---

## 3. Glosario y convenciones

| Término | Definición |
|---|---|
| Cita | Hora agendada para un paciente con un profesional, en un box, en una especialidad. |
| Estado de cita | Uno de: `agendada`, `confirmada`, `llego`, `atendida`, `cancelada`, `no_asistio` (identificadores sin tildes; en UI: «Agendada», «Confirmada», «Llegó», «Atendida», «Cancelada», «No asistió»). |
| Estados ocupantes | `agendada`, `confirmada`, `llego`, `atendida`. Son los que ocupan box y bloquean al paciente a esa hora. `cancelada` y `no_asistio` no ocupan. |
| Cupo | Hueco de agenda generado por una cancelación con ≥ 60 min de anticipación (R2). Hereda centro, profesional, box, especialidad, hora y duración de la cita cancelada. |
| Oferta | Registro inmutable de que se ofreció un cupo a una persona de la lista de espera, y su respuesta. |
| Lista de espera | Personas que esperan una especialidad en un centro, con prioridad clínica y fecha de ingreso. |
| Reloj del sistema / «ahora» | Instante actual según la sección 9 (simulado en demo, real en producción si se configura). |
| Fecha de referencia | Fecha local (America/Santiago) del reloj del sistema. Al iniciar la demo es **2026-12-16**. |
| Riesgo de inasistencia | Marca de pacientes con ≥ 2 `no_asistio` en los 90 días anteriores a la fecha de referencia (R7). |

Convenciones de código:

- Idioma del dominio: **español** (nombres de tablas, columnas, endpoints, mensajes). Código auxiliar puede estar en inglés.
- Fechas en API: ISO 8601 con offset (`2026-12-16T10:00:00-03:00`); fechas sin hora: `YYYY-MM-DD`. En UI: formato chileno `dd-mm-aaaa` y `HH:mm`.
- Toda fecha-hora se almacena como `TIMESTAMPTZ`. Toda conversión a fecha local usa `America/Santiago`.
- Todo texto visible en la UI en español de Chile.

---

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

## 6. Datos de entrada e importación

### 6.1 Archivos y columnas esperadas

Copiar los archivos entregados a `data/` **sin modificarlos**.

| Archivo | Columnas esperadas (según enunciado) |
|---|---|
| `agenda.csv` (~150 citas, 3 días) | `cita_id`, `fecha_hora`, `duracion_min`, `profesional_id`, `box`, especialidad (nombre) y su código, tipo de consulta, `paciente_id`, tipo de identificador, `estado` |
| `lista_espera.csv` (~40 personas) | `paciente_id`, especialidad y su código, `prioridad` (Alta/Media/Baja), `fecha_ingreso`, `centro_id` |
| `centros.csv` (2 centros) | centro, código DEIS (inventado), región, comuna |
| `historial_asistencia.csv` (6 meses) | `paciente_id`, `fecha`, estado final |
| `ejemplos_aceptacion.json` | casos de CA1–CA5 con resultado esperado |
| `CODIGOS_N231.md` | códigos NT N°231: especialidad, consulta clínica, tipo de identificador, región, comuna |
| `LEEME.txt` | aviso de datos ficticios, diccionario de columnas, fecha de referencia 16-12-2026 |

### 6.2 ⛔ PUNTO DE VERIFICACIÓN DE DATOS (Fase 1, antes de escribir el importador)

1. Leer `LEEME.txt`, `CODIGOS_N231.md`, los encabezados y 5 filas de cada CSV, y la estructura completa de `ejemplos_aceptacion.json`.
2. Escribir en `app/importador/mapeo_columnas.py` el mapeo **nombre real de columna → campo interno** de cada archivo. Ningún otro módulo debe usar nombres de columna de los CSV.
3. Determinar el **centro de cada cita** (necesario para R4 y para R6 por centro). Reglas, en este orden:
   - (a) si `agenda.csv` tiene columna de centro → usarla;
   - (b) si `LEEME.txt` documenta cómo derivarlo (p. ej., prefijo de `box` o de `profesional_id`) → aplicar esa regla y citarla en `README › Decisiones`;
   - (c) **si no se puede derivar con certeza: DETENERSE y preguntar al usuario.** No inventar una asignación.
4. Verificar los valores reales de `estado` en `agenda.csv` y de estado final en `historial_asistencia.csv`, y los formatos de fecha. Si aparece un valor que no se puede mapear inequívocamente a la tabla de 6.4: **DETENERSE y preguntar.**
5. Registrar en `README › Decisiones` el resultado de esta verificación.

### 6.3 Catálogos NT N°231 (S3)

- Parsear `CODIGOS_N231.md` (tablas Markdown) con `catalogos_n231.py` y generar `app/semillas/catalogos_n231.json` con la forma:
  ```json
  {
    "especialidad":       [{"codigo": "...", "glosa": "..."}],
    "tipo_consulta":      [{"codigo": "...", "glosa": "..."}],
    "tipo_identificador": [{"codigo": "...", "glosa": "..."}],
    "region":             [{"codigo": "...", "glosa": "..."}],
    "comuna":             [{"codigo": "...", "glosa": "...", "region_codigo": "..."}]
  }
  ```
  Si el parseo automático no es fiable por el formato del archivo, generar el JSON una sola vez a partir del archivo, revisarlo y versionarlo; el JSON versionado es la semilla oficial. Los códigos se copian **sin modificaciones** (como texto, preservando ceros a la izquierda).
- La tabla `especialidad` usa el **código oficial N°231 como clave primaria** y es referenciada por FK desde `cita`, `cupo` y `lista_espera`.
- El importador **rechaza** (y reporta) cualquier fila cuyo código de especialidad no exista en el catálogo. Si el código en el CSV no coincide con el catálogo pero el nombre sí, **no** corregir automáticamente: reportar.

### 6.4 Normalización

| Dato | Regla |
|---|---|
| Fechas-hora de agenda | Aceptar ISO (`2026-12-16T10:00`, `2026-12-16 10:00`) o `dd-mm-aaaa HH:MM`. Si viene sin offset, localizar en `America/Santiago`. |
| Fechas sin hora | Aceptar `YYYY-MM-DD` o `dd-mm-aaaa`. |
| Estados de cita | minúsculas, sin tildes, espacios→`_`: `agendada`, `confirmada`, `llego` (acepta «llegó»), `atendida`, `cancelada`, `no_asistio` (acepta «no asistió», «no_asistió», «no-asistio»). |
| Prioridad | `Alta`, `Media`, `Baja` (insensible a mayúsculas/tildes) → se guarda con mayúscula inicial. |
| Estado final del historial | Mismo normalizador que estados de cita. |
| IDs | Se guardan como texto, recortando espacios. |

### 6.5 Comportamiento del importador

Comando: `python -m app.cli importar --dir ../data [--reset]`.

Orden: catálogos → centros → pacientes → profesionales (derivados de agenda) → citas → lista de espera → historial → usuarios semilla → reloj inicial.

- Las citas se insertan **tal como vienen** (sin pasar por la máquina de estados), con `origen='importada'`, `fecha_hora_fin = fecha_hora + duracion_min`.
- Citas importadas en estado `cancelada` **no generan cupo** (no hay registro del momento de cancelación). Decisión documentada.
- Si una cita importada viola R6 (solape de box con otra cita en estado ocupante), **no se inserta** y se reporta.
- Filas inválidas se omiten y se reportan; el importador **nunca** aborta por una fila individual.
- Al terminar imprime y guarda `data/reporte_importacion.json`:
  ```json
  {"archivo": {"leidas": 0, "insertadas": 0, "rechazadas": [{"fila": 12, "motivo": "..."}]}}
  ```
- `--reset`: ejecuta `alembic downgrade base && alembic upgrade head` antes de importar (necesario porque las ofertas no pueden borrarse, ver R5).
- Idempotencia: sin `--reset`, si ya hay datos importados, el comando termina con error explicativo y no modifica nada.

---

## 7. Modelo de datos (DDL PostgreSQL 15)

La migración `0001_esquema_inicial.py` debe producir exactamente este esquema (puede escribirse con `op.execute` para triggers/constraints).

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- ===== Catálogos NT N°231 =====
CREATE TABLE especialidad (
  codigo  VARCHAR(20) PRIMARY KEY,          -- código oficial NT N°231
  glosa   TEXT NOT NULL
);

CREATE TABLE catalogo_n231 (
  tipo    VARCHAR(30) NOT NULL CHECK (tipo IN ('tipo_consulta','tipo_identificador','region','comuna')),
  codigo  VARCHAR(20) NOT NULL,
  glosa   TEXT NOT NULL,
  codigo_padre VARCHAR(20) NULL,            -- región de una comuna
  PRIMARY KEY (tipo, codigo)
);

-- ===== Maestros =====
CREATE TABLE centro (
  centro_id      VARCHAR(30) PRIMARY KEY,
  nombre         TEXT NOT NULL,
  codigo_deis    VARCHAR(20) NOT NULL UNIQUE,
  region_codigo  VARCHAR(20) NOT NULL,
  comuna_codigo  VARCHAR(20) NOT NULL
);

CREATE TABLE usuario (
  usuario_id  SERIAL PRIMARY KEY,
  nombre      TEXT NOT NULL,
  rol         VARCHAR(20) NOT NULL CHECK (rol IN ('secretaria','jefa')),
  centro_id   VARCHAR(30) NULL REFERENCES centro(centro_id),   -- NULL = todos los centros
  activo      BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE paciente (
  paciente_id                VARCHAR(30) PRIMARY KEY,
  tipo_identificador_codigo  VARCHAR(20) NULL   -- código NT N°231 (validado por la app contra catalogo_n231)
);

CREATE TABLE profesional (
  profesional_id  VARCHAR(30) PRIMARY KEY,
  centro_id       VARCHAR(30) NULL REFERENCES centro(centro_id)
);

-- ===== Citas =====
CREATE TABLE cita (
  cita_id               VARCHAR(30) PRIMARY KEY,
  centro_id             VARCHAR(30) NOT NULL REFERENCES centro(centro_id),
  profesional_id        VARCHAR(30) NOT NULL REFERENCES profesional(profesional_id),
  box                   VARCHAR(30) NOT NULL,
  especialidad_codigo   VARCHAR(20) NOT NULL REFERENCES especialidad(codigo),
  tipo_consulta_codigo  VARCHAR(20) NULL,
  paciente_id           VARCHAR(30) NOT NULL REFERENCES paciente(paciente_id),
  fecha_hora            TIMESTAMPTZ NOT NULL,
  duracion_min          INTEGER NOT NULL CHECK (duracion_min > 0),
  fecha_hora_fin        TIMESTAMPTZ NOT NULL,   -- = fecha_hora + duracion_min (lo calcula la app)
  estado                VARCHAR(20) NOT NULL CHECK (estado IN
                          ('agendada','confirmada','llego','atendida','cancelada','no_asistio')),
  origen                VARCHAR(20) NOT NULL DEFAULT 'importada' CHECK (origen IN ('importada','recuperada')),
  cupo_origen_id        BIGINT NULL,            -- FK a cupo (se agrega abajo) si origen='recuperada'
  motivo_cancelacion    VARCHAR(30) NULL CHECK (motivo_cancelacion IN
                          ('paciente_avisa','enfermedad','trabajo','transporte','otro','sin_informacion')),
  cancelada_en          TIMESTAMPTZ NULL,
  actualizada_en        TIMESTAMPTZ NOT NULL DEFAULT now(),
  CHECK (fecha_hora_fin > fecha_hora),
  -- R6: dos citas ocupantes no pueden solaparse en el mismo box del mismo centro
  CONSTRAINT cita_box_sin_solape EXCLUDE USING gist (
    centro_id WITH =,
    box WITH =,
    tstzrange(fecha_hora, fecha_hora_fin, '[)') WITH &&
  ) WHERE (estado IN ('agendada','confirmada','llego','atendida'))
);
CREATE INDEX idx_cita_fecha_centro ON cita (centro_id, fecha_hora);
CREATE INDEX idx_cita_paciente_fecha ON cita (paciente_id, fecha_hora);
CREATE SEQUENCE seq_cita_recuperada START 1;   -- ids 'REC-000001'

CREATE TABLE historial_estado_cita (       -- auditoría append-only
  id              BIGSERIAL PRIMARY KEY,
  cita_id         VARCHAR(30) NOT NULL REFERENCES cita(cita_id),
  estado_origen   VARCHAR(20) NULL,         -- NULL en la creación de una cita recuperada
  estado_destino  VARCHAR(20) NOT NULL,
  momento         TIMESTAMPTZ NOT NULL,     -- según reloj del sistema
  usuario_id      INTEGER NOT NULL REFERENCES usuario(usuario_id),
  observacion     TEXT NULL
);

-- ===== Lista de espera =====
CREATE TABLE lista_espera (
  lista_espera_id      BIGSERIAL PRIMARY KEY,
  paciente_id          VARCHAR(30) NOT NULL REFERENCES paciente(paciente_id),
  especialidad_codigo  VARCHAR(20) NOT NULL REFERENCES especialidad(codigo),
  centro_id            VARCHAR(30) NOT NULL REFERENCES centro(centro_id),
  prioridad            VARCHAR(5) NOT NULL CHECK (prioridad IN ('Alta','Media','Baja')),
  prioridad_orden      SMALLINT GENERATED ALWAYS AS
                         (CASE prioridad WHEN 'Alta' THEN 1 WHEN 'Media' THEN 2 ELSE 3 END) STORED,
  fecha_ingreso        DATE NOT NULL,
  estado               VARCHAR(10) NOT NULL DEFAULT 'activa' CHECK (estado IN ('activa','asignada')),
  asignada_cupo_id     BIGINT NULL
);
CREATE UNIQUE INDEX uq_lista_espera_activa
  ON lista_espera (paciente_id, especialidad_codigo, centro_id) WHERE estado = 'activa';
-- Índice que materializa R3 (ver sección 20)
CREATE INDEX idx_lista_espera_orden
  ON lista_espera (especialidad_codigo, centro_id, prioridad_orden, fecha_ingreso, paciente_id)
  WHERE estado = 'activa';

-- ===== Cupos =====
CREATE TABLE cupo (
  cupo_id               BIGSERIAL PRIMARY KEY,
  cita_origen_id        VARCHAR(30) NOT NULL UNIQUE REFERENCES cita(cita_id),
  centro_id             VARCHAR(30) NOT NULL REFERENCES centro(centro_id),
  profesional_id        VARCHAR(30) NOT NULL REFERENCES profesional(profesional_id),
  box                   VARCHAR(30) NOT NULL,
  especialidad_codigo   VARCHAR(20) NOT NULL REFERENCES especialidad(codigo),
  tipo_consulta_codigo  VARCHAR(20) NULL,
  fecha_hora            TIMESTAMPTZ NOT NULL,
  fecha_hora_fin        TIMESTAMPTZ NOT NULL,
  duracion_min          INTEGER NOT NULL,
  estado                VARCHAR(20) NOT NULL CHECK (estado IN
                          ('disponible','ofreciendo','recuperado','sin_candidatos','expirado')),
  liberado_en           TIMESTAMPTZ NOT NULL,
  cerrado_en            TIMESTAMPTZ NULL,
  cita_recuperada_id    VARCHAR(30) NULL REFERENCES cita(cita_id)
);
CREATE INDEX idx_cupo_fecha_estado ON cupo (centro_id, fecha_hora, estado);
ALTER TABLE cita ADD CONSTRAINT fk_cita_cupo_origen FOREIGN KEY (cupo_origen_id) REFERENCES cupo(cupo_id);
ALTER TABLE lista_espera ADD CONSTRAINT fk_le_cupo FOREIGN KEY (asignada_cupo_id) REFERENCES cupo(cupo_id);

-- ===== Ofertas (R5: inmutables) =====
CREATE TABLE oferta (
  oferta_id            BIGSERIAL PRIMARY KEY,
  cupo_id              BIGINT NOT NULL REFERENCES cupo(cupo_id),
  lista_espera_id      BIGINT NOT NULL REFERENCES lista_espera(lista_espera_id),
  paciente_id          VARCHAR(30) NOT NULL REFERENCES paciente(paciente_id),
  orden_en_cupo        INTEGER NOT NULL,       -- 1ª, 2ª, 3ª oferta de este cupo
  posicion_en_lista    INTEGER NOT NULL,       -- posición entre elegibles al momento de ofrecer (siempre 1)
  prioridad            VARCHAR(5) NOT NULL,    -- snapshot
  fecha_ingreso        DATE NOT NULL,          -- snapshot
  motivo               TEXT NOT NULL,          -- «por qué» (snapshot del texto mostrado)
  ofrecida_en          TIMESTAMPTZ NOT NULL,
  ofrecida_por         INTEGER NOT NULL REFERENCES usuario(usuario_id),
  respuesta            VARCHAR(15) NOT NULL DEFAULT 'pendiente' CHECK (respuesta IN
                          ('pendiente','acepta','rechaza','no_contesta','expirada')),
  respondida_en        TIMESTAMPTZ NULL,
  respondida_por       INTEGER NULL REFERENCES usuario(usuario_id),  -- NULL si 'expirada' (sistema)
  observacion          TEXT NULL,
  UNIQUE (cupo_id, paciente_id),
  UNIQUE (cupo_id, orden_en_cupo)
);
CREATE UNIQUE INDEX uq_oferta_pendiente_por_cupo ON oferta (cupo_id) WHERE respuesta = 'pendiente';
CREATE INDEX idx_oferta_paciente_pendiente ON oferta (paciente_id) WHERE respuesta = 'pendiente';
CREATE INDEX idx_oferta_fecha ON oferta (ofrecida_en);

-- Trigger de inmutabilidad
CREATE FUNCTION oferta_inmutable() RETURNS trigger AS $$
BEGIN
  IF TG_OP = 'DELETE' THEN
    RAISE EXCEPTION 'OFERTA_INMUTABLE: las ofertas no se pueden borrar' USING ERRCODE = 'P0001';
  END IF;
  -- UPDATE: solo se permite pasar de 'pendiente' a una respuesta final, sin tocar otras columnas
  IF OLD.respuesta <> 'pendiente' OR NEW.respuesta = 'pendiente'
     OR NEW.oferta_id <> OLD.oferta_id OR NEW.cupo_id <> OLD.cupo_id
     OR NEW.lista_espera_id <> OLD.lista_espera_id OR NEW.paciente_id <> OLD.paciente_id
     OR NEW.orden_en_cupo <> OLD.orden_en_cupo OR NEW.posicion_en_lista <> OLD.posicion_en_lista
     OR NEW.prioridad <> OLD.prioridad OR NEW.fecha_ingreso <> OLD.fecha_ingreso
     OR NEW.motivo <> OLD.motivo OR NEW.ofrecida_en <> OLD.ofrecida_en
     OR NEW.ofrecida_por <> OLD.ofrecida_por THEN
    RAISE EXCEPTION 'OFERTA_INMUTABLE: solo se puede registrar una vez la respuesta de una oferta pendiente'
      USING ERRCODE = 'P0001';
  END IF;
  RETURN NEW;
END $$ LANGUAGE plpgsql;

CREATE TRIGGER trg_oferta_inmutable
  BEFORE UPDATE OR DELETE ON oferta FOR EACH ROW EXECUTE FUNCTION oferta_inmutable();
-- TRUNCATE: trigger de sentencia (sin OLD/NEW), rechaza siempre
CREATE FUNCTION oferta_no_truncate() RETURNS trigger AS $$
BEGIN
  RAISE EXCEPTION 'OFERTA_INMUTABLE: las ofertas no se pueden borrar' USING ERRCODE = 'P0001';
END $$ LANGUAGE plpgsql;

CREATE TRIGGER trg_oferta_no_truncate
  BEFORE TRUNCATE ON oferta FOR EACH STATEMENT EXECUTE FUNCTION oferta_no_truncate();
```

`historial_estado_cita` también es append-only: trigger análogo que rechaza `UPDATE` y `DELETE`.

```sql
-- ===== Historial de asistencia (importado) =====
CREATE TABLE historial_asistencia (
  id            BIGSERIAL PRIMARY KEY,
  paciente_id   VARCHAR(30) NOT NULL REFERENCES paciente(paciente_id),
  fecha         DATE NOT NULL,
  estado_final  VARCHAR(20) NOT NULL
);
CREATE INDEX idx_hist_asist_paciente ON historial_asistencia (paciente_id, fecha) WHERE estado_final = 'no_asistio';

-- ===== Recordatorios (S2) =====
CREATE TABLE recordatorio (
  recordatorio_id  BIGSERIAL PRIMARY KEY,
  cita_id          VARCHAR(30) NOT NULL REFERENCES cita(cita_id),
  registrado_en    TIMESTAMPTZ NOT NULL,
  usuario_id       INTEGER NOT NULL REFERENCES usuario(usuario_id),
  resultado        VARCHAR(20) NOT NULL CHECK (resultado IN ('confirma','no_contesta','mensaje_dejado')),
  observacion      TEXT NULL
);

-- ===== Auditoría (E4, sección 22.7) =====
CREATE TABLE evento_auditoria (
  id               BIGSERIAL PRIMARY KEY,
  registrado_en    TIMESTAMPTZ NOT NULL DEFAULT now(),   -- hora REAL del servidor (nunca la simulada)
  momento_sistema  TIMESTAMPTZ NOT NULL,                 -- reloj del sistema (sección 9)
  usuario_id       INTEGER NULL REFERENCES usuario(usuario_id),  -- NULL si la petición no identificó usuario
  accion           CHAR(1) NOT NULL CHECK (accion IN ('C','R','U','D','E')),
  interaccion      VARCHAR(30) NOT NULL,                 -- read | search-type | create | update | operation
  metodo_http      VARCHAR(10) NOT NULL,
  ruta             TEXT NOT NULL,                        -- plantilla de ruta, SIN query string
  http_status      SMALLINT NOT NULL,
  resultado        SMALLINT NOT NULL CHECK (resultado IN (0,4,8,12)),  -- códigos AuditEvent.outcome
  entidades        JSONB NOT NULL DEFAULT '[]'::jsonb,   -- [{"tipo":"Patient","id":"PAC-052"}, ...] (máx. 500)
  entidades_truncadas BOOLEAN NOT NULL DEFAULT FALSE,
  ip_origen        INET NULL
);
CREATE INDEX idx_auditoria_fecha ON evento_auditoria (registrado_en);
CREATE INDEX idx_auditoria_entidades ON evento_auditoria USING gin (entidades jsonb_path_ops);
-- Append-only: trigger análogo al de oferta que rechaza UPDATE, DELETE y TRUNCATE.

-- ===== Configuración =====
CREATE TABLE configuracion (
  clave  VARCHAR(50) PRIMARY KEY,
  valor  TEXT NOT NULL
);
-- clave 'reloj_offset_segundos' (sección 9)
```

Pacientes que aparecen solo en `lista_espera.csv` o `historial_asistencia.csv` se crean en `paciente` con `tipo_identificador_codigo = NULL`.

---

## 8. Reglas de negocio → implementación

### 8.1 R1 — Máquina de estados de la cita

Definición única en `app/dominio/estados.py`:

```python
TRANSICIONES: dict[str, frozenset[str]] = {
    "agendada":   frozenset({"confirmada", "cancelada", "no_asistio"}),
    "confirmada": frozenset({"llego", "cancelada", "no_asistio"}),
    "llego":      frozenset({"atendida"}),
    "atendida":   frozenset(),
    "cancelada":  frozenset(),
    "no_asistio": frozenset(),
}
ESTADOS_OCUPANTES = frozenset({"agendada", "confirmada", "llego", "atendida"})

def validar_transicion(origen: str, destino: str) -> None:
    """Lanza ErrorNegocio('TRANSICION_INVALIDA', 409) si destino not in TRANSICIONES[origen]."""

def acciones_permitidas(estado: str) -> list[str]:
    """Lista ordenada de destinos válidos; la UI dibuja botones solo con esto."""
```

Reglas estrictas derivadas del enunciado:

- La cadena principal es lineal: `agendada → confirmada → llego → atendida`. **No** existe `agendada → llego` (decisión literal; documentar en README).
- Transición al mismo estado: inválida.
- Toda transición rechazada responde **HTTP 409** con código `TRANSICION_INVALIDA` y detalle `{estado_actual, estado_solicitado, permitidos}` (CA4).
- Toda transición aceptada inserta una fila en `historial_estado_cita` con `momento = reloj.ahora()` y el usuario.
- El backend **no** valida la hora para `llego`/`no_asistio` (el enunciado no lo exige); la UI solo muestra «No asistió» cuando `ahora >= fecha_hora` (ayuda visual, sección 11.4).
- Las transiciones se ejecutan con `SELECT ... FOR UPDATE` sobre la cita.

### 8.2 R2 — Liberación de cupo

`app/dominio/liberacion.py`:

```python
ANTICIPACION_MINIMA = timedelta(minutes=60)

def libera_cupo(estado_destino: str, fecha_hora: datetime, ahora: datetime) -> tuple[bool, str | None]:
    if estado_destino == "no_asistio":
        return False, "NO_ASISTIO_NO_LIBERA"
    if estado_destino != "cancelada":
        return False, None
    if fecha_hora - ahora >= ANTICIPACION_MINIMA:
        return True, None
    return False, "MENOS_DE_60_MIN"
```

- Exactamente 60 minutos antes → **libera**. 59 min 59 s → no libera. Cancelación después de la hora de inicio → no libera (diferencia negativa).
- Al liberar, en la **misma transacción** de la cancelación se crea la fila `cupo` con `estado='disponible'`, `liberado_en=ahora` y los datos copiados de la cita.
- Si no libera, **no** se crea cupo y no se puede ofrecer (CA3).
- La cancelación exige `motivo_cancelacion` (default `sin_informacion` si no se envía) y guarda `cancelada_en = ahora`.

### 8.3 R3 — Orden de la lista de espera

Clave de orden (única definición, `app/dominio/lista_espera.py`):

```python
def clave_orden(e) -> tuple:
    return (PRIORIDAD_ORDEN[e.prioridad],  # Alta=1, Media=2, Baja=3
            e.fecha_ingreso,               # más antigua primero
            e.paciente_id,                 # desempate determinista (decisión propia)
            e.lista_espera_id)
```

- La consulta SQL de candidatos usa `ORDER BY prioridad_orden, fecha_ingreso, paciente_id, lista_espera_id` (idéntico). Una prueba de propiedad verifica que el orden SQL coincide con `sorted(..., key=clave_orden)` sobre datos aleatorios.
- El riesgo de inasistencia **se muestra** en la lista de candidatos pero **no altera el orden** (R3 es estricta).

### 8.4 R4 — Elegibilidad de candidatos

Una entrada de `lista_espera` es **elegible** para un cupo si y solo si:

1. `estado = 'activa'`;
2. `especialidad_codigo = cupo.especialidad_codigo`;
3. `centro_id = cupo.centro_id`;
4. el paciente **no** tiene ninguna cita en estado ocupante que se solape con `[cupo.fecha_hora, cupo.fecha_hora_fin)` (en cualquier centro);
5. el paciente **no** recibió ya una oferta para este mismo cupo (cualquier respuesta) — implementa el «pasa a la siguiente» de R5;
6. el paciente **no** tiene una oferta `pendiente` en otro cupo cuyo intervalo se solape con este (evita ofrecer dos horas simultáneas a la vez).

Consulta de referencia (`servicios/cupos.py`):

```sql
SELECT le.*
FROM lista_espera le
WHERE le.estado = 'activa'
  AND le.especialidad_codigo = :esp
  AND le.centro_id = :centro
  AND NOT EXISTS (SELECT 1 FROM oferta o WHERE o.cupo_id = :cupo_id AND o.paciente_id = le.paciente_id)
  AND NOT EXISTS (SELECT 1 FROM cita c
                  WHERE c.paciente_id = le.paciente_id
                    AND c.estado IN ('agendada','confirmada','llego','atendida')
                    AND tstzrange(c.fecha_hora, c.fecha_hora_fin, '[)') && tstzrange(:ini, :fin, '[)'))
  AND NOT EXISTS (SELECT 1 FROM oferta o2 JOIN cupo k ON k.cupo_id = o2.cupo_id
                  WHERE o2.paciente_id = le.paciente_id AND o2.respuesta = 'pendiente'
                    AND o2.cupo_id <> :cupo_id
                    AND tstzrange(k.fecha_hora, k.fecha_hora_fin, '[)') && tstzrange(:ini, :fin, '[)'))
ORDER BY le.prioridad_orden, le.fecha_ingreso, le.paciente_id, le.lista_espera_id
LIMIT :limite;
```

Además se calcula `total_elegibles` (mismo `WHERE`, `COUNT(*)`) y, si `incluir_excluidos=true`, la lista de entradas activas de la misma especialidad y centro que fallan 4, 5 o 6, con `motivo_exclusion` ∈ {`TIENE_CITA_A_ESA_HORA`, `YA_OFRECIDO_EN_ESTE_CUPO`, `OFERTA_PENDIENTE_EN_CUPO_SIMULTANEO`}.

#### Texto «por qué» (motivo) — determinista

Para el candidato en posición `p` (1-based) con `n = total_elegibles`:

- Base: `«Prioridad {P}; en lista de espera desde {dd-mm-aaaa} ({d} días).»` donde `d = fecha_referencia − fecha_ingreso`.
- Si `p = 1` y `n = 1`: añadir `«Única persona elegible.»`
- Si `p = 1` y `n > 1`, comparar con el candidato 2 (`q`):
  - prioridades distintas → `«Va antes que {q.paciente_id} por prioridad clínica ({P} sobre {Q}).»`
  - misma prioridad, fechas distintas → `«Misma prioridad que {q.paciente_id}; ingresó antes ({f_p} vs {f_q}).»`
  - todo igual → `«Empata con {q.paciente_id} en prioridad y fecha; desempate por identificador.»`
- Si `p > 1`, comparar con el candidato `p−1` (`r`) con frases simétricas: `«Después de {r.paciente_id} por prioridad clínica…»`, `«Misma prioridad que {r.paciente_id}, pero ingresó después ({f_p} vs {f_r}).»`, etc.
- Si el paciente está en riesgo: añadir `«Atención: riesgo de inasistencia ({k} inasistencias en 90 días).»` (informativo).

El motivo mostrado al ofrecer se guarda como snapshot en `oferta.motivo`.

### 8.5 R5 — Flujo de ofertas

Estados del cupo:

```
disponible ──(ofrecer)──► ofreciendo ──(acepta)──► recuperado
     │                        │  ▲
     │                        │  └─(rechaza / no_contesta y hay siguiente elegible: nueva oferta automática)
     │                        └──(rechaza / no_contesta y NO hay siguiente)──► sin_candidatos
     └──(ofrecer y NO hay elegibles)──► sin_candidatos
sin_candidatos ──(ofrecer, si ahora hay elegibles)──► ofreciendo
{disponible, ofreciendo, sin_candidatos} ──(ahora >= fecha_hora)──► expirado
```

Operaciones (todas con `SELECT ... FOR UPDATE` sobre la fila `cupo`, y llamando antes a `expirar_vencidos()`):

1. **Ofrecer** (`POST /api/cupos/{id}/ofertas`): permitido si `estado ∈ {disponible, sin_candidatos}`, no hay oferta pendiente y `ahora < cupo.fecha_hora`. Toma el **primer elegible** (la secretaria no elige a otra persona: el orden es obligatorio) y crea `oferta(respuesta='pendiente', orden_en_cupo = max+1, posicion_en_lista = 1, snapshots, motivo)`. Cupo → `ofreciendo`. Si no hay elegibles: cupo → `sin_candidatos`, respuesta 200 con `oferta: null`.
2. **Responder** (`POST /api/ofertas/{id}/respuesta`): solo si `respuesta='pendiente'` (si no → 409 `OFERTA_YA_RESPONDIDA`).
   - `rechaza` / `no_contesta`: se registra la respuesta; **en la misma transacción** se crea automáticamente la oferta al siguiente elegible (cupo sigue `ofreciendo`) o, si no hay, cupo → `sin_candidatos`. (CA2)
   - `acepta`: se revalida R4(4) y R6. Si falla → 409 (`PACIENTE_CON_CITA_A_ESA_HORA` o `BOX_OCUPADO`) y la oferta **sigue pendiente** (la UI indica registrar «rechaza» con observación). Si pasa: se registra la respuesta; se crea la cita `REC-{nextval:06d}` con `origen='recuperada'`, `estado='confirmada'` (la persona confirmó por teléfono), mismos centro/profesional/box/especialidad/hora/duración, `tipo_consulta_codigo` copiado de la cita de origen, `cupo_origen_id`; se inserta `historial_estado_cita (NULL → confirmada, observacion='Cupo recuperado #{cupo_id}')`; la entrada de lista de espera pasa a `estado='asignada'`, `asignada_cupo_id`; cupo → `recuperado`, `cerrado_en=ahora`, `cita_recuperada_id`.
3. **Expirar** (`expirar_vencidos(ahora)`): para todo cupo con `estado ∈ {disponible, ofreciendo, sin_candidatos}` y `fecha_hora <= ahora`: oferta pendiente → `respuesta='expirada'`, `respondida_en=ahora`, `respondida_por=NULL`; cupo → `expirado`, `cerrado_en=ahora`. Se invoca al inicio de: `GET /api/agenda`, `GET /api/cupos*`, `POST /api/cupos/{id}/ofertas`, `POST /api/ofertas/{id}/respuesta`, `GET /api/panel/*`.
4. **Inmutabilidad:** no existe endpoint de borrado ni edición de ofertas. La BD lo refuerza con triggers (sección 7). Un intento directo de `DELETE`/`UPDATE` indebido debe fallar (prueba en 14).

Una cita recuperada que luego se cancela con ≥ 60 min genera un **nuevo** cupo (otra fila) siguiendo el mismo flujo.

### 8.6 R6 — Box sin solape

- Restricción de exclusión `cita_box_sin_solape` (sección 7): misma `centro_id` + `box` + intervalos `[inicio, fin)` solapados, solo entre estados ocupantes. Citas consecutivas (10:00–10:30 y 10:30–11:00) **sí** se permiten.
- El servicio verifica antes de insertar/reactivar y responde 409 `BOX_OCUPADO`; si aun así la BD rechaza (carrera), se captura `IntegrityError`/`ExclusionViolation` con nombre de constraint `cita_box_sin_solape` y se traduce a 409 `BOX_OCUPADO`.

### 8.7 R7 — Riesgo de inasistencia

- `fecha_referencia` = fecha local del reloj del sistema (sección 9), salvo que un endpoint reciba `fecha_referencia` explícita.
- Ventana: `[fecha_referencia − 90 días, fecha_referencia]`, **ambos extremos inclusive**. Para 2026-12-16 la ventana es 2026-09-17 … 2026-12-16.
- Eventos: unión (con eliminación de duplicados por `(paciente_id, fecha)`) de:
  - `historial_asistencia` con `estado_final='no_asistio'`;
  - `cita` con `estado='no_asistio'` (fecha local de `fecha_hora`).
- `en_riesgo = conteo >= 2`.
- Cálculo en lote (una sola consulta para todos los pacientes de una vista; prohibido N+1):

```sql
WITH eventos AS (
  SELECT paciente_id, fecha FROM historial_asistencia
   WHERE estado_final = 'no_asistio' AND fecha BETWEEN :ini AND :ref AND paciente_id = ANY(:ids)
  UNION
  SELECT paciente_id, (fecha_hora AT TIME ZONE 'America/Santiago')::date FROM cita
   WHERE estado = 'no_asistio' AND paciente_id = ANY(:ids)
     AND (fecha_hora AT TIME ZONE 'America/Santiago')::date BETWEEN :ini AND :ref
)
SELECT paciente_id, COUNT(*) AS inasistencias, ARRAY_AGG(fecha ORDER BY fecha) AS fechas
FROM eventos GROUP BY paciente_id;
```

- Objeto devuelto en la API: `{"en_riesgo": bool, "inasistencias_90d": int, "fechas": ["2026-10-05", "2026-11-20"], "fecha_referencia": "2026-12-16"}`.
- CA5: PAC-052 con inasistencias el 05-10 y 20-11 → al abrir la agenda del 16-12 aparece con la marca.

---

## 9. Reloj del sistema y fecha de referencia

Necesario porque el dataset está fechado en diciembre de 2026 y R2/R7 dependen de «ahora».

- `app/reloj.py` expone `class Reloj: def ahora(self) -> datetime` (aware, America/Santiago) y la dependencia FastAPI `get_reloj()`.
- Variable `CLOCK_MODE`:
  - `simulado` (por defecto en local y en la demo desplegada): `ahora = now_real + offset`, con `offset` leído de `configuracion.reloj_offset_segundos`. El reloj **avanza** en tiempo real desde el instante fijado.
  - `real`: `ahora = now_real` (offset ignorado; el endpoint PUT responde 409 `RELOJ_NO_EDITABLE`).
- `RELOJ_INICIAL` (default `2026-12-16T08:00:00-03:00`): el importador fija el offset para que `ahora` sea ese instante al terminar la importación.
- Endpoints: `GET /api/sistema/reloj`, `PUT /api/sistema/reloj` (`{"ahora": "2026-12-16T09:30:00-03:00"}`), `POST /api/sistema/reloj/reiniciar` (vuelve a `RELOJ_INICIAL`).
- En pruebas, `get_reloj` se reemplaza con `dependency_overrides` por un reloj fijo.
- La UI muestra el reloj simulado en la barra superior con un botón «Cambiar hora (demo)».

---

## 10. API REST (contratos)

Prefijo: `/api`. JSON UTF-8. Documentación automática en `/api/docs` (Swagger) y `/api/openapi.json`.

### 10.1 Errores (formato único)

```json
{"error": {"codigo": "TRANSICION_INVALIDA", "mensaje": "No se puede pasar de 'atendida' a 'no_asistio'.", "detalle": {"estado_actual": "atendida", "estado_solicitado": "no_asistio", "permitidos": []}}}
```

| HTTP | Códigos |
|---|---|
| 401 | `USUARIO_REQUERIDO`, `USUARIO_INVALIDO` |
| 403 | `ROL_NO_AUTORIZADO` |
| 404 | `NO_ENCONTRADO` |
| 409 | `TRANSICION_INVALIDA`, `BOX_OCUPADO`, `CUPO_NO_DISPONIBLE`, `CUPO_VENCIDO`, `OFERTA_PENDIENTE_EXISTENTE`, `OFERTA_YA_RESPONDIDA`, `PACIENTE_CON_CITA_A_ESA_HORA`, `RELOJ_NO_EDITABLE`, `OFERTA_INMUTABLE` |
| 422 | validación de esquema (formato FastAPI, envuelto en el formato único con código `VALIDACION`) |

### 10.2 Usuario actual (sin login real)

- Todas las rutas salvo `GET /api/salud` y `GET /api/usuarios` exigen cabecera `X-Usuario-Id: <int>` de un usuario activo.
- Semilla `app/semillas/usuarios.json` (nombres ficticios):

| usuario_id | nombre | rol | centro_id |
|---|---|---|---|
| 1 | Carolina Muñoz | secretaria | 1er centro de `centros.csv` |
| 2 | Javiera Soto | secretaria | 2º centro de `centros.csv` |
| 3 | Patricia Rojas | jefa | NULL (todos) |

Matriz de permisos:

| Recurso | secretaria | jefa |
|---|---|---|
| Agenda, citas, cupos, candidatos, ofertas (lectura) | ✅ | ✅ |
| Transiciones de cita, ofrecer, responder oferta, registrar recordatorio | ✅ | ❌ 403 |
| Panel (`/api/panel/*`) | ❌ 403 | ✅ |
| Reloj (GET/PUT) | ✅ | ✅ |

### 10.3 Sistema, usuarios, catálogos

- `GET /api/salud` → `{"estado": "ok", "bd": "ok"}`
- `GET /api/usuarios` → `[{"usuario_id": 1, "nombre": "Carolina Muñoz", "rol": "secretaria", "centro_id": "..."}]`
- `GET /api/sistema/reloj` → `{"ahora": "...", "fecha_referencia": "2026-12-16", "modo": "simulado", "editable": true}`
- `PUT /api/sistema/reloj` body `{"ahora": "<ISO>"}` → mismo objeto.
- `POST /api/sistema/reloj/reiniciar` → mismo objeto.
- `GET /api/catalogos` →
  ```json
  {"centros": [{"centro_id": "...", "nombre": "...", "codigo_deis": "...", "region": {"codigo": "...", "glosa": "..."}, "comuna": {"codigo": "...", "glosa": "..."}}],
   "especialidades": [{"codigo": "...", "glosa": "..."}],
   "estados_cita": [{"valor": "agendada", "etiqueta": "Agendada"}],
   "motivos_cancelacion": [{"valor": "paciente_avisa", "etiqueta": "Paciente avisa"}],
   "fechas_con_agenda": ["2026-12-15", "2026-12-16", "2026-12-17"]}
  ```

### 10.4 Agenda (HU1)

`GET /api/agenda?fecha=YYYY-MM-DD&centro_id=...&agrupar_por=profesional|box`

- `fecha` default: fecha de referencia. `centro_id` default: centro del usuario; si es NULL, el primero. `agrupar_por` default `profesional`.
- Incluye **todas** las citas del día (todos los estados), ordenadas por `fecha_hora`, luego `cita_id`.

```json
{
  "fecha": "2026-12-16", "centro_id": "C1", "agrupado_por": "profesional",
  "ahora": "2026-12-16T09:12:00-03:00", "fecha_referencia": "2026-12-16",
  "resumen": {"total": 52, "por_estado": {"agendada": 20, "confirmada": 10, "llego": 3, "atendida": 12, "cancelada": 4, "no_asistio": 3},
              "cupos_abiertos": 2, "pacientes_en_riesgo": 5},
  "grupos": [
    {"clave": "PROF-07", "etiqueta": "PROF-07 · Cardiología",
     "citas": [{
       "cita_id": "CIT-0031", "fecha_hora": "2026-12-16T10:00:00-03:00", "fecha_hora_fin": "2026-12-16T10:30:00-03:00",
       "duracion_min": 30, "profesional_id": "PROF-07", "box": "B3", "centro_id": "C1",
       "especialidad": {"codigo": "...", "glosa": "Cardiología"},
       "tipo_consulta": {"codigo": "...", "glosa": "..."},
       "paciente": {"paciente_id": "PAC-052", "tipo_identificador": {"codigo": "...", "glosa": "..."}},
       "estado": "agendada", "origen": "importada",
       "riesgo_inasistencia": {"en_riesgo": true, "inasistencias_90d": 2, "fechas": ["2026-10-05", "2026-11-20"], "fecha_referencia": "2026-12-16"},
       "acciones_permitidas": ["confirmada", "cancelada", "no_asistio"],
       "cupo": null
     }]}
  ]
}
```

- `cupo` (si la cita generó cupo): `{"cupo_id": 12, "estado": "ofreciendo"}`.

### 10.5 Citas (HU2)

- `GET /api/citas/{cita_id}` → objeto cita (mismo formato que en agenda).
- `GET /api/citas/{cita_id}/historial` → `[{"estado_origen": "agendada", "estado_destino": "confirmada", "momento": "...", "usuario": {"usuario_id": 1, "nombre": "..."}, "observacion": null}]`
- `POST /api/citas/{cita_id}/transiciones`
  - Body: `{"estado_destino": "cancelada", "motivo_cancelacion": "enfermedad", "observacion": "Llamó a las 8:10"}` (`motivo_cancelacion` solo aplica a `cancelada`; se ignora en otros destinos).
  - 200:
    ```json
    {"cita": { ... },
     "cupo_liberado": true,
     "cupo": {"cupo_id": 12, "estado": "disponible"},
     "motivo_no_liberado": null}
    ```
    Con cancelación a 30 min: `cupo_liberado=false`, `cupo=null`, `motivo_no_liberado="MENOS_DE_60_MIN"`. Con `no_asistio`: `motivo_no_liberado="NO_ASISTIO_NO_LIBERA"`. Otros destinos: ambos `null`/`false`.
  - 409 `TRANSICION_INVALIDA` (CA4).

### 10.6 Cupos

- `GET /api/cupos?fecha=&centro_id=&estado=` → `[{"cupo_id": 12, "cita_origen_id": "...", "fecha_hora": "...", "duracion_min": 30, "profesional_id": "...", "box": "...", "especialidad": {...}, "estado": "ofreciendo", "ofertas_realizadas": 1, "oferta_pendiente": {"oferta_id": 5, "paciente_id": "PAC-022"}}]`
- `GET /api/cupos/{id}` → cupo + `ofertas` (todas, por `orden_en_cupo`) + `oferta_pendiente` + `cita_recuperada` (si existe).

### 10.7 Candidatos (HU3)

`GET /api/cupos/{id}/candidatos?limite=20&incluir_excluidos=false`

```json
{
  "cupo": {"cupo_id": 12, "estado": "disponible", "...": "..."},
  "criterio_orden": "Prioridad clínica (Alta > Media > Baja); a igual prioridad, fecha de ingreso más antigua; desempate: identificador del paciente.",
  "total_elegibles": 3,
  "candidatos": [
    {"posicion": 1, "lista_espera_id": 7, "paciente_id": "PAC-022", "prioridad": "Alta",
     "fecha_ingreso": "2026-11-28", "dias_en_espera": 18,
     "riesgo_inasistencia": {"en_riesgo": false, "inasistencias_90d": 0, "fechas": [], "fecha_referencia": "2026-12-16"},
     "motivo": "Prioridad Alta; en lista de espera desde 28-11-2026 (18 días). Misma prioridad que PAC-014; ingresó antes (28-11-2026 vs 01-12-2026)."}
  ],
  "excluidos": []
}
```

Si el cupo está `recuperado` o `expirado`: 200 con `candidatos: []` y `total_elegibles: 0`.

### 10.8 Ofrecer

`POST /api/cupos/{id}/ofertas` (body vacío o `{"observacion": "..."}`)

- 201: `{"oferta": {oferta completa}, "cupo": {...}}`
- 200 sin elegibles: `{"oferta": null, "cupo": {"estado": "sin_candidatos", ...}}`
- 409: `CUPO_NO_DISPONIBLE` (recuperado/expirado), `CUPO_VENCIDO` (`ahora >= fecha_hora`), `OFERTA_PENDIENTE_EXISTENTE`.

Oferta completa:
```json
{"oferta_id": 5, "cupo_id": 12, "paciente_id": "PAC-022", "lista_espera_id": 7, "orden_en_cupo": 1,
 "prioridad": "Alta", "fecha_ingreso": "2026-11-28", "motivo": "...",
 "ofrecida_en": "...", "ofrecida_por": {"usuario_id": 1, "nombre": "Carolina Muñoz"},
 "respuesta": "pendiente", "respondida_en": null, "respondida_por": null, "observacion": null}
```

### 10.9 Responder oferta (HU4)

`POST /api/ofertas/{id}/respuesta` body `{"respuesta": "acepta|rechaza|no_contesta", "observacion": "opcional"}`

200:
```json
{"oferta": {...respondida...},
 "cupo": {...},
 "siguiente_oferta": {...} | null,
 "cita_creada": {...} | null}
```

### 10.10 Historial de ofertas (HU5)

- `GET /api/ofertas?desde=&hasta=&centro_id=&especialidad_codigo=&respuesta=&paciente_id=&pagina=1&tamano=50` → `{"total": 123, "pagina": 1, "tamano": 50, "items": [{oferta completa + "cupo": {fecha_hora, profesional_id, box, especialidad}}]}` ordenado por `ofrecida_en DESC, oferta_id DESC`. Filtros de fecha sobre la fecha local de `ofrecida_en`.
- `GET /api/ofertas/export.csv` (mismos filtros, sin paginación): CSV UTF-8 con BOM, separador `;`, columnas: `oferta_id;cupo_id;fecha_cupo;hora_cupo;especialidad_codigo;especialidad;profesional_id;box;paciente_id;prioridad;fecha_ingreso;orden_en_cupo;ofrecida_en;ofrecida_por;respuesta;respondida_en;respondida_por;observacion`.

### 10.11 Panel, riesgo y recordatorios

- `GET /api/panel/resumen` y `GET /api/panel/serie-diaria`: sección 12.
- `GET /api/pacientes/{paciente_id}/riesgo?fecha_referencia=` → objeto de riesgo.
- `GET /api/recordatorios` y `POST /api/recordatorios`: sección 13.

### 10.12 Auditoría y FHIR

- `GET /api/auditoria?desde=&hasta=&usuario_id=&paciente_id=&accion=&pagina=&tamano=` (solo jefa): eventos de `evento_auditoria`, orden `registrado_en DESC`. El filtro `paciente_id` busca con `entidades @> '[{"tipo":"Patient","id":"..."}]'`.
- Fachada FHIR R4 bajo `/api/fhir/*`: sección 22.5.
- Matriz de permisos ampliada: `/api/fhir/*` lectura para ambos roles, salvo `/api/fhir/AuditEvent` y `/api/auditoria` (solo jefa).

---

## 11. Frontend Angular + Ionic

### 11.1 Rutas

| Ruta | Página | Rol | Guard |
|---|---|---|---|
| `/seleccionar-usuario` | Selección de usuario | — | — |
| `/agenda` | Agenda del día | ambos | usuario seleccionado |
| `/cupos/:id` | Detalle de cupo y ofertas | ambos (acciones solo secretaria) | usuario |
| `/recordatorios` | Recordatorios priorizados | secretaria | usuario + rol |
| `/ofertas` | Historial de ofertas | ambos | usuario |
| `/panel` | Panel de la jefa | jefa | usuario + rol |
| `/auditoria` | Registro de auditoría (tabla paginada con filtros de 10.12) | jefa | usuario + rol |
| `**` | redirige a `/agenda` (o a `/seleccionar-usuario` si no hay usuario) | | |

Ruta inicial tras elegir usuario: secretaria → `/agenda`; jefa → `/panel`.

### 11.2 Núcleo (`src/app/core/`)

- `modelos.ts`: interfaces TypeScript idénticas a los esquemas de la API (sección 10).
- `api.service.ts`: un método por endpoint; base URL `environment.apiBaseUrl` (`/api` en ambos entornos; en desarrollo el proxy redirige).
- `usuario.service.ts`: usuario actual en `localStorage` (`noshow.usuario`), signal `usuarioActual`.
- `usuario.interceptor.ts`: añade `X-Usuario-Id`.
- `error.interceptor.ts`: muestra `ion-toast` (color `danger`, 4 s) con `error.mensaje`; si 401 limpia el usuario y navega a `/seleccionar-usuario`.
- `rol.guard.ts`, `usuario.guard.ts`.
- `reloj.service.ts`: consulta `/api/sistema/reloj` al iniciar y cada 60 s.

### 11.3 Layout

- `ion-split-pane` con `ion-menu` lateral: Agenda, Recordatorios (secretaria), Historial de ofertas, Panel (jefa), Auditoría (jefa), Cambiar usuario.
- Pie de página fijo: «Datos 100 % ficticios · Prototipo sin autenticación real · API FHIR R4: /api/fhir/metadata».
- Barra superior: nombre de la página, componente `reloj-sistema` (muestra `ahora` como `Mié 16-12-2026 09:12 (simulado)` y botón que abre `ion-modal` con `ion-datetime` para fijar la hora y botón «Reiniciar»), nombre y rol del usuario.
- Diseño pensado para escritorio (secretaria en su puesto) y usable en tablet (≥ 768 px).

### 11.4 Página Agenda (HU1, HU2)

- Controles: selector de fecha (`ion-datetime` en popover, limitado a `fechas_con_agenda` + fecha de referencia), selector de centro (`ion-select`), `ion-segment` «Por profesional | Por box», buscador por `paciente_id`, filtro por estado (chips múltiples).
- Tarjetas resumen: total, por estado, cupos abiertos, pacientes en riesgo.
- Lista por grupo (`ion-list` con `ion-item-divider` por profesional/box). Cada cita muestra: hora inicio–fin, `paciente_id`, especialidad (glosa + código N231 en tooltip), box o profesional (el que no es el agrupador), tipo de consulta, `estado-chip` (color por estado), `riesgo-badge` (ícono de alerta naranjo «Riesgo de inasistencia» con tooltip: «2 inasistencias en 90 días: 05-10-2026, 20-11-2026»), badge «Recuperada» si `origen='recuperada'`.
- Acciones (solo secretaria): botones generados **exclusivamente** desde `acciones_permitidas`:
  - `confirmada` → «Confirmar»; `llego` → «Llegó»; `atendida` → «Atendida»; `no_asistio` → «No asistió» (visible solo si `ahora >= fecha_hora`); `cancelada` → «Cancelar» abre `ion-alert` con radio de motivos + campo observación.
- Tras cancelar: si `cupo_liberado` → toast verde «Cupo liberado. ¿Ofrecerlo ahora?» con botón que navega a `/cupos/{id}`; si `MENOS_DE_60_MIN` → toast amarillo «Cancelación con menos de 60 minutos: el cupo no se ofrece.».
- Cita con cupo: chip «Cupo: {estado}» clicable → `/cupos/{id}`.
- Colores de estado: agendada `medium`, confirmada `primary`, llego `tertiary`, atendida `success`, cancelada `dark`, no_asistio `danger`.
- Recarga automática cada 60 s y tras cada acción.

### 11.5 Página Cupo (HU3, HU4)

- Cabecera: especialidad, fecha/hora, duración, profesional, box, centro, estado del cupo, cita de origen, cuenta regresiva hasta la hora del cupo.
- Sección «A quién ofrecer»: texto `criterio_orden`; tabla de candidatos (posición, paciente, prioridad, fecha de ingreso, días en espera, riesgo, motivo). La fila 1 destacada. Toggle «Ver excluidos y por qué».
- Botón principal «Ofrecer a {PAC-xxx}» (solo si no hay oferta pendiente y estado lo permite).
- Tarjeta «Oferta en curso» (si pendiente): paciente, motivo, hora de oferta y tres botones grandes: «Aceptó» (verde), «Rechazó» (rojo), «No contestó» (gris), con campo de observación opcional. Al responder rechaza/no_contesta la UI muestra inmediatamente la `siguiente_oferta` (toast: «Se pasó a {PAC-xxx}»). Si `acepta`: banner verde «Cupo recuperado: cita {REC-…} creada para {PAC-…}».
- Línea de tiempo de ofertas (inmutable, todas): orden, paciente, ofrecida en/por, respuesta, respondida en/por, observación.
- Jefa: misma vista en solo lectura.

### 11.6 Página Recordatorios (S2): sección 13.

### 11.7 Página Historial de ofertas (HU5)

- Filtros: rango de fechas, centro, especialidad, respuesta, paciente. Tabla paginada (`ion-grid`), botón «Exportar CSV» (descarga `export.csv` con los filtros).

### 11.8 Página Panel (S1, HU5): sección 12.

### 11.9 Componentes compartidos

`estado-chip`, `riesgo-badge`, `reloj-sistema`, `kpi-card`, `filtro-fechas`, `tabla-ofertas` (reutilizada en Cupo, Historial y Panel).

---

## 12. Panel de la jefa (definición de métricas)

`GET /api/panel/resumen?desde=YYYY-MM-DD&hasta=YYYY-MM-DD&centro_id=&especialidad_codigo=`

Defaults: `desde`/`hasta` = mínima y máxima fecha con citas. Todas las fechas se filtran por **fecha local de `fecha_hora` de la cita o del cupo** (no por la fecha de la acción).

| Métrica | Definición exacta |
|---|---|
| `citas_programadas` | citas con `origen='importada'` en el rango |
| `citas_recuperadas` | citas con `origen='recuperada'` en el rango |
| `atendidas` | citas en estado `atendida` |
| `cancelaciones` | citas en estado `cancelada` (cualquier origen) |
| `cancelaciones_con_cupo` | cancelaciones que generaron fila en `cupo` |
| `cancelaciones_tardias` | `cancelaciones − cancelaciones_con_cupo` |
| `no_asistio` | citas en estado `no_asistio` |
| `cupos_liberados` | filas de `cupo` en el rango |
| `cupos_recuperados` | cupos con `estado='recuperado'` |
| `cupos_perdidos` | cupos con `estado ∈ {sin_candidatos, expirado}` |
| `cupos_en_curso` | cupos con `estado ∈ {disponible, ofreciendo}` |
| `tasa_recuperacion` | `cupos_recuperados / cupos_liberados` (null si 0) |
| `horas_perdidas` | `no_asistio + cancelaciones_tardias + cupos_perdidos` (cantidad) y `minutos_perdidos` (suma de `duracion_min` de esas citas/cupos) |
| `tasa_perdida` | `horas_perdidas / citas_programadas` (null si 0) — comparable con la línea base «1 de cada 5» |

Respuesta:

```json
{
  "filtros": {"desde": "2026-12-15", "hasta": "2026-12-17", "centro_id": null, "especialidad_codigo": null},
  "kpis": {"citas_programadas": 150, "citas_recuperadas": 4, "atendidas": 60, "cancelaciones": 12,
           "cancelaciones_con_cupo": 7, "cancelaciones_tardias": 5, "no_asistio": 14,
           "cupos_liberados": 7, "cupos_recuperados": 4, "cupos_perdidos": 2, "cupos_en_curso": 1,
           "tasa_recuperacion": 0.571, "horas_perdidas": 21, "minutos_perdidos": 630, "tasa_perdida": 0.14},
  "causas_perdida": [
    {"causa": "no_asistio", "etiqueta": "No asistió", "cantidad": 14, "minutos": 420},
    {"causa": "cancelacion_tardia", "etiqueta": "Cancelación con menos de 60 min", "cantidad": 5, "minutos": 150},
    {"causa": "cupo_sin_candidatos", "etiqueta": "Cupo sin candidatos elegibles", "cantidad": 1, "minutos": 30},
    {"causa": "cupo_expirado", "etiqueta": "Cupo vencido sin aceptación", "cantidad": 1, "minutos": 30}
  ],
  "motivos_cancelacion": [{"motivo": "enfermedad", "etiqueta": "Enfermedad", "cantidad": 4}],
  "ofertas": {"total": 15, "acepta": 4, "rechaza": 6, "no_contesta": 4, "expirada": 0, "pendiente": 1,
              "promedio_ofertas_por_cupo_recuperado": 2.25},
  "por_especialidad": [{"especialidad": {"codigo": "...", "glosa": "Cardiología"},
                         "citas_programadas": 30, "no_asistio": 3, "cupos_liberados": 2, "cupos_recuperados": 1, "tasa_recuperacion": 0.5}]
}
```

`promedio_ofertas_por_cupo_recuperado` = ofertas de cupos recuperados / cupos recuperados.

`GET /api/panel/serie-diaria?desde&hasta&centro_id&especialidad_codigo` → `[{"fecha": "2026-12-16", "liberados": 3, "recuperados": 2, "perdidos": 1, "no_asistio": 5}]` (una fila por día del rango, con ceros).

UI del panel:
- Filtros (rango, centro, especialidad).
- Fila de `kpi-card`: Cupos liberados, Cupos recuperados, Tasa de recuperación (%), Horas perdidas, Tasa de pérdida (%) con referencia «línea base ~20 %».
- Gráfico de barras agrupadas por día (liberados / recuperados / perdidos) — `ng2-charts`.
- Gráfico de barras horizontales «¿Por qué se pierden?» (`causas_perdida`) + tabla de motivos de cancelación.
- Tabla por especialidad.
- Embudo de ofertas (total → acepta / rechaza / no_contesta / expirada).
- Tabla de últimas 20 ofertas con enlace «Ver historial completo» → `/ofertas`.

---

## 13. Recordatorios priorizados (S2)

`GET /api/recordatorios?fecha=YYYY-MM-DD&centro_id=`

- `fecha` default: día siguiente a la fecha de referencia (si no hay citas ese día, la UI permite elegir otra).
- Incluye citas del día en estado **`agendada`** (las `confirmada` ya no requieren recordatorio).
- Orden: `en_riesgo DESC`, `inasistencias_90d DESC`, `fecha_hora ASC`, `cita_id ASC`.
- Cada ítem: datos de la cita + `riesgo_inasistencia` + `prioridad_recordatorio` (1..n) + `motivo` (p. ej. «Riesgo de inasistencia: 2 inasistencias en 90 días» / «1 inasistencia en 90 días» / «Sin inasistencias recientes») + `ultimo_recordatorio` (`{resultado, registrado_en, usuario}` o null).

`POST /api/recordatorios` body `{"cita_id": "...", "resultado": "confirma|no_contesta|mensaje_dejado", "observacion": "..."}`:
- Inserta fila en `recordatorio` (simulado: no se envía nada).
- Si `resultado='confirma'` y la cita está `agendada`: ejecuta la transición `agendada → confirmada` (mismo servicio de R1, con historial). Si la cita ya no está `agendada`, registra el recordatorio igualmente y no transiciona.
- 201: `{"recordatorio": {...}, "cita": {...}}`.

UI: lista ordenada con número de prioridad, badge de riesgo, hora, paciente, especialidad, último intento; botones «Confirmó», «No contestó», «Dejé mensaje». Leyenda superior: «Orden: primero pacientes con riesgo de inasistencia, luego por cantidad de inasistencias recientes y hora de la cita. No se envían mensajes reales.»

---

## 14. Pruebas

### 14.1 Infraestructura

- Las pruebas de backend corren contra **PostgreSQL real** (base `noshow_test` en el mismo contenedor de desarrollo; nunca SQLite, porque R5/R6 dependen de triggers y constraints de PostgreSQL).
- `conftest.py`: crea la BD de prueba si no existe, aplica `alembic upgrade head` una vez por sesión; cada prueba corre dentro de una transacción con SAVEPOINT y rollback al final; fixtures `reloj_fijo(ahora)`, `cliente(usuario_id)`, fábricas `crear_centro`, `crear_cita`, `crear_entrada_lista`, `crear_historial`.
- Comando: `make test` (= `pytest -m "not rendimiento" --cov=app`). Cobertura mínima: **85 %** en `app/dominio` y `app/servicios`.

### 14.2 Unitarias (`tests/unit`)

| Archivo | Casos mínimos |
|---|---|
| `test_estados.py` | Parametrizado sobre **las 36 combinaciones** origen×destino: válidas exactamente las 7 de `TRANSICIONES`; resto lanza `TRANSICION_INVALIDA`. `acciones_permitidas` por estado. |
| `test_liberacion.py` | 60 min exactos → libera; 59 min 59 s → no; 30 min → no (CA3); cancelación tras la hora → no; `no_asistio` → `NO_ASISTIO_NO_LIBERA`; destino `confirmada` → no aplica. |
| `test_orden_lista_espera.py` | Datos de CA1 → orden PAC-022, PAC-014, PAC-031; Baja después de Media aunque sea más antigua; desempate por `paciente_id`; generación del texto `motivo` para los 3 casos de comparación. |
| `test_riesgo_ventana.py` | Ventana de 2026-12-16 = [2026-09-17, 2026-12-16]; evento el 2026-09-17 cuenta, el 2026-09-16 no; 1 evento → sin riesgo; 2 → riesgo; duplicado mismo día (historial + cita) cuenta 1. |

### 14.3 Integración (`tests/integracion`)

| Archivo | Casos mínimos |
|---|---|
| `test_api_transiciones.py` | Flujo completo agendada→confirmada→llego→atendida vía API con historial (4 filas); cada transición inválida devuelve 409 con formato de error; `agendada→llego` → 409; jefa → 403. |
| `test_cancelacion_cupo.py` | Cancelar a ≥ 60 min crea cupo `disponible` con datos copiados; a 30 min no crea cupo y `motivo_no_liberado='MENOS_DE_60_MIN'`; `no_asistio` no crea cupo. |
| `test_candidatos.py` | R4: excluye otra especialidad, otro centro, `asignada`, paciente con cita solapada (en cualquier centro), ya ofrecido en el cupo, oferta pendiente en cupo simultáneo; no excluye cita adyacente (termina justo a la hora de inicio). |
| `test_flujo_ofertas.py` | Ofrecer → pendiente; segunda oferta con pendiente → 409; rechaza → siguiente automática; no_contesta → siguiente; último rechaza → `sin_candidatos`; acepta → cita `REC-000001` confirmada, lista `asignada`, cupo `recuperado`; responder dos veces → 409 `OFERTA_YA_RESPONDIDA`; ofrecer con `ahora >= fecha_hora` → expira y 409 `CUPO_NO_DISPONIBLE`/`CUPO_VENCIDO`. |
| `test_inmutabilidad_ofertas.py` | `DELETE FROM oferta` → excepción; `UPDATE` de respuesta ya respondida → excepción; `UPDATE` de `motivo` → excepción; `TRUNCATE` → excepción; no existe ruta DELETE (`/api/ofertas/{id}` DELETE → 405). |
| `test_box.py` | Insertar cita solapada en mismo box/centro → `BOX_OCUPADO`; adyacente → OK; mismo box en otro centro → OK; solapada con una cita `cancelada` → OK. |
| `test_agenda.py` | Agrupación por profesional y por box; orden; `acciones_permitidas`; riesgo calculado en lote (verificar número de consultas ≤ 5 por request con un contador de eventos SQLAlchemy). |
| `test_recordatorios.py` | Orden por riesgo; solo `agendada`; `confirma` transiciona a `confirmada`. |
| `test_panel.py` | Escenario armado a mano con valores esperados exactos para todos los KPIs de la sección 12; secretaria → 403. |
| `test_importador.py` | Con CSV mínimos de prueba en `tests/datos/`: conteos, normalización de estados y fechas, rechazo de especialidad inexistente, rechazo de solape de box, cancelada importada sin cupo, reporte JSON. |
| `test_importacion_real.py` | Importa `data/` real (`--reset`): sin excepciones; todas las especialidades existen en catálogo N231; reporte generado. Marcar `@pytest.mark.datos_reales` (se omite solo si `data/agenda.csv` no existe). |

### 14.4 Aceptación (`tests/aceptacion`)

`test_criterios_aceptacion.py` — un test por criterio, con escenario explícito (años 2026):

| Test | Escenario | Verificación |
|---|---|---|
| `test_ca1` | Cupo Cardiología liberado (código N231 de Cardiología del catálogo); lista: PAC-014 (Alta, 2026-12-01), PAC-022 (Alta, 2026-11-28), PAC-031 (Media, 2026-11-20), mismo centro | `GET candidatos` → `candidatos[0].paciente_id == "PAC-022"`, luego PAC-014, PAC-031 |
| `test_ca2` | CA1 + ofrecer a PAC-022 + respuesta `rechaza` | `siguiente_oferta.paciente_id == "PAC-014"`; `GET /cupos/{id}` → 2 ofertas: (1, PAC-022, rechaza), (2, PAC-014, pendiente) |
| `test_ca3` | Cita 10:00, reloj 09:30, cancelar | `cupo_liberado == false`; no existe fila `cupo` para esa cita; no hay forma de ofrecer (no hay `cupo_id`) |
| `test_ca4` | Cita en `atendida`, transición a `no_asistio` | 409 `TRANSICION_INVALIDA`; estado sigue `atendida`; sin fila nueva en historial |
| `test_ca5` | PAC-052 con `no_asistio` en historial el 2026-10-05 y el 2026-11-20; cita de PAC-052 el 2026-12-16; reloj 2026-12-16 | `GET /agenda?fecha=2026-12-16` → la cita de PAC-052 tiene `riesgo_inasistencia.en_riesgo == true` |

`test_ejemplos_json.py` — carga `data/ejemplos_aceptacion.json` y ejecuta **cada** caso del archivo contra la API con un adaptador escrito tras inspeccionar su estructura (Fase 1). Reglas: ningún caso puede omitirse ni marcarse `skip`; si un caso no se puede mapear, el test falla con mensaje explícito y se pregunta al usuario. Si el archivo no existe, el test falla.

### 14.4 bis FHIR y auditoría (`tests/fhir`, `tests/integracion`)

| Archivo | Casos mínimos |
|---|---|
| `test_mapeos_fhir.py` | Parametrizado: cada uno de los 6 estados de cita → `Appointment.status` y `participant.status` de la tabla 22.4.2; cada estado de cupo → `Slot.status`; cada respuesta de oferta → `Task.status` + `businessStatus`; prioridad → `ServiceRequest.priority` + extensión. Una tabla de mapeo incompleta (estado interno sin entrada) hace fallar el test. |
| `test_recursos_fhir_validos.py` | Para cada tipo de recurso de 22.4 generado desde datos de prueba: `parse_obj` con `fhir.resources.R4B` sin errores; `resourceType` correcto; invariantes de Appointment (`start` y `end` presentes salvo `cancelled`; `cancelationReason` solo si `cancelled`). |
| `test_api_fhir.py` | `GET /api/fhir/metadata` → CapabilityStatement con `fhirVersion "4.0.1"` y los recursos/búsquedas de 22.5; búsquedas devuelven `Bundle` tipo `searchset` con `total` y `fullUrl`; `Content-Type: application/fhir+json`; recurso inexistente → 404 con `OperationOutcome`; parámetro no soportado → 400 con `OperationOutcome`; POST/PUT/DELETE → 405 con `OperationOutcome`; secretaria en `/AuditEvent` → 403. |
| `test_fhir_coherencia.py` | Tras el flujo de CA2 + aceptación: el `Slot` está `busy`, existen 3 `Task` (rejected, completed…) enlazadas al `Slot`, la nueva `Appointment` referencia `slot` y `basedOn`; la cita de PAC-052 en `/api/fhir/Appointment?date=2026-12-16` coincide con `/api/agenda`. |
| `test_auditoria.py` | Cada request a `/api/*` (salvo exclusiones de 22.7) crea exactamente 1 evento; la transición de CA4 rechazada genera evento con `resultado=4`; el evento de agenda lista los `Patient` expuestos; la `ruta` no contiene query string; `UPDATE`/`DELETE`/`TRUNCATE` sobre `evento_auditoria` fallan; `registrado_en` usa hora real aunque el reloj esté simulado. |

`make fhir-validate` (opcional, requiere Java 17): descarga el validador oficial de HL7 (`validator_cli.jar`), exporta con `python -m app.cli exportar-fhir --dir build/fhir` un recurso de cada tipo y los valida contra FHIR 4.0.1. Resultado documentado en el README.

### 14.5 Rendimiento (`tests/rendimiento`, `pytest -m rendimiento`)

`test_lista_5000.py`:
- Sembrar 5.000 entradas activas en una especialidad/centro (prioridades y fechas aleatorias con semilla fija), 5.000 citas distribuidas, y 1 cupo.
- Ejecutar `GET /api/cupos/{id}/candidatos?limite=20` 50 veces: **p95 < 150 ms** en local.
- Ejecutar `EXPLAIN` de la consulta de candidatos y afirmar que usa `idx_lista_espera_orden` (Index Scan) y no `Seq Scan` sobre `lista_espera`. (Ejecutar `ANALYZE` antes.)
- Verificar con datos aleatorios que el orden SQL == `sorted(key=clave_orden)`.

### 14.6 Frontend

- Pruebas unitarias mínimas con el runner del CLI: `estado-chip` (etiqueta y color por estado), función que mapea `acciones_permitidas` a botones (no dibuja acciones no permitidas), `usuario.interceptor` (añade cabecera).
- `npm run build` sin errores y sin warnings de presupuesto en modo producción.

### 14.7 Prueba manual guiada (documentar en README como «Guion de demo»)

1. Elegir «Carolina Muñoz». 2. Agenda 16-12, reloj 08:00. 3. Cancelar una cita de Cardiología de las 10:00 → cupo liberado. 4. Abrir cupo → candidatos con motivo. 5. Ofrecer → Rechazó → pasa al siguiente → Aceptó → cita REC creada y visible en agenda. 6. Cambiar reloj a 09:31 y cancelar otra de 10:00 → no libera. 7. Intentar marcar una atendida como no asistió (botón no aparece; por API → 409). 8. Ver PAC-052 con marca de riesgo. 9. Recordatorios del 17-12. 10. Cambiar a «Patricia Rojas» → panel.

---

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

## 16. Despliegue en GCP (capa más económica)

**Decisión:** una VM **Compute Engine e2-micro** del nivel *Always Free* (regiones elegibles de EE. UU.; usar `us-central1`), con Docker Compose ejecutando PostgreSQL 15, el backend y Caddy. Motivo: Cloud SQL no tiene nivel gratuito permanente; Cloud Run + Cloud SQL tendría costo mensual. El nivel gratuito de Compute Engine incluye una e2-micro al mes y no cobra la IP externa de esa instancia; confirmar condiciones vigentes en https://cloud.google.com/free/docs/free-cloud-features antes de crear recursos.

### 16.1 Recursos

| Recurso | Configuración |
|---|---|
| VM | `e2-micro`, `us-central1-a`, Debian 12, disco **pd-standard 30 GB** (dentro del límite gratuito) |
| Red | IP externa estática reservada en la misma región; reglas de firewall `allow-http` (80) y `allow-https` (443) mediante tags |
| Dominio | `<ip-con-guiones>.sslip.io` (p. ej., `34-123-45-67.sslip.io`), resuelve a la IP sin comprar dominio |
| TLS | Caddy (Let's Encrypt automático) |

### 16.2 `docker-compose.prod.yml`

- `db`: `postgres:15-alpine`, sin puerto publicado, volumen `pgdata`, `command: postgres -c shared_buffers=64MB -c max_connections=20 -c work_mem=4MB`, `mem_limit: 300m`.
- `backend`: build `backend/`, `uvicorn ... --workers 1`, `CLOCK_MODE=simulado`, `mem_limit: 300m`, sin puerto publicado.
- `web`: `caddy:2-alpine`, puertos 80/443, volúmenes `./frontend/www:/srv`, `./deploy/Caddyfile:/etc/caddy/Caddyfile`, `caddy_data`.

`deploy/Caddyfile`:
```
{$DOMINIO} {
  encode gzip
  header {
    Strict-Transport-Security "max-age=31536000"
    X-Content-Type-Options "nosniff"
    Referrer-Policy "no-referrer"
    X-Frame-Options "DENY"
    Content-Security-Policy "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'"
    -Server
  }
  handle /api/* { reverse_proxy backend:8000 }
  handle {
    root * /srv
    try_files {path} /index.html
    file_server
  }
}
```

### 16.3 Procedimiento (documentar en `deploy/DESPLIEGUE.md` con comandos exactos)

1. `gcloud compute addresses create noshow-ip --region=us-central1`
2. `gcloud compute instances create noshow-vm --zone=us-central1-a --machine-type=e2-micro --image-family=debian-12 --image-project=debian-cloud --boot-disk-size=30GB --boot-disk-type=pd-standard --address=noshow-ip --tags=http-server,https-server`
3. `gcloud compute firewall-rules create allow-http-https --allow=tcp:80,tcp:443 --target-tags=http-server,https-server` (si no existen).
4. `gcloud compute ssh noshow-vm` y ejecutar `deploy/setup-vm.sh`: instala Docker + plugin compose, crea **swap de 2 GB** (la VM tiene 1 GB de RAM), clona el repositorio.
5. **Construir el frontend localmente** (`npm run build`; Angular no debe compilarse en la e2-micro) y copiar `frontend/www` con `gcloud compute scp --recurse`.
6. En la VM: crear `.env.prod` (contraseña fuerte de PostgreSQL, `DOMINIO=<ip>.sslip.io`), `docker compose -f docker-compose.prod.yml up -d --build`.
7. `docker compose -f docker-compose.prod.yml exec backend python -m app.cli importar --dir /data --reset` (montar `data/` en el contenedor como solo lectura).
8. Verificar `https://<ip>.sslip.io/api/salud` y la SPA; anotar la URL en el README.
9. Actualizaciones: `git pull` + rebuild del backend + nuevo `www` + `alembic upgrade head`.

Respaldo opcional: cron diario `pg_dump` a archivo local en la VM (conservar 7).

---

## 17. README requerido

`README.md` en español con estas secciones, en este orden:

1. **Qué es** (2–3 líneas) y **URL desplegada**.
2. **Cómo ejecutar** (local rápido, prod-like, pruebas, rendimiento).
3. **Guion de demo** (sección 14.7).
4. **Cómo se cumplen las reglas** (tabla R1–R7 → archivo/función → prueba).
5. **Criterios de aceptación** (CA1–CA5 → test).
6. **Decisiones** (incluir todas las de la sección 19 + las de la verificación de datos 6.2).
7. **Qué dejé fuera** (sección 2.4 + cualquier recorte).
7 bis. **Estándares de salud**: tabla 22.1 con el estado de cada estándar (implementado / alineado / fuera de alcance), tabla de mapeo a FHIR (22.4), ejemplos de `curl` a `/api/fhir/*`, resultado de `make fhir-validate` y brechas conocidas frente a CL Core.
8. **Pregunta de defensa: 5.000 personas** (sección 20, con resultado medido de `make test-perf`).
9. **Uso y validación de la IA**: qué se generó con Claude Code, qué se revisó manualmente, cómo se validó (pruebas que fallaban antes de implementar, revisión de SQL con `EXPLAIN`, verificación contra `ejemplos_aceptacion.json`, revisión de cada regla contra el enunciado), errores de la IA detectados y corregidos.
10. **Datos**: aviso de datos 100 % ficticios y fecha de referencia 16-12-2026.

---

## 18. Plan de implementación por fases

Cada fase termina solo cuando se cumplen sus criterios. Hacer commit al cierre de cada fase.

### Fase 0 — Andamiaje
- Estructura de carpetas (5.2), `pyproject.toml`, `docker-compose.yml`, `Makefile`, `.env.example`, `ruff`.
- FastAPI con `/api/salud`; proyecto Ionic Angular standalone creado con proxy.
- ✅ `make db`, `make api`, `make front` funcionan; `/api/salud` → ok.

### Fase 1 — Verificación de datos y catálogos
- Ejecutar el ⛔ punto de verificación 6.2. Crear `mapeo_columnas.py`, `catalogos_n231.json`.
- ✅ Mapeo completo; centro de cada cita resuelto o pregunta hecha; estructura de `ejemplos_aceptacion.json` documentada en un comentario de `test_ejemplos_json.py`.

### Fase 2 — Esquema e importador
- Migración 0001 (sección 7), modelos ORM, importador (6.5), semilla de usuarios, reloj inicial.
- ✅ `make import` sin errores; `reporte_importacion.json` revisado; `test_importador.py` y `test_inmutabilidad_ofertas.py` y `test_box.py` en verde.

### Fase 3 — Dominio y citas
- `dominio/*`, servicio y rutas de citas, agenda, reloj, usuarios, catálogos, riesgo, manejo de errores, seguridad por cabecera.
- ✅ `test_estados`, `test_liberacion`, `test_riesgo_ventana`, `test_api_transiciones`, `test_cancelacion_cupo`, `test_agenda`, CA3, CA4, CA5 en verde.

### Fase 4 — Cupos y ofertas
- Candidatos, motivo, ofrecer, responder, expirar, historial y export CSV.
- ✅ `test_orden_lista_espera`, `test_candidatos`, `test_flujo_ofertas`, CA1, CA2, `test_ejemplos_json` en verde.

### Fase 5 — Recordatorios y panel
- Servicios y rutas de 12 y 13.
- ✅ `test_recordatorios`, `test_panel` en verde; cobertura ≥ 85 % en dominio/servicios.

### Fase 5 bis — Estándares de salud (sección 22)
- Tabla `evento_auditoria` + middleware; módulo `app/fhir/` (sistemas, mapeos, convertidores, CapabilityStatement, OperationOutcome); rutas `/api/fhir/*` y `/api/auditoria`; comando `exportar-fhir`.
- ✅ Todas las pruebas de 14.4 bis en verde; `make fhir-validate` ejecutado (o documentado por qué no) y resultado anotado en el README.

### Fase 6 — Frontend
- Núcleo, layout, páginas en orden: Seleccionar usuario → Agenda → Cupo → Historial → Recordatorios → Panel.
- ✅ Guion de demo 14.7 completo en `make front`; `npm run build` limpio; pruebas front en verde.

### Fase 7 — Rendimiento y endurecimiento
- `test_lista_5000.py`, revisión de N+1, `make full` funcionando.
- ✅ p95 < 150 ms y EXPLAIN con índice; demo completa en `http://localhost:8080`.

### Fase 8 — Despliegue y README
- Sección 16 y README (17).
- ✅ URL pública HTTPS funcionando con datos importados; README completo.

---

## 19. Registro de decisiones y supuestos

| # | Decisión | Justificación |
|---|---|---|
| D1 | Cadena lineal estricta; no existe `agendada → llego` | Lectura literal de R1 («cualquier otro cambio se rechaza») |
| D2 | Exactamente 60 min de anticipación libera cupo | R2 dice «60 minutos o más» |
| D3 | Desempate final de R3 por `paciente_id` ascendente | Orden determinista y reproducible; el enunciado no lo define |
| D4 | El riesgo no altera el orden de la lista de espera | R3 define el orden de forma exclusiva; el riesgo solo informa |
| D5 | Se ofrece siempre al primer elegible; la secretaria no puede saltarse a nadie | R3/R5 y trazabilidad |
| D6 | Al rechazar/no contestar se crea automáticamente la siguiente oferta | R5 «el cupo pasa a la siguiente» y CA2 |
| D7 | R4 «otra cita a esa hora» = solape de intervalos con cita en estado ocupante, en cualquier centro | Interpretación natural de la regla |
| D8 | Excluir de un cupo a quien tiene oferta pendiente en un cupo simultáneo | Evita ofrecer dos horas a la vez; no contradice ninguna regla |
| D9 | Cita recuperada nace en `confirmada` | La persona confirmó por teléfono al aceptar |
| D10 | Ventana R7 inclusiva [ref−90, ref], unión de historial y citas, sin duplicar el mismo día | R7 + evitar doble conteo |
| D11 | Fecha de referencia = fecha del reloj del sistema (inicial 16-12-2026) | LEEME + demo coherente |
| D12 | Reloj simulado editable en demo | Dataset fechado en dic-2026; permite probar R2 y R7 |
| D13 | Citas canceladas importadas no generan cupo | No se conoce el momento de cancelación |
| D14 | Filas que violan R6 en la importación se rechazan y reportan | R6 se cumple también sobre datos de origen |
| D15 | Ofertas y historial de estados inmutables a nivel de BD (triggers) | R5 «no se puede borrar» reforzado más allá de la API |
| D16 | `no_asistio` no exige que la hora haya pasado en el backend (solo ayuda visual en UI) | No es una regla explícita; evita rechazar casos válidos |
| D17 | Panel solo para jefa; operaciones solo para secretaria | Roles del enunciado |
| D18 | e2-micro Always Free + Docker Compose en lugar de Cloud Run + Cloud SQL | Requisito de «capa más económica» |
| D19 | SQLAlchemy síncrono | Simplicidad de MVP; carga baja |
| D20 | Sin pandas: `csv` de la stdlib | Volumen pequeño, imagen más liviana |
| D21 | FHIR como **fachada de solo lectura** sobre el modelo relacional, no como modelo de persistencia | Mantiene el MVP simple y las reglas R1–R7 en un solo lugar; FHIR queda como interfaz de interoperabilidad |
| D22 | Lista de espera → `ServiceRequest` (no `Appointment` con `status=waitlist`) | Una Appointment `waitlist` sin `start/end` viola la invariante de FHIR R4 que solo permite omitirlos en `proposed`/`cancelled` |
| D23 | Oferta de cupo → `Task` | Sus estados (requested/completed/rejected/failed/cancelled) representan 1:1 el ciclo de la oferta |
| D24 | `meta.profile` de CL Core solo si el validador oficial lo confirma | No declarar una conformidad que no se haya verificado |
| D25 | Auditoría registra hora real del servidor además del reloj simulado | Un registro de auditoría no puede depender de un reloj editable |

---

## 20. Respuesta preparada: lista de espera de 5.000 personas

(Incluir en el README con los números medidos.)

- La regla de orden **no se aplica en memoria**: se ejecuta en PostgreSQL con el índice parcial `idx_lista_espera_orden (especialidad_codigo, centro_id, prioridad_orden, fecha_ingreso, paciente_id) WHERE estado='activa'`, cuyo orden coincide con el `ORDER BY`. La base recorre el índice ya ordenado y se detiene al juntar `LIMIT` elegibles: costo ≈ O(log n + k), no O(n log n).
- Los filtros de R4 son `NOT EXISTS` apoyados en índices (`idx_cita_paciente_fecha`, `uq_oferta…`, `idx_oferta_paciente_pendiente`), evaluados solo para las filas recorridas.
- Se pagina (`limite=20`) y la UI solo necesita el primero para ofrecer; `total_elegibles` es un `COUNT` sobre el mismo índice.
- El riesgo se calcula en lote con una consulta, sin N+1.
- Riesgos a escala y mitigaciones: muchas personas inelegibles al tope de la lista (con cita a esa hora) obligan a recorrer más filas → aún acotado; concurrencia entre secretarias → `SELECT … FOR UPDATE` del cupo y unique parcial de oferta pendiente; crecimiento del historial de ofertas → índices por fecha y paginación; si la lista llegara a cientos de miles, particionar `lista_espera` por especialidad/centro.
- Evidencia: `make test-perf` (p95 medido y plan `EXPLAIN`).

---

## 21. Matriz de trazabilidad

| Requisito | Implementación | Prueba |
|---|---|---|
| R1 | `dominio/estados.py`, `servicios/citas.py` | `test_estados.py`, `test_api_transiciones.py`, CA4 |
| R2 | `dominio/liberacion.py`, `servicios/citas.py` | `test_liberacion.py`, `test_cancelacion_cupo.py`, CA3 |
| R3 | `dominio/lista_espera.py`, consulta en `servicios/cupos.py`, `idx_lista_espera_orden` | `test_orden_lista_espera.py`, CA1, `test_lista_5000.py` |
| R4 | consulta de candidatos (`servicios/cupos.py`) | `test_candidatos.py` |
| R5 | `servicios/ofertas.py`, triggers `oferta_inmutable` | `test_flujo_ofertas.py`, `test_inmutabilidad_ofertas.py`, CA2 |
| R6 | constraint `cita_box_sin_solape`, validación en servicios | `test_box.py` |
| R7 | `dominio/riesgo.py`, `servicios/riesgo.py` | `test_riesgo_ventana.py`, CA5 |
| HU1 | `GET /api/agenda`, página Agenda | `test_agenda.py`, demo |
| HU2 | `POST /api/citas/{id}/transiciones` | `test_api_transiciones.py` |
| HU3 | `GET /api/cupos/{id}/candidatos` (motivo) | `test_candidatos.py`, CA1 |
| HU4 | `POST /api/cupos/{id}/ofertas`, `POST /api/ofertas/{id}/respuesta` | `test_flujo_ofertas.py`, CA2 |
| HU5 | `/api/panel/*`, `/api/ofertas`, páginas Panel e Historial | `test_panel.py` |
| S1 | Panel | `test_panel.py` |
| S2 | `/api/recordatorios` | `test_recordatorios.py` |
| S3 | tabla `especialidad` con código N231 + FKs | `test_importacion_real.py` |
| S4 | Sección 16 | verificación manual de URL |
| Entregable pruebas | `tests/` | `make test` |
| Entregable README | `README.md` | revisión |
| `ejemplos_aceptacion.json` | adaptador | `test_ejemplos_json.py` |
| E1 FHIR R4 | `app/fhir/*`, `rutas_fhir.py` | `test_api_fhir.py`, `test_recursos_fhir_validos.py`, `test_fhir_coherencia.py` |
| E2 CL Core | regla 22.6 | `make fhir-validate` |
| E3 NT N°231 en FHIR | `app/fhir/sistemas.py` | `test_mapeos_fhir.py` |
| E4 Auditoría | `evento_auditoria`, `middleware_auditoria.py` | `test_auditoria.py` |
| E5 Privacidad/seguridad | sección 22.8 | `test_auditoria.py`, revisión de checklist 22.8 en README |

---

## 22. Estándares de la industria de la salud

### 22.1 Estándares y normas considerados

| Estándar / norma | Aplicación en este proyecto | Estado |
|---|---|---|
| **HL7 FHIR R4 (4.0.1)** | Fachada REST de solo lectura con los recursos de agenda (22.4–22.5) | Implementado |
| **Guía CL Core (HL7 Chile)**, perfiles nacionales sobre FHIR R4 | Identificadores, terminología y elementos de Patient/Practitioner/Organization/Location alineados en lo que los datos ficticios permiten | Alineado (sin declarar conformidad, ver 22.6) |
| **NT N°231 (MINSAL)** | Códigos de especialidad (clave del modelo), tipo de consulta, tipo de identificador, región y comuna, también dentro de cada `coding` FHIR | Implementado |
| **IHE ATNA / FHIR AuditEvent** | Registro inmutable de quién accedió o cambió qué y cuándo | Implementado (registro propio exportable como AuditEvent) |
| **Ley 20.584** (derechos y deberes de los pacientes) y **Ley 21.668** (interoperabilidad de fichas clínicas, modifica la 20.584) | Confidencialidad de la información de pacientes; FHIR como lenguaje de interoperabilidad. La app **no** es una ficha clínica | Considerado en diseño |
| **Ley 19.628** (vigente) y **Ley 21.719** (nueva ley de datos personales) | Datos de salud = datos sensibles: minimización, control de acceso, trazabilidad, seguridad | Considerado en diseño (22.8) |
| **Decreto 41/2012** (reglamento de fichas clínicas) | No aplica: no se registra información clínica | Fuera de alcance |
| **HL7 v2 (mensajes SIU de agenda)** | No se implementa; FHIR cubre la necesidad de interoperabilidad | Fuera de alcance |

Notas para el README:

- La Ley 21.668 se publicó en el Diario Oficial el 28-05-2024 y modificó la Ley 20.584 para establecer la interoperabilidad de las fichas clínicas.
- La Ley 21.855, publicada el 23-11-2026, posterga al **15-10-2027** la entrada en vigencia de la Ley 21.719 (antes prevista para el 01-12-2026), sin cambiar sus principios ni obligaciones. Por eso el diseño sigue sus principios desde ya.
- La guía CL Core de HL7 Chile es una guía de implementación sobre FHIR R4 (con paquete también para R4B); su versión 2.0.0 está en etapa de ballot. Antes de implementar, revisar la versión publicada vigente y anotarla en el README.

### 22.2 Principios de diseño

1. El modelo interno (sección 7) sigue siendo la fuente de verdad; **todas** las reglas R1–R7 viven allí. FHIR es una vista.
2. Cada concepto interno tiene **un** mapeo FHIR definido en `app/fhir/mapeos.py` (tablas, no `if` dispersos).
3. Todo `CodeableConcept` incluye `coding` con `system`, `code` y `display`, y `text` en español.
4. Todo recurso lleva `identifier` con el ID de negocio (sistemas de 22.4.1) además del `id` lógico.
5. Fechas FHIR en ISO 8601 con offset; duraciones en minutos (`minutesDuration`).
6. Nada de inventar datos: si un elemento no tiene origen en los datos, se omite (no se rellena con valores ficticios nuevos).

### 22.3 Alcance de la fachada FHIR

- Base URL: `/api/fhir` (mismo origen; no requiere cambios en Caddy ni en el proxy).
- Interacciones: `read`, `search-type` y `capabilities`. **No** hay `create`, `update`, `patch`, `delete`, `history` ni `transaction`.
- Formato: solo JSON. Responde `Content-Type: application/fhir+json; charset=utf-8`. Acepta `Accept: application/json` o `application/fhir+json`; `_format=xml` → 406 con `OperationOutcome`.
- Exige la misma cabecera `X-Usuario-Id` que el resto de la API.

### 22.4 Mapeo del modelo interno a FHIR R4

#### 22.4.1 Sistemas (URIs) — `app/fhir/sistemas.py`

| Constante | URI | Uso |
|---|---|---|
| `SID_CITA` | `https://noshow.example.cl/fhir/sid/cita` | `Appointment.identifier` |
| `SID_PACIENTE` | `https://noshow.example.cl/fhir/sid/paciente` | `Patient.identifier` |
| `SID_PROFESIONAL` | `https://noshow.example.cl/fhir/sid/profesional` | `Practitioner.identifier` |
| `SID_BOX` | `https://noshow.example.cl/fhir/sid/box` | `Location.identifier` (valor `{centro_id}/{box}`) |
| `SID_CENTRO` | `https://noshow.example.cl/fhir/sid/centro` | `Organization.identifier` |
| `SID_DEIS` | `https://noshow.example.cl/fhir/sid/deis` | `Organization.identifier` (código DEIS inventado) |
| `SID_LISTA_ESPERA` | `https://noshow.example.cl/fhir/sid/lista-espera` | `ServiceRequest.identifier` |
| `CS_NT231_ESPECIALIDAD` | `https://noshow.example.cl/fhir/CodeSystem/nt231-especialidad` | especialidad |
| `CS_NT231_TIPO_CONSULTA` | `https://noshow.example.cl/fhir/CodeSystem/nt231-tipo-consulta` | tipo de consulta |
| `CS_NT231_TIPO_IDENTIFICADOR` | `https://noshow.example.cl/fhir/CodeSystem/nt231-tipo-identificador` | tipo de identificador |
| `CS_NT231_REGION` / `CS_NT231_COMUNA` | `https://noshow.example.cl/fhir/CodeSystem/nt231-region` / `-comuna` | dirección |
| `CS_ESTADO_CITA` | `https://noshow.example.cl/fhir/CodeSystem/estado-cita` | estado interno exacto (extensión) |
| `CS_ESTADO_OFERTA` | `https://noshow.example.cl/fhir/CodeSystem/estado-oferta` | `Task.businessStatus` |
| `CS_MOTIVO_CANCELACION` | `https://noshow.example.cl/fhir/CodeSystem/motivo-cancelacion` | `Appointment.cancelationReason` |
| `EXT_PRIORIDAD_CLINICA` | `https://noshow.example.cl/fhir/StructureDefinition/prioridad-clinica-lista-espera` | extensión en `ServiceRequest` |
| `EXT_ESTADO_CITA` | `https://noshow.example.cl/fhir/StructureDefinition/estado-cita-interno` | extensión en `Appointment` |
| `EXT_RIESGO` | `https://noshow.example.cl/fhir/StructureDefinition/riesgo-inasistencia` | extensión en `Appointment` (valueBoolean + conteo) |

Regla de sustitución: si la guía CL Core vigente o MINSAL publican un `system` canónico para un mismo catálogo (por ejemplo, especialidades o tipos de identificador) **y** sus códigos coinciden con los de `CODIGOS_N231.md`, usar ese URI en lugar del local y documentarlo. Si los códigos no coinciden, mantener el URI local. El dominio `noshow.example.cl` es deliberadamente ficticio.

#### 22.4.2 Recursos

| Concepto interno | Recurso FHIR | Mapeo obligatorio |
|---|---|---|
| `centro` | `Organization` (+ `Location` del centro) | `identifier` [SID_CENTRO, SID_DEIS]; `name`; `type` = prov (`http://terminology.hl7.org/CodeSystem/organization-type`); `address.state`/`district` con códigos NT N°231 en extensión `coding` o `text`; Location del centro con `managingOrganization` |
| box | `Location` | `id` = `{centro_id}-{box}`; `identifier` SID_BOX; `physicalType` = `ro` (room, `http://terminology.hl7.org/CodeSystem/location-physical-type`); `partOf` → Location del centro; `managingOrganization` → Organization |
| `profesional` | `Practitioner` + `PractitionerRole` | Practitioner: `identifier` SID_PROFESIONAL, sin nombre (no existe en los datos). PractitionerRole: `practitioner`, `organization`, `specialty` (NT N°231) |
| agenda de un profesional en un centro | `Schedule` | `id` = `{centro_id}-{profesional_id}`; `actor` [Practitioner, Location del centro]; `specialty`; `active=true` |
| `paciente` | `Patient` | `identifier`: `system` SID_PACIENTE, `value` = `paciente_id`, `type.coding` con el tipo de identificador NT N°231 (si existe). Sin nombre, RUN, sexo ni fecha de nacimiento (no existen en los datos ficticios) |
| `cita` | `Appointment` | ver tabla de estados abajo; `identifier` SID_CITA; `start`/`end`/`minutesDuration`; `specialty` (NT N°231); `appointmentType`.`text` + `serviceType` con tipo de consulta NT N°231; `participant`: Patient, Practitioner, Location (box), cada uno con `required=required` y su `status`; `cancelationReason` (solo `cancelled`); `created` (si se conoce); `slot` y `basedOn` (solo citas recuperadas); extensiones EXT_ESTADO_CITA y EXT_RIESGO |
| `cupo` | `Slot` | `schedule` → Schedule; `start`/`end`; `specialty`; `status` según tabla; `comment` = «Liberado por cancelación de {cita_origen_id}» |
| `lista_espera` | `ServiceRequest` | `identifier` SID_LISTA_ESPERA; `status` = `active` (activa) / `completed` (asignada); `intent=order`; `subject` → Patient; `authoredOn` = `fecha_ingreso`; `performerType` = especialidad NT N°231; `locationReference` → Location del centro; `priority` según tabla; extensión EXT_PRIORIDAD_CLINICA con el valor exacto |
| `oferta` | `Task` | `identifier` = `oferta_id`; `status` + `businessStatus` según tabla; `intent=proposal`; `code.text` = «Oferta de cupo liberado»; `focus` → Slot; `for` → Patient; `basedOn` → ServiceRequest; `authoredOn` = `ofrecida_en`; `lastModified` = `respondida_en`; `description` = `motivo`; `note` = observación; `requester.display` = nombre del usuario |
| `historial_estado_cita` | `Provenance` | Opcional: no se expone en la fachada (se consulta por la API propia) |
| `evento_auditoria` | `AuditEvent` | ver 22.7 |

Tabla de estados de cita (`app/fhir/mapeos.py`):

| Estado interno | `Appointment.status` | `participant[Patient].status` |
|---|---|---|
| `agendada` | `pending` | `needs-action` |
| `confirmada` | `booked` | `accepted` |
| `llego` | `arrived` | `accepted` |
| `atendida` | `fulfilled` | `accepted` |
| `cancelada` | `cancelled` | `declined` |
| `no_asistio` | `noshow` | `accepted` |

La cadena R1 (`agendada → confirmada → llego → atendida`) corresponde exactamente al ciclo FHIR `pending → booked → arrived → fulfilled`. Este paralelismo se explica en el README.

Tabla de estados de cupo → `Slot.status`:

| Cupo | Slot |
|---|---|
| `disponible` | `free` |
| `ofreciendo` | `busy-tentative` |
| `sin_candidatos` | `free` |
| `recuperado` | `busy` |
| `expirado` | `busy-unavailable` |

Tabla de respuestas de oferta → `Task`:

| Oferta | `Task.status` | `businessStatus.coding.code` |
|---|---|---|
| `pendiente` | `requested` | `pendiente` |
| `acepta` | `completed` | `acepta` |
| `rechaza` | `rejected` | `rechaza` |
| `no_contesta` | `failed` | `no_contesta` |
| `expirada` | `cancelled` | `expirada` |

Prioridad de lista de espera → `ServiceRequest.priority`: `Alta → urgent`, `Media → routine`, `Baja → routine`. Como FHIR no distingue Media de Baja, el valor exacto va siempre en EXT_PRIORIDAD_CLINICA (`valueCoding` con `Alta|Media|Baja`). El orden R3 **no** se calcula desde `priority` FHIR.

### 22.5 Endpoints FHIR

| Método y ruta | Parámetros de búsqueda soportados | Respuesta |
|---|---|---|
| `GET /api/fhir/metadata` | — | `CapabilityStatement` (`fhirVersion` `4.0.1`, `format` `json`, `kind` `instance`, recursos e interacciones de esta tabla, `software.name` `noshow`) |
| `GET /api/fhir/Appointment` | `date` (`eq`, `ge`, `le` sobre `start`, admite `YYYY-MM-DD`), `status`, `patient`, `practitioner`, `location`, `specialty`, `_count`, `_offset` | `Bundle` searchset |
| `GET /api/fhir/Appointment/{id}` | — | `Appointment` |
| `GET /api/fhir/Slot` | `schedule`, `status`, `start` (`ge`/`le`), `specialty` | `Bundle` |
| `GET /api/fhir/Slot/{id}` | — | `Slot` |
| `GET /api/fhir/Schedule`, `/{id}` | `actor`, `specialty` | `Bundle` / `Schedule` |
| `GET /api/fhir/Patient/{id}` y `Patient?identifier=` | `identifier` (`system|value`) | `Patient` / `Bundle` |
| `GET /api/fhir/Practitioner/{id}`, `PractitionerRole?practitioner=&specialty=` | — | recurso / `Bundle` |
| `GET /api/fhir/Organization`, `/{id}` | — | `Bundle` / `Organization` |
| `GET /api/fhir/Location`, `/{id}` | `organization`, `partof` | `Bundle` / `Location` |
| `GET /api/fhir/ServiceRequest` | `patient`, `status`, `performer-type`, `_sort` (solo `authored`) | `Bundle` |
| `GET /api/fhir/Task` | `focus`, `patient`, `status`, `authored-on` | `Bundle` |
| `GET /api/fhir/AuditEvent` (solo jefa) | `date`, `agent`, `entity`, `action` | `Bundle` |

Reglas comunes:

- `Bundle.type = searchset`, `total` exacto, `link` `self` y `next` (paginación por `_count` default 50, máximo 200, y `_offset`), `entry.fullUrl` absoluto, `entry.search.mode = match`.
- Las referencias usan la forma relativa `Tipo/id`.
- Errores: `OperationOutcome` con `issue.severity`, `issue.code` (`not-found`, `not-supported`, `invalid`, `forbidden`, `security`) y `diagnostics` en español. Códigos HTTP: 400, 401, 403, 404, 405, 406.
- Parámetro desconocido → 400 `not-supported` (comportamiento estricto, sin ignorar en silencio).
- `GET /api/fhir/Appointment` llama antes a `expirar_vencidos()` (igual que la agenda).

### 22.6 CL Core: regla de alineamiento y declaración

- Implementar los elementos de CL Core que existen en los datos: identificadores de paciente con tipo de documento, especialidades del prestador, organización con identificador de establecimiento, ubicación con `partOf`.
- Los datos ficticios no traen nombre, RUN, sexo, fecha de nacimiento ni dirección de pacientes, que CL Core suele requerir o marcar como *Must Support*. Por eso **no** se agrega `meta.profile` de CL Core por defecto.
- Si `make fhir-validate` se configura con el paquete de CL Core y un tipo de recurso pasa la validación sin errores, solo entonces se agrega el `meta.profile` de ese tipo. Documentar el resultado en el README como «Brechas frente a CL Core».

### 22.7 Auditoría (enfoque IHE ATNA / FHIR AuditEvent)

- `middleware_auditoria.py` registra **un** evento por cada request a `/api/*`, incluidas las respuestas de error. Exclusiones: `GET /api/salud`, `GET /api/sistema/reloj`, `GET /api/usuarios`, `GET /api/catalogos`.
- El evento se escribe en una **transacción separada** de la del caso de uso, para que también quede registrado cuando el caso de uso falla y hace rollback.
- Mapeo de acción: `GET` → `R` (`read` si la ruta tiene id, si no `search-type`); `POST` que crea → `C` (`create`); `POST` de transición o respuesta → `U` (`update`); `PUT` → `U`; otras → `E` (`operation`).
- `resultado`: 2xx → 0 (éxito); 4xx → 4 (fallo menor); 5xx → 8 (fallo grave).
- `entidades`: los servicios agregan en `request.state.entidades_auditoria` los recursos tocados o expuestos (al menos cada `Patient` cuyos datos aparecen en la respuesta, y la `Appointment`/`Slot`/`Task` modificada). Máximo 500; si hay más, `entidades_truncadas=true`.
- `ruta` = plantilla de ruta (`/api/citas/{cita_id}/transiciones`), **nunca** la query string ni el cuerpo.
- Conversión a FHIR `AuditEvent`: `type` = `rest` (`http://terminology.hl7.org/CodeSystem/audit-event-type`); `subtype` = interacción (`http://hl7.org/fhir/restful-interaction`); `action`; `recorded` = `registrado_en`; `outcome` = `resultado`; `agent[0]` con `who.identifier` = `usuario_id`, `who.display` = nombre, `requestor=true`, `network.address` = IP; `source.observer.display` = `noshow-api`; `entity[].what` = referencias de `entidades`.
- La tabla es append-only (trigger). No existe endpoint para borrar ni editar eventos.

### 22.8 Privacidad y seguridad (checklist obligatorio en el README)

| # | Control | Implementación |
|---|---|---|
| P1 | Minimización | Solo los datos del enunciado; sin nombres, RUN, teléfonos ni información clínica. Ningún campo de texto libre pide datos clínicos (la observación muestra la ayuda «No registrar información clínica»). |
| P2 | Control de acceso por rol | Matriz de 10.2 y 10.12, aplicada en el backend (no solo ocultando botones). |
| P3 | Trazabilidad | `evento_auditoria`, `historial_estado_cita` y `oferta`, todas append-only a nivel de BD. |
| P4 | Cifrado en tránsito | HTTPS obligatorio en producción (Caddy con redirección 80→443 y cabecera HSTS). |
| P5 | Cifrado en reposo | Disco persistente de GCP (cifrado por defecto); respaldos `pg_dump` con permisos `600`. |
| P6 | Sin datos personales en URLs ni logs | Logs de aplicación sin cuerpos de request/response; la auditoría guarda la ruta sin query string. Los `paciente_id` son seudónimos ficticios. |
| P7 | Secretos | Contraseñas solo en `.env.prod` (fuera de git, permisos `600`); `.env.example` sin secretos reales. |
| P8 | Cabeceras de seguridad | En Caddy: `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Content-Security-Policy` restrictiva para la SPA. |
| P9 | Base de datos no expuesta | PostgreSQL sin puerto publicado en producción; usuario de aplicación sin privilegios de superusuario. |
| P10 | Limitación declarada | Sin autenticación real (fuera de alcance según el enunciado). El README debe decir explícitamente que un uso con datos reales exigiría autenticación fuerte (p. ej., OAuth2/OIDC o SMART on FHIR), gestión de consentimiento y evaluación de impacto. |
