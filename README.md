# noshow — Cupos que no se pierden

## 1. Qué es

Herramienta web para la agenda ambulatoria: registra los estados de las citas, recupera los cupos liberados ofreciéndolos en orden a la lista de espera y entrega un panel a la jefa del centro. Incluye una fachada FHIR R4 de solo lectura y auditoría de accesos.

**URL desplegada:** https://34-122-210-49.sslip.io (GCP, e2-micro, Docker Compose + Caddy con HTTPS; ver `deploy/DESPLIEGUE.md`). El sitio no tiene protección delante: cualquiera puede cambiar el reloj o los datos de la demo (D108); reinicio en `deploy/DESPLIEGUE.md`.

> **Datos 100 % ficticios.** Fecha de referencia: 16-12-2026 (reloj simulado, zona America/Santiago). Ver la sección 10.

Para trabajar en el proyecto con Claude Code, ver [`README-KIT.md`](README-KIT.md). Estado del trabajo: `docs/sprints/ESTADO.md` (Sprint 3 fusionado en `main` por el PR #60).

## 2. Cómo ejecutar

Requisitos: Windows 10 con Git Bash, sin Docker local, PostgreSQL 15+ local, Node.js y npm, y Python 3.11. Las pruebas del frontend usan Vitest (D35), sin Chrome.

Todos los comandos se ejecutan desde la raíz del repositorio en Git Bash:

| Comando | Qué hace |
|---|---|
| `python scripts/tareas.py ayuda` | Lista los objetivos disponibles |
| `python scripts/tareas.py backend-install` | Crea `backend/.venv` e instala el backend con extras dev |
| `python scripts/tareas.py db-crear` | Crea el rol y las BD `noshow`, `noshow_test` y `noshow_test_importacion` con `btree_gist`. Es idempotente y no imprime contraseñas (D59, D66) |
| `python scripts/tareas.py migrate` | Aplica la migración 0001 (`alembic upgrade head`) |
| `python scripts/tareas.py import` | Importa `data/` en `noshow`. **Hace `--reset`:** baja y vuelve a subir el esquema, así que borra los datos existentes |
| `python scripts/tareas.py api` | Levanta la API en http://localhost:8000 (uvicorn con `--reload`; otro puerto con `NOSHOW_API_PORT`, p. ej. `export NOSHOW_API_PORT=8001`, D94) |
| `python scripts/tareas.py test` | Pruebas del backend sin rendimiento, con cobertura y umbral de 85 % en `app/dominio` y `app/servicios` |
| `python scripts/tareas.py test-perf` | Pruebas de rendimiento (lista de espera de 5.000 personas) |
| `python scripts/tareas.py lint` | `ruff check` y `ruff format --check` del backend, y lint del frontend |
| `python scripts/tareas.py front-install` | Instala dependencias del frontend (`npm ci`) |
| `python scripts/tareas.py front` | Levanta el frontend en http://localhost:8100 (proxy de `/api` a la API en http://localhost:$NOSHOW_API_PORT (8000 por defecto); requiere `python scripts/tareas.py api`) |
| `python scripts/tareas.py demo` | Recorre el guion D27 contra la API real (`api` levantada e `import` hecho) |
| `python scripts/tareas.py fhir-validate` | Valida un recurso de cada tipo contra FHIR 4.0.1 con el validador oficial de HL7; requiere Java 17 y la API levantada. Resultado en `build/fhir/resultado.md` (D117) |
| `python scripts/tareas.py test-front` | Corre las pruebas unitarias (Vitest, `ng test --no-watch`) |
| `python scripts/tareas.py build-front` | Compila el frontend para producción |
| `npm --prefix frontend run test:e2e` | Pruebas E2E con Playwright en 390, 820 y 1440 px, con la API mockeada (no necesita backend ni BD). Primera vez: `cd frontend && npx playwright install chromium` (`docs/sprints/mejora-ui/evidencias/issue-45.md`) |

Orden de la primera ejecución: `backend-install` → `db-crear` → `migrate` → `import` → `api`. `db-crear` necesita PostgreSQL local y `POSTGRES_PASSWORD` en el `.env` de la raíz, que no se versiona (D66).

La CLI `sembrar-rendimiento --n 5000` de `app/cli.py` no tiene objetivo en `tareas.py`; su comando está en la subsección Rendimiento. Si otro servicio ocupa el puerto 8000, uvicorn falla con WinError 10013: define `NOSHOW_API_PORT` (ocurrió en el equipo de desarrollo, `docs/sprints/sprint-2/evidencias/issue-20.md`).

El puerto de la API se configura con `NOSHOW_API_PORT` (D94); si otro servicio ocupa el 8000, uvicorn falla con WinError 10013. El proxy de `npm start` lee la misma variable. El simulador del Sprint 1 fue retirado (D61): el frontend siempre usa la API real.

### Rendimiento

`python scripts/tareas.py test-perf` corre `pytest -m rendimiento` (siembra 5.000 personas en lista de espera; resultados medidos en la sección 8). `python -m app.cli sembrar-rendimiento --n 5000` (desde `backend/`, con el venv activo) siembra esos datos en la BD configurada para la demo de §20.

### Prod-like y CI (D112)

No hay Docker local, así que el «prod-like» se valida en CI (`.github/workflows/ci.yml`): jobs `backend` (ruff y pytest sin rendimiento, cobertura mínima 85 %), `frontend` (lint, pruebas y build), `humo-compose` (levanta `docker-compose.prod.yml` y prueba `/api/salud`) y `fhir-validate` (Java 17). El despliegue a producción es por SSH al fusionar en `main` (`.github/workflows/deploy.yml`, D109 y D116). El `Makefile` es delgado y delega en `scripts/tareas.py` (`make test`, `make lint`, etc.). En Git Bash conviene usar `python scripts/tareas.py <objetivo>`; que `make` esté instalado en el equipo de desarrollo es pendiente de verificar.

Versiones usadas al escribir esto: Python 3.11.0, Node.js v24.14.1.

## 3. Guion de demo (§14.7, corregido por D26 y D27)

El reloj parte en 16-12-2026 12:00 (-03:00) en lugar de las 08:00 de §9 (D26): a las 08:00 las citas de la mañana estarían «atendidas» en el futuro. Los casos de la spec (CIT-0017/0018) ya están `atendida` en los datos (H4), así que el guion usa otras citas (D27). `python scripts/tareas.py demo` recorre estos pasos contra la API real (14/14 pasos en la verificación del Sprint 2).

1. Elegir «Carolina Muñoz» (secretaria) en la pantalla de ingreso.
2. Agenda del 16-12; el reloj marca 12:00.
3. Cambiar al 17-12 y cancelar **CIT-0068** (Cardiología, 10:00) con más de 60 minutos de anticipación: se libera el cupo.
4. Abrir el cupo: aparecen los candidatos con el motivo del orden (R3).
5. Ofrecer a PAC-022 → «Rechazó» → pasa automáticamente a PAC-014 → «Aceptó»: se crea la cita REC y queda visible en la agenda.
6. Poner el reloj en 17-12 09:31 y cancelar **CIT-0069** (10:00): no libera cupo (R2, menos de 60 min).
7. Intentar marcar una cita atendida como no asistió: el botón no aparece y por API responde 409 (R1).
8. Ver **PAC-052** en **CIT-0049** con la marca de riesgo (R7).
9. Abrir los recordatorios del 17-12.
10. Cambiar a «Patricia Rojas» (jefa) → Panel (también Historial y Auditoría).

Además la aplicación trae un tour guiado (Driver.js) que recorre estas pantallas.

## 4. Cómo se cumplen las reglas

Las reglas R1–R7 viven solo en `backend/app/dominio/` y `backend/app/servicios/`; las restricciones críticas están además en la BD (`backend/alembic/versions/0001_esquema_inicial.py`). Matriz completa con enlaces en `docs/TRAZABILIDAD.md` (spec: `docs/spec/21-matriz-de-trazabilidad.md`).

| Regla | Dónde se implementa | Pruebas |
|---|---|---|
| R1 — cadena lineal de estados | `app/dominio/estados.py` (`validar_transicion`, `acciones_permitidas`); `app/servicios/citas.py` (`transicionar`) | `tests/unitarias/test_estados.py`, `tests/integracion/test_api_transiciones.py`, CA4 |
| R2 — liberar cupo con ≥ 60 min de anticipación | `app/dominio/liberacion.py` (`libera_cupo`); `app/servicios/citas.py` | `tests/unitarias/test_liberacion.py`, `tests/integracion/test_cancelacion_cupo.py`, CA3 |
| R3 — orden de la lista de espera | `app/dominio/lista_espera.py` (`clave_orden`); consulta en `app/servicios/cupos.py` (`candidatos`); índice `idx_lista_espera_orden` | `tests/unitarias/test_orden_lista_espera.py`, `tests/integracion/test_candidatos.py`, `tests/rendimiento/test_lista_5000.py`, CA1 |
| R4 — elegibilidad de candidatos | `app/servicios/cupos.py` (`candidatos`, filtros `NOT EXISTS`) | `tests/integracion/test_candidatos.py` |
| R5 — ofertas inmutables y sucesivas | `app/servicios/ofertas.py` (`ofrecer`, `responder`); trigger `oferta_inmutable` | `tests/integracion/test_flujo_ofertas.py`, `tests/integracion/test_inmutabilidad_ofertas.py`, CA2 |
| R6 — un box no se solapa | restricción `cita_box_sin_solape` (EXCLUDE gist, `btree_gist`); validación en servicios y en el importador | `tests/integracion/test_box.py` |
| R7 — riesgo de inasistencia (ventana de 90 días) | `app/dominio/riesgo.py` (`riesgo_por_paciente`); `app/servicios/riesgo.py` (`riesgo_en_lote`) | `tests/unitarias/test_riesgo_ventana.py`, CA5 |

Comando: `python scripts/tareas.py test` (cobertura mínima de 85 % en dominio y servicios; 97 % medido en la verificación del Sprint 2).

## 5. Criterios de aceptación

Los cinco criterios están en `backend/tests/aceptacion/test_criterios_aceptacion.py`, con los datos de `ejemplos_aceptacion.json` verificados en `backend/tests/aceptacion/test_ejemplos_json.py`.

| Criterio | Qué comprueba | Prueba |
|---|---|---|
| CA1 | Orden de candidatos PAC-022, PAC-014, PAC-031 con su motivo | `test_ca1` |
| CA2 | Rechazo de PAC-022 → oferta automática a PAC-014; ambas quedan registradas | `test_ca2` |
| CA3 | Cancelación con 30 min de anticipación: no libera cupo | `test_ca3` |
| CA4 | Marcar como no asistió una cita atendida: 409 | `test_ca4` |
| CA5 | Riesgo de inasistencia según la ventana de 90 días | `test_ca5` |

## 6. Decisiones

Registro completo en `docs/DECISIONES.md`: K1–K5 (proceso del kit), D26–D50 (Sprint 1), D51–D93 (Sprint 2) y D95–D104 (Mejora UI). Las principales del frontend:

- **D26:** reloj simulado en 16-12-2026 12:00 (-03:00). El LEEME prevalece sobre las 08:00 de §9.
- **D27:** guion de demo §14.7 corregido (CIT-0068, CIT-0069 y PAC-052).
- **D28 y D37:** la API simulada replica el flujo de demo en memoria. No es la implementación oficial de las reglas R1–R7 y se retiró en S2 (D61).
- **D29:** versiones fijadas sin `^` (Ionic 8.8, Angular 21, ng2-charts 10).
- **D35:** pruebas con Vitest, sin ChromeHeadless.
- **D43 y D47:** apartan de §11.4 y §12 (`ion-select` y dos alertas; enlace a `/historial`). Pendientes de aprobación en el PR.

Sprint 2 (D51–D93):

- **D51–D55:** respuestas del usuario a la verificación §6.2 de los datos: todas las citas son de CEN-01, `asistio` solo existe en el historial, se usa la glosa oficial N231 con advertencia, el historial no se deduplica y las cancelaciones sin `cancelada_en` van aparte de las tardías.
- **D59:** PostgreSQL 15.1 local. Las pruebas corren en `noshow_test` con rollback por prueba; la importación real usa su propia BD.
- **D60:** la auditoría se escribe en una transacción separada (§22.7).
- **D63:** el CSV de ofertas neutraliza los valores que empiezan con `=`, `+`, `-` o `@`.
- **D64:** reloj inicial 16-12-2026 12:00 (-03:00). El reporte de importación se escribe en `data/`, lo que contradice la regla de no modificar `data/`; la revisión lo dejó como hallazgo diferido.
- **D92 y D93:** al aceptar una oferta se revalida que la persona siga en lista activa (corrección de la revisión). La identidad por cabecera `X-Usuario-Id` es un riesgo aceptado solo para datos ficticios de la demo.

Mejora UI (D95–D104, `docs/sprints/mejora-ui/INFORME.md`):

- **D95:** fuentes locales con `@fontsource` (Montserrat e Inter), sin modo oscuro y foco visible.
- **D96 y D97:** Agenda y Cupo sin `ion-list`; `barra-filtros` proyecta el mismo contenido en fila o en modal móvil.
- **D98:** «Confirmó» como única acción primaria en Recordatorios; «Exportar CSV» junto al total en Historial.
- **D99:** el menú se guarda en `noshow.menu` y parte colapsado entre 768 y 991 px.
- **D101 y D102:** §11.3 soporta desde 360 px; §11.4 muestra conteos en los chips y 3 indicadores.
- **D103 y D104:** E2E con API mockeada en 390, 820 y 1440 px; retiro de `src/app/mock/*` y `useMock` tras la revisión.

Las decisiones D1–D25 están en `docs/spec/19-registro-de-decisiones-y-supuestos.md`.

Sprint 3 (D108–D125, despliegue y documentación):

- **D108:** el sitio público no tiene protección delante (cierra D93 como riesgo aceptado, solo datos ficticios).
- **D109, D110, D116:** CD por SSH con llave dedicada; la imagen del backend se construye en la VM y el frontend en Actions, nunca en la e2-micro.
- **D111:** endurecimiento antes de exponer: tope de 366 días en `/api/panel/*` y `max_length=500` en `observacion`.
- **D112:** sin Docker local; el «prod-like» se valida en CI y el `Makefile` es delgado sobre `tareas.py`.
- **D113 y D115:** rol de aplicación sin superusuario creado en `deploy/initdb/`; `setup-vm.sh` y respaldo con cron.
- **D114 y D117:** CI en un solo workflow; `fhir-validate` con el validador oficial de HL7 (Java 17 solo en CI y opcional en local).
- **D118:** despliegue real en `noshow-ucchristus` con presupuesto en CLP.
- **D119:** README reordenado según §17, con números medidos el 22-12-2026.
- **D120:** demo verificada 14/14 pasos en la URL pública. El script muta la BD de producción; el reinicio es reimportar con `--reset`.
- **D121 a D125 (revisión del Sprint 3):** límite de tasa por IP (600 por minuto) y tope de 1 MB en Caddy; humo del CD con `--resolve` hacia la IP; `ip_origen` con `--proxy-headers`; tope de rango sobre el rango efectivo; URL de BD armada por partes; llave del CD con `restrict`. Detalle en `docs/DECISIONES.md`.

Las 25 decisiones de la spec (D1–D25, §19) están en `docs/spec/19-registro-de-decisiones-y-supuestos.md`; las principales: D1 cadena lineal estricta (sin `agendada → llego`), D2 exactamente 60 min libera, D3 desempate por `paciente_id`, D4 el riesgo no altera el orden, D5 se ofrece siempre al primero, D9 la cita recuperada nace `confirmada`, D15 ofertas e historial inmutables en BD, D18 e2-micro con Docker Compose en lugar de Cloud Run, D21 FHIR como fachada de solo lectura, D22 lista de espera como `ServiceRequest`, D23 oferta como `Task`, D25 auditoría con hora real. Las respuestas a la verificación de datos §6.2 son D51–D55 (arriba).

## 7. Qué dejé fuera

Según la spec §2.4 (fuera de alcance):

- Login real: el usuario elige su nombre de una lista, sin contraseñas ni JWT.
- Envío real de llamadas, SMS, WhatsApp o correos. Las llamadas y recordatorios solo se registran.
- Integración con ficha clínica.
- Alta o edición de pacientes, profesionales, boxes o lista de espera desde la UI.
- Agendamiento de citas nuevas desde la UI, salvo la cita que se crea al aceptar una oferta (§8.5).
- Escritura FHIR, `$book` y `$find`, SMART on FHIR, HL7 v2 y conexión con servidores FHIR externos.
- Certificación formal de conformidad con CL Core.

Recortes del Sprint 2 (`docs/sprints/sprint-2/INFORME.md`):

- Despliegue, CI/CD, README final, `fhir-validate` y perfil CL Core: Sprint 3.
- Recorrido en navegador con la API real (tour D49, 768 px): no se hizo. La demo D27 se verificó por HTTP (14/14 pasos).
- Mensajes específicos para `OFERTA_PENDIENTE_EXISTENTE` y `CUPO_NO_DISPONIBLE` (D90, opcionales).
- Hallazgos medios y bajos de la revisión sin decisión del usuario (`docs/sprints/sprint-2/REVISION.md`), entre ellos el reloj editable por ambos roles y el reloj en memoria con un solo worker.
- Riesgo aceptado: identidad solo por cabecera `X-Usuario-Id` (D93).
- Sin autenticación real en producción (D108): `/api/usuarios`, `PUT /api/sistema/reloj` y `/api/fhir/*` son públicos. Mitigación mínima: límite de tasa por IP en la aplicación (600 solicitudes por minuto, D121) y tope de 1 MB al cuerpo en Caddy; no hay límite a nivel de red ni WAF.

Recortes de Mejora UI (`docs/sprints/mejora-ui/INFORME.md`):

- Recorrido en navegador real a 390, 820 y 1440 px: pendiente.
- Sin prueba E2E de persistencia del menú tras recargar ni de navegación por teclado; sin prueba de ≥ 4 citas visibles en 1366×768 (exigidas por el PLAN §UI-8).
- Criterios visuales de Agenda, Cupo, Historial y Panel: no verificados automáticamente.
- Backend y contrato `modelos.ts`↔OpenAPI: no ejecutados en la verificación del sprint.
- Hallazgos de revisión B3 (`aria-describedby` del tooltip) y B5 (íconos sin uso) diferidos.

Recortes del Sprint 1 (heredados):

- Backend, base de datos y FHIR se resolvieron en el Sprint 2; el simulador fue retirado (D61).
- Pruebas Playwright (`e2e/app.spec.ts`) no ejecutadas, y recorrido en navegador pendiente (ver `docs/sprints/sprint-1/INFORME.md`).
- Hallazgos de revisión R4–R7 diferidos.

Recortes del Sprint 3 (`docs/sprints/sprint-3/`):

- Sin protección delante del sitio público (D108) y sin autenticación real: un uso con datos reales exigiría OAuth2/OIDC o SMART on FHIR.
- Sin Docker local ni `make full` (D112); el «prod-like» solo se valida en CI.
- Sin conformidad con CL Core declarada: `meta.profile` solo con el validador oficial en cero errores (D24, D117).
- Medios y bajos de la revisión S2 no incluidos en D111 (por ejemplo, el reloj editable por ambos roles y el reloj en memoria con un solo worker) siguen diferidos; B3 y B5 de Mejora UI también.
- Bajos de la revisión S3 diferidos (`docs/sprints/sprint-3/REVISION.md`): `/api/docs` y `/api/openapi.json` públicos, y Swagger bloqueado por la CSP; respaldos sin copia externa; `rsync` y huella de la llave GPG sin verificar en `setup-vm.sh`; `validator_cli.jar` sin checksum; Actions e imágenes sin fijar por SHA o versión; sin `HEALTHCHECK` en el backend; CD sin `environment` protegido ni espera al CI.
- `fhir-validate` con el IG de CL Core (`FHIR_IG`) no se ejecutó en esta entrega.
- El PR #60 se fusionó en `main` el 22-12-2026 y los issues están cerrados. Acciones manuales pendientes (verificado con `gh` el 22-12-2026): `main` sigue sin protección de rama (checks `backend`, `frontend` y `humo-compose`), la VM debe pasar a `main` (`git checkout main`) y faltan capturas de la SPA y de la demo.

## 7 bis. Estándares de salud

### Tabla 22.1: estado de cada estándar

| Estándar / norma | Aplicación en este proyecto | Estado |
|---|---|---|
| HL7 FHIR R4 (4.0.1) | Fachada REST de solo lectura en `/api/fhir/*` | Implementado |
| Guía CL Core (HL7 Chile) | Identificadores, terminología y elementos alineados en lo que permiten los datos ficticios | Alineado (sin declarar conformidad, §22.6) |
| NT N°231 (MINSAL) | Códigos de especialidad, tipo de consulta, tipo de identificador, región y comuna, también dentro de cada `coding` FHIR | Implementado |
| IHE ATNA / FHIR AuditEvent | Registro inmutable `evento_auditoria`, exportable como `AuditEvent` | Implementado |
| Ley 20.584 y Ley 21.668 | Confidencialidad; FHIR como lenguaje de interoperabilidad. La app no es una ficha clínica | Considerado en diseño |
| Ley 19.628 y Ley 21.719 | Datos de salud como datos sensibles: minimización, control de acceso, trazabilidad, seguridad | Considerado en diseño |
| Decreto 41/2012 | No se registra información clínica | Fuera de alcance |
| HL7 v2 (mensajes SIU) | FHIR cubre la interoperabilidad | Fuera de alcance |

### Mapeo a FHIR R4 (§22.4)

| Concepto interno | Recurso FHIR |
|---|---|
| centro | `Organization` (+ `Location` del centro) |
| box | `Location` (`physicalType` = `ro`, `partOf` el centro) |
| profesional | `Practitioner` + `PractitionerRole` |
| agenda de un profesional en un centro | `Schedule` |
| paciente | `Patient` (solo seudónimo, sin nombre ni RUN) |
| cita | `Appointment` (extensiones de estado interno y de riesgo) |
| cupo | `Slot` |
| lista de espera | `ServiceRequest` (no `Appointment` `waitlist`, D22) |
| oferta | `Task` (D23) |
| evento de auditoría | `AuditEvent` (solo jefa) |

Estados: `agendada`→`pending`, `confirmada`→`booked`, `llego`→`arrived`, `atendida`→`fulfilled`, `cancelada`→`cancelled`, `no_asistio`→`noshow`. Cupos: `disponible` y `sin_candidatos`→`free`, `ofreciendo`→`busy-tentative`, `recuperado`→`busy`, `expirado`→`busy-unavailable`. Ofertas: `pendiente`→`requested`, `acepta`→`completed`, `rechaza`→`rejected`, `no_contesta`→`failed`, `expirada`→`cancelled`. Detalle y URIs en `docs/spec/22-estandares-de-la-industria-de-la-salud.md` y `backend/app/fhir/`.

### Ejemplos de `curl` a `/api/fhir/*`

La identidad va en la cabecera `X-Usuario-Id` (1 y 2 secretarias, 3 jefa; AuditEvent solo la jefa). Ejecutados contra el sitio desplegado el 22-12-2026:

```bash
B=https://34-122-210-49.sslip.io
# CapabilityStatement: fhirVersion 4.0.1, 11 recursos
curl -s $B/api/fhir/metadata -H "X-Usuario-Id: 1"
# Citas del 16-12-2026 (Bundle searchset, total 51)
curl -s "$B/api/fhir/Appointment?date=2026-12-16&_count=1" -H "X-Usuario-Id: 1"
# Cupos libres
curl -s "$B/api/fhir/Slot?status=free" -H "X-Usuario-Id: 1"
# Auditoría como AuditEvent (jefa)
curl -s "$B/api/fhir/AuditEvent" -H "X-Usuario-Id: 3"
```

### Resultado de `fhir-validate` (D117)

`python scripts/tareas.py fhir-validate` exporta un recurso de cada tipo y lo valida con el validador oficial de HL7 contra FHIR 4.0.1 (requiere Java 17; en CI es el job `fhir-validate`). Resultado local del 22-12-2026 (`build/fhir/resultado.md`):

| Tipo | Errores | Advertencias |
|---|---|---|
| Appointment | 2 | 3 |
| ServiceRequest | 1 | 2 |
| AuditEvent, Location, Organization, Patient, Practitioner, PractitionerRole, Schedule, Slot, Task | 0 | 1 a 3 cada uno |

Los 3 errores son las extensiones propias (`https://noshow.example.cl/fhir/StructureDefinition/...`: estado interno de la cita, riesgo de inasistencia y prioridad clínica), que el validador base no conoce porque no hay `StructureDefinition` publicada. Ningún recurso declara `meta.profile`.

### Brechas conocidas frente a CL Core

- No se declara conformidad con CL Core (§22.6); la versión publicada vigente es la 1.9.3 y la 2.0.0 sigue en ballot (ver la verificación normativa más abajo).
- Sin nombre, RUN, sexo ni fecha de nacimiento: los datos ficticios no los traen, así que `Patient` no cumple los perfiles de identidad de CL Core.
- Los sistemas de identificadores y las terminologías usan URIs propias (`https://noshow.example.cl/fhir/...`) y no los del IG, y las extensiones propias no tienen `StructureDefinition` publicada.
- `fhir-validate` con el IG de CL Core es opcional (`FHIR_IG`) y no se ejecutó en esta entrega.

### Verificación normativa (H13)


Verificado el 22-12-2026 con fuentes oficiales o de la institución emisora. Esto es documentación del diseño, **no asesoría legal**.

| Afirmación | Fuente | Estado |
|---|---|---|
| Ley 21.668 (interoperabilidad de fichas clínicas, modifica la Ley 20.584) publicada en el Diario Oficial el 28-05-2024 | [Diario Oficial, ed. 43.861](https://www.diariooficial.interior.gob.cl/publicaciones/2024/05/28/43861/01/2498407.pdf) · [BCN](https://www.bcn.cl/leychile/navegar?idLey=21668) · [MINSAL](https://www.minsal.cl/ley-de-interoperabilidad-de-fichas-clinicas-fue-publicada-en-el-diario-oficial/) | Verificada. El plazo de adopción (18 meses según un resumen de la ACHS) no se verificó en el texto oficial: no se afirma aquí |
| Ley 21.855 publicada el 23-11-2026; la Ley 21.719 (datos personales) entra en vigencia el 15-10-2027 en lugar del 01-12-2026 | [Diario Oficial 23-11-2026](https://www.diariooficial.interior.gob.cl/publicaciones/2026/11/23/44606/01/2907953.pdf) · [Garrigues](https://www.garrigues.com/es_ES/noticia/chile-aplaza-octubre-2027-entrada-vigencia-nueva-ley-proteccion-datos-personales-modifica) | Verificada (el proyecto original proponía el 01-12-2027; rige lo promulgado). Los comentaristas coinciden en que no cambian los principios ni las obligaciones |
| La Ley 19.628 sigue vigente hasta esa fecha | Consecuencia de lo anterior | Verificada por inferencia; confirmar en BCN antes de citarla como definitiva |
| CL Core (HL7 Chile): versión **publicada vigente 1.9.3** (trial-use, FHIR R4 4.0.1, 2025-06-02); la **2.0.0 sigue en ballot** (build continuo) | [hl7chile.cl/fhir/ig/clcore](https://hl7chile.cl/fhir/ig/clcore/) · [build.fhir.org](https://build.fhir.org/ig/HL7Chile/clcore_ig/ImplementationGuide-hl7.fhir.cl.clcore.html) | Verificada; la spec hablaba de 2.0.0 en ballot. La fachada FHIR **no** declara conformidad con CL Core (§22.6) |

La app no es una ficha clínica (Ley 20.584) y no registra información clínica; por eso el Decreto 41/2012 queda fuera de alcance.

### Privacidad y seguridad (checklist §22.8)

Sitio público: https://34-122-210-49.sslip.io

| # | Control | Evidencia |
|---|---|---|
| P1 | Minimización | Solo datos ficticios del enunciado; sin nombres, RUN ni datos clínicos. La observación muestra «No registrar información clínica» (`frontend/src`); contrato de datos en `backend/tests/contrato/test_contrato_frontend.py` |
| P2 | Control de acceso por rol | Matriz aplicada en el backend: `backend/tests/integracion/test_api_transiciones.py` y `backend/tests/fhir/test_api_fhir.py` (403). **Excepción D108:** el sitio público no tiene protección delante: cualquiera puede cambiar el reloj o los datos de la demo. Reinicio: `deploy/DESPLIEGUE.md` (reimportar). Datos 100 % ficticios |
| P3 | Trazabilidad | `evento_auditoria`, `historial_estado_cita` y `oferta` append-only por trigger (`backend/alembic/versions/0001_esquema_inicial.py`); `backend/tests/integracion/test_auditoria.py` |
| P4 | Cifrado en tránsito | `curl -I http://34-122-210-49.sslip.io/` responde `308 Permanent Redirect` a `https://`; `curl -I https://…/` responde `200` con `Strict-Transport-Security: max-age=31536000` (`deploy/Caddyfile`) |
| P5 | Cifrado en reposo | Disco persistente de GCP (cifrado por defecto); respaldos `pg_dump` con permisos `600` (`deploy/setup-vm.sh`) |
| P6 | Sin datos personales en URLs ni logs | La auditoría guarda la ruta sin query string (`test_auditoria.py`); `paciente_id` son seudónimos ficticios |
| P7 | Secretos | `.env.prod` fuera de git (`.gitignore`) y con `600`; solo `.env.prod.example` versionado (`backend/tests/test_despliegue.py`) |
| P8 | Cabeceras de seguridad | Verificado con `curl -I https://34-122-210-49.sslip.io/`: `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Content-Security-Policy: default-src 'self'; …; frame-ancestors 'none'` |
| P9 | BD no expuesta | `docker-compose.prod.yml`: `db` sin `ports` y con `mem_limit`; solo Caddy publica 80/443. Rol de aplicación `NOSUPERUSER` (`deploy/initdb/`) |
| P10 | Limitación declarada | Sin autenticación real (fuera de alcance). Un uso con datos reales exigiría autenticación fuerte (OAuth2/OIDC o SMART on FHIR), consentimiento y evaluación de impacto |

## 8. Pregunta de defensa: 5.000 personas en la lista de espera

- La regla de orden no se aplica en memoria: se ejecuta en PostgreSQL con el índice parcial `idx_lista_espera_orden (especialidad_codigo, centro_id, prioridad_orden, fecha_ingreso, paciente_id) WHERE estado='activa'`, cuyo orden coincide con el `ORDER BY`. La base recorre el índice ya ordenado y se detiene al juntar `LIMIT` elegibles: costo ≈ O(log n + k), no O(n log n).
- Los filtros de R4 son `NOT EXISTS` apoyados en índices (`idx_cita_paciente_fecha`, `uq_oferta…`, `idx_oferta_paciente_pendiente`), evaluados solo para las filas recorridas.
- Se pagina (`limite=20`); la UI solo necesita el primero para ofrecer. `total_elegibles` es un `COUNT` sobre el mismo índice. El riesgo se calcula en lote con una consulta, sin N+1.
- Riesgos a escala y mitigaciones: muchas personas inelegibles al tope (con cita a esa hora) obligan a recorrer más filas, aún acotado; la concurrencia entre secretarias se resuelve con `SELECT … FOR UPDATE` del cupo y el único parcial de oferta pendiente; el historial de ofertas crece con índices por fecha y paginación; si la lista llegara a cientos de miles se particionaría `lista_espera` por especialidad y centro.

**Números medidos** (`python scripts/tareas.py test-perf`, 22-12-2026, PostgreSQL 15 local en Windows 10; 50 llamadas a `GET /api/cupos/{id}/candidatos?limite=20` con 5.000 personas activas, semilla fija):

| Medida | Resultado | Umbral |
|---|---|---|
| p95 | 32,5 ms | < 150 ms |
| Mediana | 22,2 ms | |
| Máximo | 33,3 ms | |
| Plan `EXPLAIN` | `Index Scan using idx_lista_espera_orden on lista_espera` (sin `Seq Scan` sobre `lista_espera`) | `idx_lista_espera_orden` |

La verificación del Sprint 2 midió p95 = 53,2 ms en otra ejecución (`docs/sprints/sprint-2/VERIFICACION.md`); la variación es de la máquina, el umbral se cumple en ambas. Las 2 pruebas de rendimiento pasan.

## 9. Uso y validación de la IA

El frontend, las pruebas y la documentación del Sprint 1 se generaron con Claude Code, con el ciclo `/sprint-planificar` → `/sprint-issues` → `/sprint-implementar` → `/revisar` → `/verificar` → `/documentar`. Cada fase usó el modelo declarado en `.claude/skills` y `.claude/agents` (planificación Opus; el resto Sonnet, salvo documentación en Haiku). El modelo efectivo por solicitud no queda registrado.

Validación:

- Pruebas escritas antes de la implementación en los issues #3, #6 y #7 (evidencias).
- Revisión estática con 8 hallazgos: 4 corregidos antes de verificar (R1, R2, R3 y R8) y 4 diferidos (`docs/sprints/sprint-1/REVISION.md`).
- Verificación por comandos: 120/120 pruebas, ESLint sin avisos, build de producción sin warnings (`docs/sprints/sprint-1/VERIFICACION.md`).
- Errores de la IA detectados y corregidos: falta de guard en `/agenda` y `/home`, CSV con nombre fijo y enlace fuera del DOM, gráficos sin alternativa textual, decisiones no registradas en HALLAZGOS y 4 archivos sin formato Prettier.

Ninguna corrección del usuario quedó registrada en `docs/proceso/CORRECCIONES.md`. Los registros de `docs/proceso/` están incompletos (ver `docs/proceso/BITACORA.md` e `INFORME.md`). Detalle en `docs/sprints/sprint-1/INFORME.md`.

Sprint 2 (backend, integración y documentación) se generó con el mismo ciclo. Modelos declarados en `.claude/`: planificación Opus (modo plan), issues, implementación, revisión y verificación Sonnet, documentación Haiku. El modelo efectivo por solicitud no queda registrado.

Validación del Sprint 2:

- Revisión estática: 0 críticos, 2 altos, 7 medios y 6 bajos. El alto de aceptar una oferta sin revalidar la lista de espera se corrigió (D92, commit `1b44c31`); el resto queda pendiente de decisión (`docs/sprints/sprint-2/REVISION.md`).
- Verificación por comandos: 303 pruebas de backend (más 2 de rendimiento), 104 de frontend, demo D27 14/14 pasos, cobertura de dominio y servicios del 97 % y p95 de 53,2 ms con 5.000 personas (`docs/sprints/sprint-2/VERIFICACION.md`).
- Errores de la IA detectados: aceptación de oferta sin revalidar la lista de espera (corregida); dos issues con pruebas escritas junto con el código y sin fase roja (`docs/sprints/sprint-2/evidencias/issue-24.md` e `issue-29.md`); reporte de importación escrito en `data/` (D64).
- Correcciones del usuario: ninguna registrada en `docs/proceso/CORRECCIONES.md`; la bitácora no detecta commits del usuario en la rama.

Mejora UI (rediseño de la interfaz, spec §23) se generó con el mismo ciclo en la rama `mejora-ui`. Planificación en modo plan; implementación, revisión y verificación con los modelos de `.claude/`; documentación en Haiku. El modelo efectivo por solicitud no queda registrado (pendiente de verificar).

Validación de Mejora UI (`docs/sprints/mejora-ui/`):

- Revisión: 12 hallazgos (2 altos, 5 medios, 5 bajos); 10 corregidos y 2 diferidos (B3 y B5) (`docs/sprints/mejora-ui/REVISION.md`).
- Verificación: lint sin errores, build sin warnings de presupuesto, 150/150 pruebas unitarias y 39/39 E2E en tres anchos (`docs/sprints/mejora-ui/VERIFICACION.md`).
- Errores de la IA detectados: dos altos de la UI-3 (rail de 72 px bajo 768 px y zoom bloqueado, WCAG 1.4.4), corregidos; Auditoría con 31 px de desborde a 820 px, corregido; el issue #41 se escribió con sus pruebas sin fase roja.
- Correcciones del usuario: 5 registradas en la bitácora (menú colapsable e íconos, tooltip, menú que no se expandía, orden de issues y aprobación de corregir medios y bajos). Ninguna quedó en `docs/proceso/CORRECCIONES.md`.
- Registro incompleto: la bitácora cuenta 13 ediciones de Claude en esta rama y el registro subestima los cambios (causa pendiente de verificar).

Sprint 3 (documentación, despliegue en GCP y CI/CD) se generó con el mismo ciclo en la rama `sprint-3-docs-deploy`, con un issue por subagente `implementador`. Modelos por fase según `.claude/`: planificación en Opus; `sprint-issues`, implementación, revisión y verificación en Sonnet; documentación en Haiku. El modelo efectivo por solicitud no queda registrado. Los comandos de `gcloud` del despliegue los ejecutó Claude a pedido y con aprobación explícita del usuario, un paso a la vez (D118).

Validación del Sprint 3 (`docs/sprints/sprint-3/`):

- Revisión: 0 críticos, 1 alto, 6 medios y 6 bajos. Se corrigieron el alto y los 6 medios; quedan diferidos los 6 bajos (`REVISION.md`).
- Verificación: 344 pruebas de backend (más 2 de rendimiento, p95 de 45,9 ms) y 151 de frontend, sin fallas; cobertura 93 %; CI en verde en los commits `b719b07` y `e6e03a9` (en `092b8db` y `55c073d` no hay run registrado: pendiente de verificar). Quedan abiertas la protección de `main` y el cierre de los issues #49 a #58 (`VERIFICACION.md`).
- Errores de la IA detectados y corregidos: Caddyfile con sintaxis inválida, formato pendiente y BD de CI en UTC (CI); secretos SSH interpolados en el CD (alto); humo del CD con la IP frente al certificado; `X-Forwarded-For` no confiado, así que `ip_origen` no servía; tope de rango incompleto; contraseña de BD sin codificar; y el supuesto de que CL Core 2.0.0 estaba vigente (la publicada es 1.9.3). Detalle en `docs/sprints/sprint-3/INFORME.md`.
- Correcciones del usuario: ninguna en `docs/proceso/CORRECCIONES.md`. Sus decisiones (aprobación de cada comando de `gcloud`, reimportación de la demo y aceptación de la verificación con fallas abiertas) están en `docs/proceso/prompts.jsonl`.

Datos del proceso (`docs/proceso/BITACORA.md`, generada por `scripts/bitacora.py` el 22-12-2026):

| Sprint | Solicitudes | Comandos `/` | Ediciones de Claude | Archivos distintos |
|---|---|---|---|---|
| 1 — Frontend | 29 | 8 | 11 | 11 |
| 2 — Backend, estándares e integración | 29 | 6 | 15 | 6 |
| 3 — Documentación, despliegue en GCP y CI/CD | 34 | 6 | 23 | 8 |
| Mejora UI | 32 | 12 | 13 | 5 |

- Commits asistidos por Claude (trailer `Co-Authored-By`): 109. Commits del usuario: 10, todos fusiones o el commit inicial; ninguna corrección de código registrada.
- Qué se revisó a mano: las decisiones de datos §6.2 (D51–D55), el guion de demo (D27), la fusión de cada PR y la ejecución de cada comando de despliegue.
- Pruebas que fallaban antes de implementar: se exigió en cada issue; dos casos sin fase roja quedaron declarados (issues #24, #29 y #41).
- Verificación contra `ejemplos_aceptacion.json`: `backend/tests/aceptacion/test_ejemplos_json.py`.
- Revisión de SQL con `EXPLAIN`: `tests/rendimiento/test_lista_5000.py` afirma `Index Scan` sobre `idx_lista_espera_orden` (sección 8).
- Errores de la IA detectados y corregidos: ver los listados por sprint más arriba; en el Sprint 3, `fhir-validate` mostró 3 errores en extensiones propias que quedan documentados como brecha, no ocultos.
- Límite del registro: los hooks no capturan el modelo efectivo por solicitud. `cambios.jsonl` registra 23 ediciones de Claude en el Sprint 3 (8 archivos); si el registro está completo no se puede comprobar desde el repo (pendiente de verificar).

## 10. Datos

Todos los datos son **100 % ficticios** (`data/`, no se modifican; listas oficiales NT N°231 en `data/codigos_n231/`). No hay nombres reales, RUN ni información clínica. **Fecha de referencia: 16-12-2026**, reloj simulado a las 12:00 (-03:00), zona horaria America/Santiago (D26 y D64). La auditoría registra la hora real del servidor (D25).
