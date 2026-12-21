---
name: sprint-cerrar
description: Cierra los issues del sprint dejando evidencia en cada uno y abre el pull request hacia main (no lo fusiona).
argument-hint: "<número de sprint>"
model: sonnet
disable-model-invocation: true
allowed-tools: Read, Bash(python scripts/gh_issues.py:*), Bash(git status:*), Bash(git push:*), Bash(git log:*), Bash(gh pr create:*), Bash(gh pr view:*), Bash(gh pr list:*)
---

# Cierre del Sprint $ARGUMENTS

1. Verifica la DoD de `docs/sprints/sprint-$ARGUMENTS/PLAN.md`: existen `REVISION.md` (sin críticos/altos abiertos), `VERIFICACION.md` (en verde o con excepción aceptada), `INFORME.md` y una evidencia por issue. Si falta algo, detente y dilo.
2. `git status --short` limpio y `git push`.
3. `python scripts/gh_issues.py cerrar docs/sprints/sprint-$ARGUMENTS/issues.json`
   — comenta en cada issue el contenido de su evidencia (resumen, commits con enlace, pruebas) y lo cierra con razón «completed». Idempotente.
4. Crea el PR (no lo fusiones; lo aprueba y fusiona el usuario):
   `gh pr create --base main --head <rama> --title "Sprint $ARGUMENTS — <nombre>" --body-file <archivo temporal>`
   El cuerpo sigue `.github/pull_request_template.md`: resumen del INFORME, lista `Closes #n` de todos los issues, enlaces a PLAN/REVISION/VERIFICACION/INFORME, cómo probar, decisiones, pendientes.
5. Muestra la URL del PR. Actualiza `ESTADO.md`: sprint cerrado, PR #, próximo paso «el usuario revisa y fusiona; luego `/clear` y `/sprint-planificar <siguiente>` en modo Plan con Opus».
