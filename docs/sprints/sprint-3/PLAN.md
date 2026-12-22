# Plan del Sprint 3 — Documentación, despliegue en GCP y CI/CD

Fecha: 2026-12-22 · Modelo: Opus (modo Plan) · Rama: `sprint-3-docs-deploy` (desde `main` con #46 y #47 fusionados)
Proyecto GCP existente: **`noshow-ucchristus`** (todos los comandos `gcloud` llevan `--project=noshow-ucchristus`).

## Context
La app (backend FastAPI + frontend Angular/Ionic) está completa y validada en local, pero no hay URL pública, CI/CD ni README final. El Sprint 3 la despliega en la capa más económica de GCP (§16: e2-micro Always Free + Docker Compose + Caddy + sslip.io), agrega CI y CD con GitHub Actions y completa el README según §17. No existen todavía `Dockerfile`, `docker-compose.prod.yml`, `deploy/` ni `.github/workflows/`. Los recursos de GCP los crea el **usuario** (el hook `guardia.py` bloquea comandos `gcloud` de Claude); Claude escribe los archivos y los comandos exactos.

## 1. Objetivo y criterio de término
`https://<ip-con-guiones>.sslip.io` sirve la SPA y `/api/salud` responde ok; cada PR corre CI (check obligatorio) y cada fusión en `main` despliega en la VM; README §17 completo con evidencia.

## 2. Decisiones tomadas (respuestas del usuario) → D108 en adelante
| # | Decisión |
|---|---|
| D108 | **Sin protección** delante del sitio público (cierra D93 como riesgo aceptado): datos 100 % ficticios; se documenta en README (P2) que cualquiera puede cambiar el reloj o los datos; `DESPLIEGUE.md` incluye el comando de reinicio de la demo (reimportar). |
| D109 | **CD por SSH** con llave dedicada en secretos de GitHub (`VM_HOST`, `VM_USER=deploy`, `VM_SSH_KEY`, `VM_KNOWN_HOSTS`), en `push` a `main` + `workflow_dispatch`. Usuario `deploy` sin sudo, en grupo `docker`. |
| D110 | **Imagen del backend se construye en la VM** (`docker compose up -d --build`); CI solo verifica el build y corre una prueba de humo del compose. El frontend se compila en Actions (nunca en la e2-micro). |
| D111 | Endurecimiento antes de exponer: tope de **366 días** al rango de `/api/panel/*` (422) y **`max_length=500`** en `observacion`. Resto de medios/bajos de la revisión S2 → diferidos y anotados en README «Qué dejé fuera». |
| D112 | Sin Docker local (CLAUDE.md): `docker-compose.yml` de desarrollo y `make full` (§15.3/15.4) quedan fuera; el «prod-like» se valida en CI (job de humo con compose). Se agrega un `Makefile` delgado que delega en `scripts/tareas.py` (exigido por §15.4 y referenciado en §17). |

## 3. Inconsistencias detectadas
| # | Descripción | Evidencia | Propuesta |
|---|---|---|---|
| I1 | `importar` escribe el reporte en `--dir`; con `data/` montado `:ro` (§16.3 paso 7) falla | `backend/app/importador/importar.py:415`, `cli.py:29-34` (no pasa `ruta_reporte`) | Opción `--reporte <ruta>` en la CLI (el importador ya acepta `ruta_reporte`) |
| I2 | P9 exige usuario de BD sin superusuario; la imagen `postgres` crea `POSTGRES_USER` como superusuario | §22.8 P9, migración 0001 `CREATE EXTENSION btree_gist` | Script init en `deploy/initdb/`: crea `btree_gist` y el rol `noshow_app` NOSUPERUSER dueño de la BD; el backend usa ese rol |
| I3 | Spec §16.3 paso 5 copia `www` a mano; con CD lo hace Actions | §16.3 | `DESPLIEGUE.md` documenta ambos (primer despliegue manual, luego CD) |
| I4 | `fhir-validate` no existe en `tareas.py`; §17 lo cita como `make fhir-validate` | `scripts/tareas.py` (objetivos), §22.6 | Objetivo `fhir-validate` en `tareas.py` + Makefile; corre en CI (Java 17); Java 17 también existe en el equipo |
| I5 | Issues #40, #44, #45 implementados pero abiertos; `ESTADO.md` aún en Mejora UI | `gh issue list` | Cerrarlos en S3-00 |
| I6 | H13 (Ley 21.855, CL Core 2.0.0) sigue vigente | `docs/HALLAZGOS.md:43` | S3-08 verifica con fuentes oficiales |

## 4. Issues del sprint
| Clave | Título | Depende | T | Spec | Criterios de aceptación |
|---|---|---|---|---|---|
| S3-00 | Preparación: cerrar #40/#44/#45, rama del sprint, ESTADO | — | S | — | Issues cerrados con evidencia; `ESTADO.md` en Sprint 3 |
| S3-01 | Endurecimiento: tope rango panel, `max_length` observación, `importar --reporte` | — | S | §10, §12, §6.5 | Pruebas que fallan antes: rango > 366 d → 422; observación 501 car. → 422; importar con `--reporte` no escribe en `--dir` |
| S3-02 | `backend/Dockerfile`, `docker-compose.prod.yml`, `deploy/Caddyfile`, `deploy/initdb/`, `.env.prod.example` | S3-01 | M | §16.2, §22.8 P4/P7/P8/P9 | Imagen multi-stage Python 3.11 slim, usuario no root, `--workers 1`; db sin puerto, `mem_limit` 300m, flags de §16.2; Caddyfile literal de §16.2 + redirección 80→443; `data/` montado `:ro`; `docker compose config` válido |
| S3-03 | CI en Actions: ruff, pytest con servicio `postgres:15` (+`btree_gist`, 3 BD de D59), eslint/prettier, `ng test`, `ng build`, Playwright e2e; build de imagen + humo compose (`DOMINIO=http://localhost`, `/api/salud` 200) | S3-02 | M | §14, §15 | Corre en PR y push; job `ci` requerido en la protección de `main` (lo configura el usuario); verde en el PR del sprint |
| S3-04 | `deploy/setup-vm.sh` (Docker + compose, swap 2 GB, usuario `deploy`, clon, cron `pg_dump` 7 días con `600`) y `deploy/DESPLIEGUE.md` con comandos exactos (`--project=noshow-ucchristus`), alerta de presupuesto USD 1 y verificación Always Free | S3-02 | M | §16.1, §16.3 | Revisado por el usuario antes de ejecutar; incluye primer despliegue manual, importación, reinicio de demo, actualización y reversa |
| S3-05 | CD: workflow `deploy.yml` (build front → `scp www` → `ssh` git pull + `compose up -d --build` + `alembic upgrade head` → humo `/api/salud`) | S3-03, S3-04 | M | §16.3 p9 | Secretos solo en GitHub; falla si el humo falla; ejecutable con `workflow_dispatch` |
| S3-06 | `fhir-validate`: objetivo en `tareas.py`/Makefile y job en CI (Java 17, validador HL7) — H14 | S3-03 | S | §22.6, §17 7bis | Resultado anotado (errores/advertencias por recurso); `meta.profile` solo si pasa sin errores |
| S3-07 | **Usuario** ejecuta `DESPLIEGUE.md`: recursos GCP, `setup-vm.sh`, `.env.prod`, import; Claude asiste y verifica | S3-04, S3-05 | M | §16 | `https://<ip>.sslip.io/api/salud` ok; SPA carga; CD verde en una fusión de prueba |
| S3-08 | Verificación normativa (H13) y checklist §22.8 P1–P9 con evidencia | — | S | §22.1, §22.8 | Fuentes oficiales citadas; P4/P8 verificados con `curl -I` contra la URL |
| S3-09 | README §17 completo (Haiku): URL, cómo ejecutar, guion de demo, R1–R7, CA1–CA5, decisiones, qué dejé fuera, estándares + curl FHIR + brechas CL Core, 5.000 personas con números medidos, uso de IA desde `BITACORA.md`, datos | S3-06, S3-07, S3-08 | M | §17, §19, §20, §21 | Revisión del usuario; todos los enlaces y comandos probados |
| S3-10 | Verificación final: guion de demo §14.7 en la URL pública + matriz §21 | S3-07, S3-09 | S | §14.7, §21 | Capturas/GIF en el PR; matriz con enlaces a pruebas |

## 5. Orden y paralelismo
S3-00 → S3-01 → S3-02 → (S3-03 ∥ S3-04 ∥ S3-08) → (S3-05 ∥ S3-06) → **S3-07 (usuario)** → S3-09 → S3-10.

## 6. Riesgos y mitigaciones
- **Costos**: confirmar Always Free vigente (us-central1, e2-micro, pd-standard 30 GB, IP de la instancia en uso); alerta de presupuesto USD 1 antes de crear recursos; repo público → Actions gratis.
- **RAM 1 GB**: swap 2 GB, `mem_limit`, `--workers 1`, build del front fuera de la VM; si el build de la imagen falla por memoria, construir con `--no-cache` en horario sin tráfico.
- **Sitio abierto (D108)**: un visitante puede alterar la demo → comando de reinicio documentado; topes de D111 evitan agotar la VM.
- **Let's Encrypt/sslip.io**: límites de emisión; no recrear el volumen `caddy_data`.
- **Llave SSH en GitHub**: llave dedicada, usuario sin sudo, rotación documentada.
- **H13**: si no se verifica una afirmación normativa, redactar con cautela.

## 7. DoD
- [ ] Issues S3-00…S3-10 cerrados con evidencia
- [ ] CI verde y requerido en `main`; CD desplegó al menos una fusión
- [ ] URL pública HTTPS con cabeceras P8 verificadas
- [ ] `/revisar` sin críticos; `/verificar` en verde; `/documentar` ejecutado
- [ ] PR `sprint-3-docs-deploy` → `main` (lo fusiona el usuario)

## Archivos clave
Nuevos: `backend/Dockerfile`, `docker-compose.prod.yml`, `deploy/{Caddyfile,setup-vm.sh,DESPLIEGUE.md,initdb/}`, `.env.prod.example`, `.github/workflows/{ci.yml,deploy.yml}`, `Makefile`. Modificados: `backend/app/cli.py`, `backend/app/api/rutas_panel.py` (+ servicio `panel.py`), rutas con `observacion`, `scripts/tareas.py`, `README.md`, `docs/DECISIONES.md`, `docs/HALLAZGOS.md`.

## Tras la aprobación (paso 5 del skill)
Escribir `docs/sprints/sprint-3/PLAN.md` e `issues.json` (formato de `scripts/gh_issues.py`), agregar D108–D112 a `DECISIONES.md`, marcar H13/H14 según corresponda, actualizar `ESTADO.md` (fase: issues por crear). Siguiente: `/model sonnet`, modo Auto, `/clear`, `/sprint-issues 3`.

## Verificación
Local: `python scripts/resumen_pruebas.py -- pytest`, `npm run lint`, `ng test`, `ng build`, Playwright. CI: jobs verdes en el PR. Producción: `curl -I https://<ip>.sslip.io` (cabeceras P8, 80→443), `curl https://<ip>.sslip.io/api/salud`, guion de demo §14.7 en el navegador.
