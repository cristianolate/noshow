---
name: registrar-correccion
description: Registra una corrección o cambio hecho por el usuario sobre el trabajo de Claude (para la bitácora del desafío).
argument-hint: "<descripción breve de la corrección>"
model: haiku
disable-model-invocation: true
allowed-tools: Read, Edit, Bash(git diff --stat:*), Bash(git log:*), Bash(python scripts/bitacora.py:*)
---

Registra la corrección: «$ARGUMENTS».

1. Obtén contexto mínimo: `git diff --stat` (cambios sin commit) y `git log -1 --oneline`; lee `docs/sprints/ESTADO.md` para sprint e issue.
2. Agrega una fila al final de la tabla de `docs/proceso/CORRECCIONES.md`:
   `| AAAA-MM-DD HH:MM | Sprint | Issue | Tipo (corrección de código / cambio de requisito / rechazo de propuesta / ajuste de prompt) | Qué hizo la IA | Qué corrigió el usuario y por qué | Archivos |`
   Si el usuario no explicó algo, deja «—»; no inventes.
3. Responde solo «Corrección registrada.» y la fila agregada.
