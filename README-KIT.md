# Kit de desarrollo noshow con Claude Code (VS Code · Windows 10 · Git Bash)

## 1. Qué contiene

```
CLAUDE.md                       Reglas del proyecto (se cargan en cada sesión; corto a propósito)
ESPECIFICACION.md               Fuente de verdad (sin modificar)
data/                           Datos del desafío + codigos_n231/ (protegidos contra edición)
docs/spec/                      Spec dividida por sección + INDICE.md (los agentes leen solo lo necesario)
docs/HALLAZGOS.md               Inconsistencias spec ↔ datos ya detectadas, con propuesta
docs/DECISIONES.md              Registro de decisiones (D1–D25 de la spec + K1–K5 del kit + nuevas)
docs/sprints/                   ESTADO.md, PLANTILLA_PLAN.md y sprint-{1,2,3}/ALCANCE.md
docs/proceso/                   Bitácora del uso de IA (prompts, cambios, correcciones)
.claude/settings.json           Permisos, bloqueos y hooks
.claude/agents/                 planificador (Opus), implementador/revisor/verificador (Sonnet),
                                documentador (Haiku), Explore (Haiku, búsqueda barata)
.claude/skills/                 /sprint-planificar /sprint-issues /sprint-implementar /issue-implementar
                                /revisar /verificar /documentar /sprint-cerrar /registrar-correccion
.claude/hooks/                  registro de prompts y cambios, guardia, contexto de sesión, formato ruff
scripts/                        gh_issues.py, resumen_pruebas.py, bitacora.py, tareas.py, dividir_spec.py, instalar_kit.sh
.github/                        Plantillas de issue y de PR
```

### Modelo y modo por fase

| Fase | Comando | Modelo | Modo de la sesión |
|---|---|---|---|
| Planificación | `/sprint-planificar N` | Opus (fijado en el skill) | **Plan** |
| Issues en GitHub | `/sprint-issues N` | Sonnet | Auto |
| Implementación | `/sprint-implementar N` o `/issue-implementar #` | Sonnet (subagente) | Auto |
| Revisión de código | `/revisar N` | Sonnet (subagente solo lectura) | Auto |
| Pruebas y verificación | `/verificar N` | Sonnet (subagente) | Auto |
| Documentación | `/documentar N` | Haiku (subagente) | Auto |
| Cierre y PR | `/sprint-cerrar N` | Sonnet | Auto |
| Registrar corrección | `/registrar-correccion texto` | Haiku | cualquiera |

Los skills fijan el modelo con `model:` y los subagentes con `model:` y `permissionMode:`. El **modo** de la sesión principal lo eliges tú con **Shift+Tab** (o el selector de modo de la extensión). Además, al iniciar la sesión elige el modelo base con `/model` (Opus para planificar, Sonnet para lo demás); así la conversación principal también usa el modelo correcto entre comandos.

## 2. Instalación (una vez)

Requisitos en Windows: Git for Windows (Git Bash), Python 3.11 en el PATH como `python`, Node.js LTS, GitHub CLI (`gh`), PostgreSQL ≥ 15 local con `psql` en el PATH, VS Code con la extensión Claude Code.

```bash
git clone https://github.com/cristianolate/noshow.git
cd noshow
# descomprime el kit encima (el contenido de noshow-kit/ va en la raíz del repo)
bash scripts/instalar_kit.sh
cp .env.example .env    # completa POSTGRES_ADMIN_PASSWORD y la clave del usuario noshow
```

Crea el usuario de la base de datos una vez (en Git Bash, con el superusuario de tu instalación):
```bash
psql -U postgres -h localhost -c "CREATE ROLE noshow LOGIN PASSWORD 'noshow_dev';"
python scripts/tareas.py db-crear
```

Protege `main` en GitHub (Settings → Branches → regla para `main` con «Require a pull request before merging»). Luego sube el kit:
```bash
git add -A && git commit -m "chore: kit de desarrollo con Claude Code" && git push
```
Abre la carpeta en VS Code y abre el panel de Claude Code. Al iniciar verás el contexto del hook (sprint, rama, últimos commits). Acepta la confianza del proyecto para que se carguen hooks, skills y agentes.

## 3. Ciclo de cada sprint (paso a paso)

Antes de empezar, lee `docs/HALLAZGOS.md`: ahí están las decisiones que Opus te va a preguntar.

**Paso 1 — Planificar (Opus · modo Plan)**
```
/clear
/model opus
(Shift+Tab hasta «plan mode»)
/sprint-planificar 1
```
Opus lee el alcance, los hallazgos y solo las secciones de spec necesarias; te pregunta las decisiones abiertas (tarjetas de opción múltiple) y presenta el plan. Revísalo: si algo no te convence, pide cambios antes de aprobar. Al aprobar, sale de modo Plan y escribe `PLAN.md`, `issues.json` y las decisiones nuevas.
Si corriges el plan, registra: `/registrar-correccion Cambié X del plan porque Y`.

**Paso 2 — Crear issues (Sonnet · Auto)**
```
/clear
/model sonnet
(Shift+Tab hasta «auto»)
/sprint-issues 1
```
Crea etiquetas, milestone, rama `sprint-1-frontend` e issues (con dependencias), y sube el plan.

**Paso 3 — Implementar (Sonnet · Auto)**
```
/clear
/sprint-implementar 1
```
Recorre los issues en orden; cada uno lo hace el subagente `implementador` en su propio contexto (prueba primero, commit `Refs #n`, evidencia en `docs/sprints/sprint-1/evidencias/`). Si un issue requiere una decisión tuya, se detiene y pregunta.
Alternativa con más control: `/issue-implementar 12`, revisas, `/clear`, siguiente.
Si editas código a mano, haz commit sin trailer de Claude (queda como corrección en la bitácora) y registra el motivo con `/registrar-correccion`.

**Paso 4 — Revisar código (Sonnet · Auto)**
```
/clear
/revisar 1
```
El `revisor` (solo lectura) escribe `REVISION.md`; los críticos y altos se corrigen con su prueba; los medios y bajos te los consulta.

**Paso 5 — Pruebas y verificación (Sonnet · Auto)**
```
/verificar 1
```
Corre lint, pruebas, build y criterios de aceptación; escribe `VERIFICACION.md`. Sprint 1: prueba además el guion de demo en el navegador con `python scripts/tareas.py front` (http://localhost:8100) y el tour Driver.js.

**Paso 6 — Documentar (Haiku)**
```
/clear
/documentar 1
```
Regenera `docs/proceso/BITACORA.md` y escribe `INFORME.md`, las secciones del README afectadas y el resumen de cierre de cada issue.

**Paso 7 — Cerrar el sprint y abrir el PR (Sonnet)**
```
/sprint-cerrar 1
```
Comenta la evidencia en cada issue, los cierra y abre el PR hacia `main` (con `Closes #n`). **Tú** revisas el PR en GitHub y lo fusionas (Claude tiene bloqueado `gh pr merge` y el push a `main`). Después:
```bash
git switch main && git pull
```

Repite con `2` y `3`.

## 4. Notas por sprint

**Sprint 1 — Frontend.** Se construye contra una API simulada fiel a §10 (decisión K1/H12). Confirma en la planificación: hora inicial del reloj (H1: 12:00), guion de demo corregido (H4: CIT-0068 / CIT-0069 del 17-12), CEN-02 vacío (H10), alcance del simulador, Driver.js.

**Sprint 2 — Backend.** PostgreSQL local (sin Docker): `python scripts/tareas.py backend-install migrate import api`. El punto ⛔ de §6.2 se resuelve en el issue S2-02 con H2, H3, H8 y H9. El último issue integra el frontend y retira el simulador.

**Sprint 3 — Documentación, despliegue y CI/CD.** Claude prepara Dockerfile, compose de producción, Caddy, GitHub Actions y `deploy/DESPLIEGUE.md`, pero **tú** ejecutas los comandos `gcloud` que crean recursos o pueden cobrar (el hook los bloquea para Claude). Antes de crear la VM, revisa las condiciones vigentes del nivel Always Free y crea una alerta de presupuesto. El README final (Haiku) se arma desde `DECISIONES.md`, los informes y `BITACORA.md`.

## 5. Ahorro de tokens incorporado

1. **Spec dividida** (`docs/spec/`) + índice: cada skill lee solo sus secciones en vez de las ~1.600 líneas.
2. **`CLAUDE.md` corto** (se carga siempre); el detalle vive en archivos que se leen bajo demanda.
3. **Subagentes con contexto propio**: cada issue se implementa en un contexto limpio; la sesión principal solo recibe un resumen de ≤ 10 líneas.
4. **`Explore` en Haiku**: las búsquedas en el código usan el modelo más barato.
5. **Hook guardia**: bloquea lecturas de `node_modules`, `www`, `.venv`, locks y builds.
6. **`resumen_pruebas.py`**: muestra solo fallas y totales; la salida completa queda en `.logs/`.
7. **`gh` con `--json` y campos mínimos**; `gh_issues.py` crea/cierra todo en una llamada.
8. **`ESTADO.md` + hook SessionStart**: permite `/clear` entre fases sin perder el hilo.
9. **`/compact`** cada ~4 issues si la sesión crece; **`/clear`** entre fases (el estado está en archivos).
10. **Modelo según tarea**: Opus solo en planificación; Haiku en documentación y bitácora.
11. Usa `/context` para ver qué ocupa la ventana y `/cost` (o el uso de tu plan) al final de cada sprint; anótalo en el INFORME si quieres comparar sprints.

## 6. Registro del proceso para el desafío

Automático: cada solicitud (`prompts.jsonl`) y cada archivo editado por Claude (`cambios.jsonl`). Semiautomático: commits sin trailer `Co-Authored-By: Claude` = tus cambios. Manual: `/registrar-correccion`. Consolidado: `python scripts/bitacora.py` → `docs/proceso/BITACORA.md`, que alimenta la sección 9 del README (§17).

## 7. Problemas frecuentes

| Síntoma | Solución |
|---|---|
| Los hooks fallan con «python: command not found» | En Git Bash, `python --version`; si solo existe `py`, cambia `python` por `py` en `.claude/settings.json` |
| Un skill no aparece con `/` | Reinicia la sesión de Claude Code; revisa que `.claude/skills/<nombre>/SKILL.md` exista |
| `gh` pide autenticación | `gh auth login` (HTTPS) y `gh auth status` |
| Bloqueado por guardia al hacer commit | Estás en `main`: `git switch sprint-N-…` |
| `CREATE EXTENSION btree_gist` falla | La instalación de PostgreSQL debe incluir los módulos contrib (el instalador estándar de Windows los incluye) |
| Un hook bloquea algo legítimo | Ajusta el patrón en `.claude/hooks/guardia.py` y registra el cambio |
