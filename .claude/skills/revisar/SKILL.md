---
name: revisar
description: Revisión de código del sprint o de un issue (calidad, seguridad, privacidad, apego a la spec) con el subagente revisor, y corrección de hallazgos críticos y altos.
argument-hint: "<número de sprint> [#issue]"
model: sonnet
disable-model-invocation: true
allowed-tools: Read, Agent, Bash(git diff:*), Bash(git log:*), Bash(python scripts/resumen_pruebas.py:*)
---

# Revisión — $ARGUMENTS

1. Determina el alcance: si viene `#issue`, los commits con `Refs #<issue>` (`git log --oneline --grep "#<issue>"`); si no, `git diff main...HEAD`.
2. Lanza el subagente `revisor` indicando el alcance y la salida `docs/sprints/sprint-<n>/REVISION.md` (si existe, agrega una sección nueva con fecha; no sobrescribas).
3. Con el resumen recibido:
   - **Crítico/alto**: corrígelos tú (o con el subagente `implementador` si son varios), con prueba que demuestre la corrección, commit `fix(...): ... (Refs #n)` y marca el hallazgo como «corregido (hash)» en `REVISION.md`.
   - **Medio/bajo**: pregunta al usuario cuáles corregir ahora; el resto queda como «diferido» y pasa al INFORME del sprint.
4. Re-ejecuta las pruebas del área tocada con `python scripts/resumen_pruebas.py -- <cmd>`.
5. Actualiza `ESTADO.md` (fase: verificación). Siguiente paso: `/verificar <n>`.
