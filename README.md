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
| `python scripts/tareas.py front-install` | Instala dependencias del frontend (`npm ci`) |
| `python scripts/tareas.py front` | Levanta el frontend en http://localhost:8100 (proxy de `/api` a la API en http://localhost:8000; requiere `python scripts/tareas.py api`) |
| `python scripts/tareas.py demo` | Recorre el guion D27 contra la API real (`api` levantada e `import` hecho) |
| `python scripts/tareas.py test-front` | Corre las pruebas unitarias (Vitest, `ng test --no-watch`) |
| `python scripts/tareas.py build-front` | Compila el frontend para producción |

Lint del frontend: `npm --prefix frontend run lint` (ESLint, tipos e2e y Prettier).

El proxy de `npm start` envía `/api` a http://localhost:8000. El simulador del Sprint 1 fue retirado (D61): el frontend siempre usa la API real.

## Decisiones

Registro completo en `docs/DECISIONES.md`: K1–K5 (proceso del kit) y D26–D50 (Sprint 1). Las principales del frontend:

- **D26:** reloj simulado en 16-12-2026 12:00 (-03:00). El LEEME prevalece sobre las 08:00 de §9.
- **D27:** guion de demo §14.7 corregido (CIT-0068, CIT-0069 y PAC-052).
- **D28 y D37:** la API simulada replica el flujo de demo en memoria. No es la implementación oficial de las reglas R1–R7 y se retira en S2.
- **D29:** versiones fijadas sin `^` (Ionic 8.8, Angular 21, ng2-charts 10).
- **D35:** pruebas con Vitest, sin ChromeHeadless.
- **D43 y D47:** apartan de §11.4 y §12 (`ion-select` y dos alertas; enlace a `/historial`). Pendientes de aprobación en el PR.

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

Recortes del Sprint 1:

- Sin backend, base de datos, FHIR ni despliegue: van en S2 y S3.
- El simulador no implementa las reglas oficiales R1–R7; eso es S2.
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
