---
name: verificar
description: Ejecuta pruebas, lint, build, criterios de aceptación y verificaciones de contrato del sprint mediante el subagente verificador.
argument-hint: "<número de sprint>"
model: sonnet
disable-model-invocation: true
allowed-tools: Read, Agent
---

# Verificación del Sprint $ARGUMENTS

1. Lanza el subagente `verificador` con: «Verifica el sprint $ARGUMENTS según `docs/sprints/sprint-$ARGUMENTS/PLAN.md` (sección DoD) y escribe `docs/sprints/sprint-$ARGUMENTS/VERIFICACION.md`.»
2. Si hay fallas: muestra la lista al usuario y propone, por cada una, volver a `/issue-implementar <n>` o corregir directamente. No avances a documentación con fallas abiertas salvo que el usuario lo acepte explícitamente (queda registrado en VERIFICACION.md).
3. Si todo está en verde: actualiza `ESTADO.md` (fase: documentación). Siguiente paso: `/documentar $ARGUMENTS` (ya corre con Haiku; no hace falta cambiar de modelo).
