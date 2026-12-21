---
name: sprint-planificar
description: Planifica un sprint de noshow con Opus en modo Plan; presenta decisiones e inconsistencias y genera PLAN.md e issues.json. Solo por invocación del usuario.
argument-hint: "<número de sprint: 1|2|3>"
model: opus
disable-model-invocation: true
allowed-tools: Read, Grep, Glob, Bash(git log:*), Bash(git status:*), Bash(git branch:*), Bash(gh issue list:*), Bash(gh pr list:*), AskUserQuestion
---

# Planificar el Sprint $ARGUMENTS

Requisito: la sesión debe estar en **modo Plan** (Shift+Tab hasta «plan mode»). Si no lo está, pide al usuario que lo active y detente.

## 1. Contexto mínimo (no leas de más)
1. `docs/sprints/ESTADO.md`, `docs/sprints/sprint-$ARGUMENTS/ALCANCE.md`, `docs/HALLAZGOS.md`, `docs/DECISIONES.md`, `docs/spec/INDICE.md`.
2. Solo las secciones de `docs/spec/` que el ALCANCE indica. Para secciones largas (§7, §8, §10, §22) lee por rangos o delega búsquedas al subagente `Explore`.
3. Si $ARGUMENTS > 1: `docs/sprints/sprint-<anterior>/INFORME.md` y `REVISION.md` (pendientes heredados).
4. Muestras de datos: encabezado y ≤ 5 filas de cada CSV de `data/` relevante (no los archivos completos salvo que una verificación lo exija; en ese caso usa un script de Python de una línea que imprima solo el resultado).
5. Estado del repo: `git log --oneline -15`, `gh issue list --state all --limit 50 --json number,title,state,milestone`.

## 2. Análisis
- Contrasta alcance ↔ spec ↔ datos ↔ código ya existente. Busca: contradicciones, ambigüedades, criterios no verificables, datos que hacen imposible un caso, dependencias entre issues, supuestos de entorno (Windows/Git Bash, sin Docker local).
- Para cada hallazgo de `docs/HALLAZGOS.md` del sprint: confirma si sigue vigente.

## 3. Preguntas al usuario
Usa AskUserQuestion (máx. 4 preguntas por llamada, cerradas y con opción recomendada primero) para las decisiones abiertas. No preguntes lo que ya resuelve la spec o `DECISIONES.md`.

## 4. Plan (salida de modo Plan)
Presenta el plan con la estructura de `docs/sprints/PLANTILLA_PLAN.md`: objetivo, decisiones tomadas con las respuestas, inconsistencias, issues (clave, título, dependencias, tamaño, secciones de spec, criterios de aceptación), orden, riesgos y DoD. Llama a ExitPlanMode para que el usuario lo apruebe.

## 5. Tras la aprobación (el usuario sale de modo Plan)
1. Escribe `docs/sprints/sprint-$ARGUMENTS/PLAN.md`.
2. Escribe `docs/sprints/sprint-$ARGUMENTS/issues.json` con el formato del docstring de `scripts/gh_issues.py`. El `cuerpo` de cada issue incluye: Contexto, Secciones de spec, Criterios de aceptación (checklist), Pruebas esperadas, Fuera de alcance.
3. Agrega a `docs/DECISIONES.md` las decisiones nuevas (D26 en adelante) y marca en `docs/HALLAZGOS.md` los hallazgos resueltos como `decidido (D-n)`.
4. Actualiza `docs/sprints/ESTADO.md` (fase: issues por crear).
5. Indica al usuario el siguiente paso: `/model sonnet`, modo Auto, `/clear` y `/sprint-issues $ARGUMENTS`.
