# noshow — instrucciones para Claude Code

App web para la agenda ambulatoria y la recuperación de cupos liberados («No-show: cupos que no se pierden»).
Repositorio: https://github.com/cristianolate/noshow · Datos 100 % ficticios · Fecha de referencia 16-12-2026 · Zona horaria America/Santiago.

## Fuente de verdad (lee solo lo necesario)
- `ESPECIFICACION.md` es la fuente de verdad. **No la leas completa**: usa `docs/spec/INDICE.md` y abre solo las secciones (`docs/spec/NN-*.md`) que pide el issue.
- `docs/HALLAZGOS.md`: inconsistencias y decisiones ya detectadas. Revísalo antes de decidir algo que la spec no aclare.
- `docs/DECISIONES.md`: decisiones tomadas (D1–D25 de la spec + K-n del kit + las nuevas). Toda decisión nueva se agrega aquí con su número.
- `docs/sprints/ESTADO.md`: sprint, fase e issue en curso. Actualízalo al cambiar de fase o de issue.
- Datos en `data/` (NO modificar). Listas oficiales completas NT N°231 en `data/codigos_n231/`.

## Restricciones del entorno (obligatorias)
- Equipo del desarrollador: **Windows 10, Git Bash, sin WSL y sin Docker local**. PostgreSQL instalado localmente.
- Todo comando debe funcionar en Git Bash. No uses `make` como único camino: cada objetivo del Makefile debe tener un equivalente en `scripts/tareas.py` (`python scripts/tareas.py <objetivo>`).
- Python: usa `python` (no `python3`). Rutas con `/`. Archivos de texto en UTF-8 sin BOM (salvo el CSV exportado, que la spec pide con BOM), fin de línea LF.
- Docker/Docker Compose solo en la VM de producción (Sprint 3).

## Stack (no cambiar sin decisión registrada)
Backend: Python 3.11, FastAPI, SQLAlchemy 2.0 síncrono, psycopg 3, Alembic, Pydantic v2, Typer, pytest, ruff.
BD: PostgreSQL 15+ con `btree_gist`. Frontend: Angular standalone + Ionic 8, ng2-charts, **Driver.js** (tour guiado). Producción: GCP e2-micro + Docker Compose + Caddy.

## Flujo de trabajo (GitHub Flow)
- `main` siempre desplegable y protegida: **nunca** hagas commit, push ni merge directo a `main`. El usuario aprueba y fusiona los PR.
- Una rama por sprint: `sprint-1-frontend`, `sprint-2-backend`, `sprint-3-docs-deploy`. Commits pequeños, uno o más por issue.
- Mensajes de commit: Conventional Commits en español + referencia al issue + trailer de coautoría:
  `feat(agenda): agrupa citas por box (Refs #12)` … `Co-Authored-By: Claude <noreply@anthropic.com>`
  (el trailer permite distinguir en la bitácora los commits del usuario, que son sus correcciones).
- Ciclo por sprint: `/sprint-planificar` → `/sprint-issues` → `/sprint-implementar` (o `/issue-implementar` uno a uno) → `/revisar` → `/verificar` → `/documentar` → `/sprint-cerrar`.

## Política de modelos
| Tarea | Modelo | Modo |
|---|---|---|
| Planificación | Opus | Plan |
| Implementación, revisión, pruebas, verificación | Sonnet | Auto |
| Documentación y bitácora | Haiku | Auto |
Los skills y subagentes de `.claude/` ya fijan el modelo; el modo de la sesión principal lo elige el usuario (Shift+Tab).

## Reglas de implementación
- Reglas R1–R7 solo en `app/dominio/` y `app/servicios/`; restricciones críticas también en BD (spec §5.1).
- Prueba primero: escribe o ajusta la prueba del criterio del issue, verifica que falla, implementa, verifica que pasa.
- Si algo no está especificado: elige la opción más simple que no contradiga la spec y regístrala en `docs/DECISIONES.md`.
- **⛔ Detente y pregunta** solo en los puntos de verificación de la spec (§6.2) o si una decisión contradice `docs/HALLAZGOS.md`.
- Nunca escribas datos clínicos, secretos ni contraseñas en código, logs ni commits. `.env*` reales nunca se versionan.
- Textos de UI en español de Chile; identificadores de dominio en español.

## Uso eficiente de tokens
- No leas: `node_modules/`, `.venv/`, `frontend/www/`, `dist/`, `*.lock`, `package-lock.json`, `htmlcov/`, `.angular/`. (También bloqueado por hook.)
- Para ubicar código usa Grep/Glob o el subagente `Explore` (corre en Haiku); no abras archivos enteros si basta un rango.
- Ejecuta pruebas con `python scripts/resumen_pruebas.py -- <comando>` (muestra solo fallas y totales).
- Con `gh` pide solo los campos necesarios: `gh issue view N --json title,body`.
- Al terminar cada issue, deja el estado en `docs/sprints/ESTADO.md`; el usuario hará `/clear` y la siguiente sesión retoma desde ahí.
- Respuestas breves: informa resultado, archivos tocados y pendientes; no repitas código que ya escribiste.

## Registro del proceso (para el README «Uso y validación de la IA»)
- Hooks registran automáticamente cada solicitud (`docs/proceso/prompts.jsonl`) y cada archivo editado por Claude (`docs/proceso/cambios.jsonl`).
- Las correcciones del usuario se registran con `/registrar-correccion` y se detectan en commits sin trailer de Claude.
- `python scripts/bitacora.py` genera `docs/proceso/BITACORA.md` (lo invoca `/documentar`).
