---
name: issue-implementar
description: Implementa un único issue de GitHub de noshow en un subagente aislado (Sonnet). Úsalo para avanzar issue por issue o para reintentar uno.
argument-hint: "<número de issue>"
model: sonnet
disable-model-invocation: true
context: fork
agent: implementador
background: false
---

Implementa el issue #$ARGUMENTS siguiendo tus instrucciones de agente (prueba primero, commit con `Refs #$ARGUMENTS`, evidencia en `docs/sprints/sprint-N/evidencias/issue-$ARGUMENTS.md`, actualización de `ESTADO.md`).
Determina N desde la etiqueta `sprint-N` del issue.
