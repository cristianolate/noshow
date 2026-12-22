# noshow — Cupos que no se pierden

Herramienta web para la agenda ambulatoria: registra estados de citas, recupera cupos liberados ofreciéndolos en orden a la lista de espera y entrega un panel a la jefa del centro. **Datos 100 % ficticios** (fecha de referencia 16-12-2026).

> Este README se completa sprint a sprint con `/documentar` (estructura de la sección 17 de `ESPECIFICACION.md`).
> Para trabajar en el proyecto con Claude Code, ver [`README-KIT.md`](README-KIT.md).

## Estado
Ver `docs/sprints/ESTADO.md`. Sprint 1 (frontend con API simulada): informe en `docs/sprints/sprint-1/INFORME.md`.

## Cómo ejecutar

Requisitos: Windows 10 con Git Bash, sin `make` y sin Docker local. Node.js y npm (versión exacta: pendiente de verificar). Python 3.11. Google Chrome: pendiente de verificar, porque las pruebas del frontend usan Vitest (D35) y no ChromeHeadless.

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
| `python scripts/tareas.py test-front` | Corre las pruebas unitarias (Vitest, `ng test --no-watch`) |
| `python scripts/tareas.py build-front` | Compila el frontend para producción |
| `npm --prefix frontend run test:e2e` | Pruebas E2E con Playwright en 390, 820 y 1440 px, con la API mockeada (no necesita backend ni BD). Primera vez: `cd frontend && npx playwright install chromium` (`docs/sprints/mejora-ui/evidencias/issue-45.md`) |

Orden de la primera ejecución: `backend-install` → `db-crear` → `migrate` → `import` → `api`. `db-crear` necesita PostgreSQL local y `POSTGRES_PASSWORD` en el `.env` de la raíz, que no se versiona (D66).

La CLI `sembrar-rendimiento --n 5000` de `app/cli.py` no tiene objetivo en `tareas.py`; su comando exacto queda pendiente de verificar. Si otro servicio ocupa el puerto 8000, uvicorn falla con WinError 10013: define `NOSHOW_API_PORT` (ocurrió en el equipo de desarrollo, `docs/sprints/sprint-2/evidencias/issue-20.md`).

Lint del frontend: `npm --prefix frontend run lint` (ESLint, tipos e2e y Prettier).

El proxy de `npm start` envía `/api` a http://localhost:$NOSHOW_API_PORT (8000 por defecto). El simulador del Sprint 1 fue retirado (D61): el frontend siempre usa la API real.

Puerto en el equipo de desarrollo (Mejora UI): el 8000 lo ocupaba otro servicio (`WinError 10013`). El cambio local a 8001 en `scripts/tareas.py`, `frontend/proxy.conf.json` y `frontend/angular.json` **no está commiteado** en la rama, y la variable `NOSHOW_API_PORT` no existe en el código. Pendiente de decidir (D94 pendiente de verificar).

## Estándares y normativa (verificación H13)

Verificado el 22-12-2026 con fuentes oficiales o de la institución emisora. Esto es documentación del diseño, **no asesoría legal**.

| Afirmación | Fuente | Estado |
|---|---|---|
| Ley 21.668 (interoperabilidad de fichas clínicas, modifica la Ley 20.584) publicada en el Diario Oficial el 28-05-2024 | [Diario Oficial, ed. 43.861](https://www.diariooficial.interior.gob.cl/publicaciones/2024/05/28/43861/01/2498407.pdf) · [BCN](https://www.bcn.cl/leychile/navegar?idLey=21668) · [MINSAL](https://www.minsal.cl/ley-de-interoperabilidad-de-fichas-clinicas-fue-publicada-en-el-diario-oficial/) | Verificada. El plazo de adopción (18 meses según un resumen de la ACHS) no se verificó en el texto oficial: no se afirma aquí |
| Ley 21.855 publicada el 23-11-2026; la Ley 21.719 (datos personales) entra en vigencia el 15-10-2027 en lugar del 01-12-2026 | [Diario Oficial 23-11-2026](https://www.diariooficial.interior.gob.cl/publicaciones/2026/11/23/44606/01/2907953.pdf) · [Garrigues](https://www.garrigues.com/es_ES/noticia/chile-aplaza-octubre-2027-entrada-vigencia-nueva-ley-proteccion-datos-personales-modifica) | Verificada (el proyecto original proponía el 01-12-2027; rige lo promulgado). Los comentaristas coinciden en que no cambian los principios ni las obligaciones |
| La Ley 19.628 sigue vigente hasta esa fecha | Consecuencia de lo anterior | Verificada por inferencia; confirmar en BCN antes de citarla como definitiva |
| CL Core (HL7 Chile): versión **publicada vigente 1.9.3** (trial-use, FHIR R4 4.0.1, 2025-06-02); la **2.0.0 sigue en ballot** (build continuo) | [hl7chile.cl/fhir/ig/clcore](https://hl7chile.cl/fhir/ig/clcore/) · [build.fhir.org](https://build.fhir.org/ig/HL7Chile/clcore_ig/ImplementationGuide-hl7.fhir.cl.clcore.html) | Verificada; la spec hablaba de 2.0.0 en ballot. La fachada FHIR **no** declara conformidad con CL Core (§22.6) |

La app no es una ficha clínica (Ley 20.584) y no registra información clínica; por eso el Decreto 41/2012 queda fuera de alcance.

## Privacidad y seguridad (checklist §22.8)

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

## Decisiones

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

## Qué dejé fuera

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

## Uso y validación de la IA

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
- Registro incompleto: `docs/proceso/cambios.jsonl` tiene 2 ediciones de Claude en la rama, frente a 219 archivos cambiados (causa pendiente de verificar).
