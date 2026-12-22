# Informe del Sprint 3: documentación, despliegue en GCP y CI/CD

Fecha: 2026-12-22 · Rama `sprint-3-docs-deploy` · Producción: https://34-122-210-49.sslip.io

## Resumen

- Se desplegó la app en GCP (proyecto `noshow-ucchristus`, VM e2-micro, Docker Compose + Caddy con HTTPS) y se agregaron CI y CD por SSH en GitHub Actions (`VERIFICACION.md`, `evidencias/issue-55.md`).
- Producción responde: `/api/salud` devuelve `{"estado":"ok","bd":"ok"}`, `/` responde 200, 80 redirige a 443 (308) y las cabeceras P8 están presentes (`VERIFICACION.md`, `evidencias/issue-56.md`).
- Verificación local: 344 pruebas de backend y 151 de frontend pasan, sin fallas; cobertura backend 93 %; p95 de la lista de 5.000 personas 45,9 ms (`VERIFICACION.md`).
- Revisión: 0 críticos, 1 alto y 6 medios corregidos; 6 bajos diferidos (`REVISION.md`).
- Abierto: cierre en GitHub de #49 a #58, protección de `main` (acción manual) y PR nuevo de la rama. El usuario aceptó pasar a documentación con estas fallas abiertas (`VERIFICACION.md`).

## Issues

Estado según `VERIFICACION.md` (22-12-2026). Evidencias en `docs/sprints/sprint-3/evidencias/`.

| Clave | # | Título | Estado | Evidencia |
|---|---|---|---|---|
| S3-00 | 48 | Preparación: cerrar #40/#44/#45, rama del sprint y estado | CERRADO | `issue-48.md` |
| S3-01 | 49 | Endurecimiento: tope del rango del panel, largo de observación e importar `--reporte` | ABIERTO (evidencia completa) | `issue-49.md` |
| S3-02 | 50 | Contenedores de producción: Dockerfile, compose, Caddyfile e initdb | ABIERTO (evidencia completa) | `issue-50.md` |
| S3-03 | 51 | CI en GitHub Actions: lint, pruebas backend y frontend, e2e y humo del compose | ABIERTO (evidencia completa) | `issue-51.md` (run 51013510314 en verde) |
| S3-04 | 52 | `setup-vm.sh` y `DESPLIEGUE.md` con comandos exactos para `noshow-ucchristus` | ABIERTO (evidencia completa) | `issue-52.md` |
| S3-05 | 53 | CD: despliegue automático en la VM por SSH al fusionar en `main` | ABIERTO (evidencia completa) | `issue-53.md` (run 51028945149 en success) |
| S3-06 | 54 | `fhir-validate`: objetivo en `tareas.py`/Makefile y job en CI (H14) | ABIERTO (evidencia completa) | `issue-54.md` |
| S3-07 | 55 | Despliegue en GCP (lo ejecuta el usuario) e importación de datos | ABIERTO (evidencia parcial: falta captura de la SPA) | `issue-55.md` |
| S3-08 | 56 | Verificación normativa (H13) y checklist de privacidad §22.8 | ABIERTO (evidencia completa) | `issue-56.md` |
| S3-09 | 57 | README §17 completo | ABIERTO (evidencia completa; revisión del usuario pendiente) | `issue-57.md` |
| S3-10 | 58 | Verificación final: guion de demo en la URL pública y matriz de trazabilidad | ABIERTO (faltan capturas para el PR) | `issue-58.md` |

Los issues #49 a #58 se cierran con `/sprint-cerrar 3`, con la línea «Resumen para cierre» de cada evidencia.

## Decisiones tomadas

Registro completo en `docs/DECISIONES.md`. Siguiente número: D126.

| # | Decisión |
|---|---|
| D108 | Sitio público sin protección delante (riesgo aceptado; datos ficticios) |
| D109 | CD por SSH con llave dedicada; usuario `deploy` sin sudo, en el grupo `docker` |
| D110 | Imagen del backend se construye en la VM; el frontend se compila en Actions |
| D111 | Tope de 366 días en `/api/panel/*` y `max_length=500` en `observacion` |
| D112 | Sin Docker local; `Makefile` delgado sobre `scripts/tareas.py` |
| D113 | Rol de aplicación NOSUPERUSER y `btree_gist` en `deploy/initdb/` |
| D114 | CI en un solo workflow `ci.yml` (jobs backend, frontend, humo-compose) |
| D115 | `setup-vm.sh` con respaldo `pg_dump` por cron (7 archivos, permisos 600) |
| D116 | `deploy.yml` con `known_hosts` fijo, `git pull --ff-only` y humo al final |
| D117 | `fhir-validate` con el validador oficial de HL7 (Java 17 solo en CI y opcional en local) |
| D118 | Despliegue real en `noshow-ucchristus` con presupuesto de 1.000 CLP (la cuenta factura en CLP) |
| D119 | README reordenado según §17, con datos medidos el 22-12-2026 |
| D120 | Demo 14/14 en la URL pública; el script muta la BD de producción |
| D121 | Límite de tasa de 600 solicitudes por minuto por IP y tope de 1 MB en Caddy (revisión) |
| D122 | Humo del CD con `--resolve` hacia la IP; uvicorn confía en `X-Forwarded-For` de Caddy (revisión) |
| D123 | Tope de 366 días sobre el rango efectivo, también con un solo extremo (revisión) |
| D124 | URL de BD armada por partes con la contraseña codificada; respaldo sin `source` de `.env.prod` (revisión) |
| D125 | Llave del CD registrada con `restrict`; riesgo residual de `docker` documentado (revisión) |

## Hallazgos de revisión

Revisión del 22-12-2026 (`REVISION.md`): 0 críticos, 1 alto, 6 medios y 6 bajos.

Corregidos (7):

- Alto: secretos SSH interpolados en el `run` del CD (`4edb976`, D109/D116).
- Medio: llave del CD sin restricciones (`f5482d0`, D125).
- Medio: humo del CD con la IP frente al certificado de sslip.io (`d6d6555`, D122).
- Medio: `ip_origen` de la auditoría detrás de Caddy (`3d91208`, D122).
- Medio: tope de rango del panel sin evaluar con un solo extremo y filtros sin largo máximo (`40389db`, D123).
- Medio: contraseña de BD sin codificar y respaldo con `source` de `.env.prod` (`ba38525`, D124).
- Medio: sin límite de tasa ni tope de cuerpo (`a772ee2`, D121).

Diferidos (6 bajos, `REVISION.md`):

- `/api/docs` y `/api/openapi.json` expuestos; Swagger bloqueado por la CSP.
- Respaldo con `pipefail` que falla sin archivos previos, `.tmp` huérfanos y respaldos sin copia externa.
- `rsync` no instalado en la VM y huella de la llave GPG de Docker sin verificar.
- `validator_cli.jar` descargado desde `latest` sin checksum; `urlopen` acepta cualquier esquema.
- Actions e imágenes sin fijar por SHA o versión; sin `HEALTHCHECK` en el backend.
- CD sin esperar al CI ni `environment` protegido.

## Resultados de verificación

Fuente: `VERIFICACION.md` (22-12-2026), salvo que se indique otra cosa.

| Verificación | Resultado |
|---|---|
| `ruff check` (backend) | OK |
| `ruff format --check` (backend) | OK tras corregir 1 archivo (`backend/tests/test_despliegue.py`, commit `f5482d0`); 112 archivos |
| `pytest backend -m "not rendimiento"` | 344 pasadas, 0 falladas, 2 deseleccionadas |
| Cobertura backend | 93 % (umbral 85 %) |
| Pruebas de aceptación, contrato y datos | 16 pasadas, 0 falladas |
| Rendimiento (5.000 personas) | 2 pasadas; p95 45,9 ms (mediana 34,3; máximo 57,3; umbral 150 ms) |
| Medición adicional (`test-perf`, #57) | p95 32,5 ms (`issue-57.md`) |
| Frontend lint | OK |
| Frontend unitarias | 151 pasadas en 20 archivos, 0 falladas |
| Frontend build | 0 warnings; inicial 1,22 MB bruto / 236,38 kB transferido |
| CI en GitHub | Verde en `b719b07` (run 51033580820) y en `e6e03a9` (run 51035064976). Sin run registrado en las fuentes para `092b8db` ni `55c073d`: pendiente de verificar |
| Deploy en `main` | Run 51028945149 en success (fusión del PR #59) |
| `fhir-validate` local | Appointment 2 errores / 3 advertencias; ServiceRequest 1 / 2; los demás tipos sin errores (`issue-54.md`) |
| `GET /api/salud` | `{"estado":"ok","bd":"ok"}` |
| `GET /` | 200, `text/html` |
| Redirección 80 a 443 | 308 |
| Cabeceras P8 | HSTS, nosniff, X-Frame-Options DENY, Referrer-Policy no-referrer y CSP |
| `GET /api/fhir/metadata` | 401 sin `X-Usuario-Id`; 200 con la cabecera |
| Demo §14.7 en la URL pública | 14/14 pasos (`issue-58.md`); no se volvió a ejecutar en la verificación |
| Trazabilidad | 11 de 11 evidencias (`issue-48.md` a `issue-58.md`) |

Fallas abiertas del DoD (`VERIFICACION.md`):

1. Issues #49 a #58 abiertos en GitHub.
2. `main` sin protección de rama y sin checks requeridos (la API responde 404).
3. La rama tiene commits posteriores al merge del PR #59 y no hay PR nuevo hacia `main`.

## Uso de IA en el sprint

- Solicitudes registradas: 34 y 6 comandos `/` (`docs/proceso/BITACORA.md`): `/sprint-issues 3`, `/sprint-implementar 3`, `/revisar 3`, `/verificar 3` y `/documentar 3` (dos veces: 07:42 y 07:55).
- Modelos por fase, según `.claude/skills` y `.claude/agents`: planificación Opus (modo plan); `/sprint-issues` y `/sprint-implementar` en Sonnet (implementación con el subagente `implementador`, Sonnet); `/revisar` con `revisor` (Sonnet); `/verificar` con `verificador` (Sonnet); `/documentar` con `documentador` (Haiku). El modelo efectivo por solicitud no queda registrado.
- Ediciones de Claude en `cambios.jsonl`: 23 en 8 archivos distintos (`BITACORA.md`, regenerada al cerrar; incluye las de esta documentación). La rama tiene 30 commits del sprint sin fusiones, todos con trailer de Claude. Si el registro de ediciones está completo no se puede comprobar desde el repo (pendiente de verificar).
- Correcciones del usuario en `CORRECCIONES.md`: ninguna. El único commit del usuario en el sprint es la fusión del PR #59 (`fb1caae`). Sus decisiones quedan en `prompts.jsonl`: aprobación de cada comando de `gcloud` (06:14 a 06:39), reimportación de la demo con `--reset` (07:13) y aceptación de la verificación con fallas abiertas (07:40).
- Errores de la IA detectados y corregidos:
  1. Bloque `handle /api/*` del Caddyfile con sintaxis inválida; Caddy no arrancaba (CI, `issue-51.md`).
  2. `ruff format` pendiente en 2 archivos y BD de CI en UTC que rompía 2 pruebas (CI, `issue-51.md`).
  3. `test_despliegue.py` sin formatear en la verificación; el formato se aplicó en `f5482d0`, aunque el mensaje de `092b8db` dice que lo corrige. Por qué el CI no lo marcó: pendiente de verificar.
  4. Secretos SSH interpolados en el script del CD (alto de la revisión; `4edb976`).
  5. Humo del CD con la IP frente al certificado sslip.io, pese a la advertencia de D116 (`d6d6555`).
  6. uvicorn sin confiar en `X-Forwarded-For`, así que `ip_origen` de la auditoría no servía (`3d91208`).
  7. Tope de 366 días que solo se evaluaba con ambos extremos, y filtros sin largo máximo (`40389db`).
  8. Contraseña de BD sin codificar y respaldo que hacía `source` de `.env.prod` (`ba38525`).
  9. Supuesto de H13: CL Core 2.0.0 «vigente». La versión publicada vigente es 1.9.3 y la 2.0.0 sigue en ballot (`issue-56.md`).

## Pendientes para el siguiente sprint

- Abrir PR nuevo de `sprint-3-docs-deploy` a `main` (lo fusiona el usuario) y cerrar #49 a #58 con `/sprint-cerrar 3`.
- Proteger `main` y marcar como requeridos los checks `backend`, `frontend` y `humo-compose` (acción manual en GitHub).
- Tras fusionar, en la VM: `git checkout main` (`ESTADO.md`).
- Revertir el bloqueo de `gcloud` en `.claude/hooks/guardia.py` (`ESTADO.md`). El archivo figura como modificado en `git status` y no forma parte de este commit.
- Reimportar con `--reset` para dejar la demo limpia (la BD de producción quedó mutada por la demo, `issue-58.md`). No hay registro de que la solicitud de 07:13 se haya ejecutado: pendiente de verificar. Ver `deploy/DESPLIEGUE.md` §6.3.
- Capturas: de la SPA (#55) y de la demo o GIF para el PR (#58).
- Referencia de `main`: la rama local `main` está en `782c55c`, y `origin/main` en `fb1caae`. Por eso `git log main..HEAD` devuelve 84 commits; el rango del sprint es `origin/main..HEAD` (16 commits). Decidir si se actualiza la rama local (pendiente).
- Diferidos: 6 bajos de esta revisión; copia externa de los respaldos; `fhir-validate` con CL Core (`FHIR_IG`) no ejecutado.
- Pendientes heredados: B3 y B5 de Mejora UI; medios y bajos de la revisión S2 fuera de D111 (`README.md` §7).
