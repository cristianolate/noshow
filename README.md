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

Orden de la primera ejecución: `backend-install` → `db-crear` → `migrate` → `import` → `api`. `db-crear` necesita PostgreSQL local y `POSTGRES_PASSWORD` en el `.env` de la raíz, que no se versiona (D66).

La CLI `sembrar-rendimiento --n 5000` de `app/cli.py` no tiene objetivo en `tareas.py`; su comando exacto queda pendiente de verificar. Si otro servicio ocupa el puerto 8000, uvicorn falla con WinError 10013: define `NOSHOW_API_PORT` (ocurrió en el equipo de desarrollo, `docs/sprints/sprint-2/evidencias/issue-20.md`).

Lint del frontend: `npm --prefix frontend run lint` (ESLint, tipos e2e y Prettier).

El proxy de `npm start` envía `/api` a http://localhost:$NOSHOW_API_PORT (8000 por defecto). El simulador del Sprint 1 fue retirado (D61): el frontend siempre usa la API real.

## Decisiones

Registro completo en `docs/DECISIONES.md`: K1–K5 (proceso del kit), D26–D50 (Sprint 1) y D51–D93 (Sprint 2). Las principales del frontend:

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
