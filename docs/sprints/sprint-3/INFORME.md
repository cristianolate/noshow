# Informe del Sprint 3: documentación, despliegue en GCP y CI/CD

Fecha: 2026-12-22 · Rama `sprint-3-docs-deploy` · Producción: https://34-122-210-49.sslip.io

## Resumen

- Se desplegó la app en GCP (`noshow-ucchristus`, VM e2-micro, Docker Compose + Caddy con HTTPS) y se agregaron CI y CD por SSH en GitHub Actions.
- Producción responde: `/api/salud` devuelve `ok`, la SPA responde 200, hay redirección 80 a 443 y las cabeceras de seguridad P8 están presentes (`VERIFICACION.md`).
- Verificación en verde: 344 pruebas de backend y 151 de frontend pasan sin fallas; cobertura 93 %; p95 de la lista de 5.000 personas en 45,9 ms. Una falla de formato se corrigió.
- Abiertos: issues #49 a #58 pendientes de cierre en `/sprint-cerrar`, protección de `main` (acción manual) y PR nuevo de la rama.
- Se revisó la rama: 1 hallazgo alto y 6 medios corregidos; 6 bajos diferidos.

## Issues

Estado según `gh issue list` del 22-12-2026. Evidencias en `docs/sprints/sprint-3/evidencias/`.

| Clave | # | Título | Estado | Evidencia |
|---|---|---|---|---|
| S3-00 | 48 | Preparación: cerrar #40/#44/#45, rama del sprint y estado | CERRADO | `issue-48.md` |
| S3-01 | 49 | Endurecimiento: tope del rango del panel, largo de observación e importar `--reporte` | ABIERTO (evidencia lista) | `issue-49.md` |
| S3-02 | 50 | Contenedores de producción: Dockerfile, compose, Caddyfile e initdb | ABIERTO (evidencia lista) | `issue-50.md` |
| S3-03 | 51 | CI en GitHub Actions | ABIERTO (evidencia lista) | `issue-51.md` (run 51013510314 en verde) |
| S3-04 | 52 | `setup-vm.sh` y `DESPLIEGUE.md` | ABIERTO (evidencia lista) | `issue-52.md` |
| S3-05 | 53 | CD por SSH al fusionar en `main` | ABIERTO (evidencia lista) | `issue-53.md` (run 51028945149 en verde) |
| S3-06 | 54 | `fhir-validate` en `tareas.py` y job en CI | ABIERTO (evidencia lista) | `issue-54.md` |
| S3-07 | 55 | Despliegue en GCP e importación de datos | ABIERTO (evidencia parcial) | `issue-55.md` (falta captura de la SPA) |
| S3-08 | 56 | Verificación normativa (H13) y checklist §22.8 | ABIERTO (evidencia lista) | `issue-56.md` |
| S3-09 | 57 | README §17 completo | ABIERTO (evidencia lista) | `issue-57.md` |
| S3-10 | 58 | Verificación final: guion de demo y matriz de trazabilidad | ABIERTO (evidencia lista) | `issue-58.md` (faltan capturas para el PR) |

Los issues #49 a #58 se cierran con `/sprint-cerrar`, según `VERIFICACION.md`.

## Decisiones tomadas

Registro completo en `docs/DECISIONES.md`. Siguiente número: D126.

| # | Decisión |
|---|---|
| D108 | Sitio público sin protección delante (riesgo aceptado; datos ficticios) |
| D109 | CD por SSH con llave dedicada; usuario `deploy` en el grupo `docker` |
| D110 | Imagen del backend se construye en la VM; frontend se compila en Actions |
| D111 | Tope de 366 días en `/api/panel/*` y `max_length=500` en `observacion` |
| D112 | Sin Docker local; `Makefile` delgado sobre `tareas.py` |
| D113 | Rol de aplicación NOSUPERUSER y `btree_gist` en `deploy/initdb/` |
| D114 | CI en un solo workflow `ci.yml` |
| D115 | `setup-vm.sh` idempotente y respaldo `pg_dump` por cron |
| D116 | `deploy.yml` con `known_hosts` fijo y humo al final |
| D117 | `fhir-validate` con el validador oficial de HL7 |
| D118 | Despliegue real en `noshow-ucchristus` con presupuesto en CLP |
| D119 | README reordenado según §17 con datos medidos |
| D120 | Demo verificada 14/14 en la URL pública (muta datos de producción) |
| D121 | Límite de tasa de 600 solicitudes por minuto por IP y tope de 1 MB en Caddy |
| D122 | Humo del CD con `--resolve` hacia la IP; uvicorn confía en `X-Forwarded-For` de Caddy |
| D123 | Tope de 366 días sobre el rango efectivo (también con un solo extremo) |
| D124 | URL de BD armada por partes (codifica la contraseña); respaldo sin `source` de `.env.prod` |
| D125 | Llave del CD con `restrict`; riesgo residual de `docker` documentado |

## Hallazgos de revisión

Revisión del 22-12-2026 (`REVISION.md`): 0 críticos, 1 alto, 6 medios y 6 bajos.

**Corregidos (7):**

- Alto: secretos SSH interpolados en `run` del CD, corregido en `4edb976`.
- Medio: llave del CD sin restricciones, corregido en `f5482d0` (D125).
- Medio: humo del CD con la IP frente al certificado de sslip.io, corregido en `d6d6555` (D122).
- Medio: `ip_origen` de la auditoría detrás de Caddy, corregido en `3d91208` (D122).
- Medio: tope de rango del panel sin evaluar con un solo extremo, corregido en `40389db` (D123).
- Medio: contraseña de BD sin codificar y respaldo con `source`, corregido en `ba38525` (D124).
- Medio: límite de tasa y tope de cuerpo, corregido en `a772ee2` (D121).

**Diferidos (6 bajos):**

- `/api/docs` y `/api/openapi.json` expuestos, y Swagger bloqueado por la CSP.
- Respaldo con `pipefail` que falla sin archivos previos; `.tmp` huérfanos; respaldos sin copia externa.
- `rsync` no instalado en la VM y llave GPG de Docker sin verificar la huella.
- `validator_cli.jar` descargado desde `latest` sin checksum; `urlopen` acepta cualquier esquema.
- Actions por etiqueta y no por SHA; imágenes sin versión fija; sin `HEALTHCHECK` en el backend.
- CD sin esperar al CI ni `environment` protegido.

Además, la verificación encontró una falla de formato (`ruff format` en `test_despliegue.py`), corregida en `092b8db`.

## Resultados de verificación

Fuente: `VERIFICACION.md` (22-12-2026), salvo que se indique otra cosa.

| Verificación | Resultado |
|---|---|
| `ruff check` (backend) | OK |
| `ruff format --check` (backend) | OK tras corregir 1 archivo; 112 archivos |
| `pytest backend -m "not rendimiento"` | 344 pasadas, 0 falladas, 2 deseleccionadas |
| Cobertura backend | 93 % (umbral 85 %) |
| Pruebas de aceptación, contrato y datos | 16 pasadas, 0 falladas |
| Rendimiento (5.000 personas) | 2 pasadas; p95 45,9 ms (mediana 34,3; máximo 57,3; umbral 150 ms) |
| Frontend lint | OK |
| Frontend unitarias | 151 pasadas en 20 archivos, 0 falladas |
| Frontend build | 0 warnings; inicial 1,22 MB bruto / 236,38 kB transferido |
| CI en GitHub (HEAD `55c073d`) | Run 51036674084 en success (`gh run list`) |
| Deploy en `main` | Run 51028945149 en success (fusión de #59) |
| `fhir-validate` local | Appointment 2 errores / 3 advertencias; ServiceRequest 1 / 2; los demás tipos sin errores (`issue-54.md`) |
| `GET /api/salud` | `{"estado":"ok","bd":"ok"}` |
| `GET /` | 200, `text/html` |
| Redirección 80 a 443 | 308 |
| Cabeceras P8 | HSTS, nosniff, X-Frame-Options DENY, Referrer-Policy no-referrer y CSP |
| `GET /api/fhir/metadata` | 401 sin `X-Usuario-Id`; 200 con la cabecera |
| Demo §14.7 en la URL pública | 14/14 pasos (`issue-58.md`, 22-12); no se volvió a ejecutar en la verificación |
| Evidencias de trazabilidad | 11 de 11 (`issue-48.md` a `issue-58.md`) |

Medida de rendimiento adicional: `test-perf` midió p95 de 32,5 ms en el issue #57 (`README.md` §8). Ambas medidas quedan dentro del umbral.

Fallas abiertas del DoD (`VERIFICACION.md`):

1. Issues #49 a #58 abiertos en GitHub.
2. `main` sin protección de rama (`gh api` responde 404) y sin checks requeridos.
3. La rama tiene 13 commits posteriores a `e15c574` y no hay PR nuevo hacia `main`.

## Uso de IA en el sprint

- Solicitudes registradas: 33; comandos `/`: 5 (`/sprint-issues 3`, `/sprint-implementar 3`, `/revisar 3`, `/verificar 3`, `/documentar 3`). Fuente: `docs/proceso/BITACORA.md`.
- Modelos por fase: planificación en Opus (`PLAN.md`, modo Plan); `sprint-issues` y `sprint-implementar` en Sonnet; implementación con `implementador` (Sonnet); revisión con `revisor` (Sonnet); verificación con `verificador` (Sonnet); documentación con `documentador` (Haiku). Fuente: `.claude/agents` y `.claude/skills`. El modelo efectivo por solicitud no queda registrado (`BITACORA.md`, nota de límite).
- Ediciones de Claude registradas en `cambios.jsonl`: 4 (4 archivos). La rama tiene 29 commits del sprint, todos con trailer de Claude: el registro de ediciones está subregistrado.
- Correcciones del usuario registradas en `CORRECCIONES.md`: ninguna. En el rango del sprint no hay commits del usuario; el único de la rama es la fusión del PR #59 (`fb1caae`).
- Decisiones del usuario durante el sprint: aprobación paso a paso de cada comando de `gcloud` (06:14 a 06:39), reimportación de la demo con `--reset` (07:13), aceptación de la verificación con fallas abiertas (07:40). Fuente: `prompts.jsonl`.
- Errores de la IA detectados y corregidos:
  1. Bloque `handle /api/*` del Caddyfile con sintaxis inválida; Caddy no arrancaba (CI, `issue-51.md`).
  2. `ruff format` pendiente en 2 archivos y BD de CI en UTC que rompía 2 pruebas (CI, `issue-51.md`).
  3. `test_despliegue.py` sin formatear en la verificación; corregido en `092b8db`. Por qué el CI no lo marcó: pendiente de verificar.
  4. Secretos SSH interpolados en el script del CD (alto de la revisión; `4edb976`).
  5. Humo del CD con la IP frente al certificado sslip.io, pese a la advertencia de D116 (`d6d6555`).
  6. uvicorn sin confiar en `X-Forwarded-For`, así que `ip_origen` de la auditoría no servía (`3d91208`).
  7. Tope de 366 días que solo se evaluaba con ambos extremos, y filtros sin largo máximo (`40389db`).
  8. Contraseña de BD sin codificar y respaldo que hacía `source` de `.env.prod` (`ba38525`).
  9. Supuesto de H13: CL Core 2.0.0 «vigente». La versión publicada vigente es 1.9.3 y la 2.0.0 sigue en ballot (`issue-56.md`).

## Pendientes para el siguiente sprint

- Abrir PR nuevo de `sprint-3-docs-deploy` a `main` (lo fusiona el usuario) y cerrar #49 a #58 con `/sprint-cerrar`.
- Proteger `main` y marcar como requeridos los checks `backend`, `frontend` y `humo-compose` (acción manual en GitHub).
- Tras fusionar, en la VM: `git checkout main` (`ESTADO.md`).
- Revertir el bloqueo de `gcloud` en `.claude/hooks/guardia.py` (`ESTADO.md`). El archivo figura como modificado en `git status`.
- Reimportar con `--reset` para dejar la demo limpia. La solicitud del 07:13 no tiene registro de ejecución: pendiente de verificar. Ver `deploy/DESPLIEGUE.md` §6.3.
- Capturas: de la SPA (issue #55) y de la demo o GIF para el PR (issue #58).
- Diferidos: 6 bajos de esta revisión; copia externa de los respaldos; `fhir-validate` con CL Core (`FHIR_IG`) no ejecutado.
- Pendientes heredados: B3 y B5 de Mejora UI; medios y bajos de la revisión S2 fuera de D111 (`README.md` §7).
- Registro del proceso: `cambios.jsonl` subregistra las ediciones (4 frente a 29 commits con trailer); el modelo efectivo por solicitud no se registra.
