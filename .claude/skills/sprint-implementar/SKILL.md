---
name: sprint-implementar
description: Implementa todos los issues abiertos del sprint en orden de dependencias, delegando cada uno al subagente implementador (Sonnet) para mantener corto el contexto principal.
argument-hint: "<número de sprint> [desde-clave]"
model: sonnet
disable-model-invocation: true
allowed-tools: Read, Bash(python scripts/gh_issues.py:*), Bash(git branch:*), Bash(git status:*), Bash(git log:*), Agent
---

# Implementar el Sprint $ARGUMENTS

1. Verifica rama del sprint (`git branch --show-current`) y árbol limpio (`git status --short`).
2. `python scripts/gh_issues.py pendientes docs/sprints/sprint-<n>/issues.json` → lista ordenada por dependencias (clave, número, título). Si se dio `desde-clave`, empieza ahí.
3. Para cada issue, **en secuencia** (no en paralelo: comparten rama y archivos):
   - Lanza el subagente `implementador` con el prompt: «Implementa el issue #<numero> del sprint <n>. Rama <rama>.» y espera su resultado.
   - Si devuelve una pregunta (⛔ o contradicción): detente y muéstrala al usuario tal cual. No sigas con issues que dependan de él.
   - Si devuelve éxito: anota una línea en tu resumen y continúa.
4. Cada 4 issues, o si el contexto supera ~50 %, sugiere al usuario `/compact` antes de seguir (el estado vive en `ESTADO.md` y en las evidencias).
5. Al final: tabla `| Clave | # | Resultado | Commits |` y siguiente paso: `/revisar <n>`.

No cierres issues aquí: se cierran en `/sprint-cerrar` tras revisión y verificación.
