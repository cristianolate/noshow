---
name: sprint-issues
description: Crea en GitHub la milestone, etiquetas, issues y la rama del sprint a partir de docs/sprints/sprint-N/issues.json.
argument-hint: "<número de sprint>"
model: sonnet
disable-model-invocation: true
allowed-tools: Read, Bash(python scripts/gh_issues.py:*), Bash(gh auth status:*), Bash(git checkout:*), Bash(git switch:*), Bash(git pull:*), Bash(git push:*), Bash(git branch:*), Bash(git add:*), Bash(git commit:*), Bash(git status:*)
---

# Crear issues del Sprint $ARGUMENTS

1. `gh auth status` (si falla, pide al usuario `gh auth login` y detente).
2. Lee `rama` desde `docs/sprints/sprint-$ARGUMENTS/issues.json` (solo esa clave; no imprimas el archivo entero).
3. Rama: `git switch main && git pull`, luego `git switch -c <rama>` (o `git switch <rama>` si existe).
4. `python scripts/gh_issues.py crear docs/sprints/sprint-$ARGUMENTS/issues.json`
   — es idempotente: crea etiquetas y milestone si faltan, no duplica issues (busca por clave en el título) y escribe el `numero` de cada issue en el JSON.
5. Commit del plan y del JSON con números: `docs(sprint-$ARGUMENTS): plan e issues del sprint` + trailer `Co-Authored-By: Claude <noreply@anthropic.com>`; `git push -u origin <rama>`.
6. Actualiza `docs/sprints/ESTADO.md` (fase: implementación; issues 0/N) y muestra la tabla que imprime el script.
7. Siguiente paso sugerido: `/clear` y `/sprint-implementar $ARGUMENTS`.
