---
name: documentar
description: Documenta lo realizado en el sprint con Haiku - informe del sprint, bitácora del proceso de IA, decisiones y secciones del README.
argument-hint: "<número de sprint>"
model: haiku
disable-model-invocation: true
context: fork
agent: documentador
background: false
---

# Documentar el Sprint $ARGUMENTS

Fuentes (no inventes nada fuera de ellas): `docs/sprints/sprint-$ARGUMENTS/{PLAN.md,REVISION.md,VERIFICACION.md,issues.json,evidencias/*}`, `docs/DECISIONES.md`, `docs/proceso/CORRECCIONES.md`, `git log main..HEAD --oneline`.

1. Ejecuta `python scripts/bitacora.py` (regenera `docs/proceso/BITACORA.md` desde prompts.jsonl, cambios.jsonl y git log).
2. Escribe `docs/sprints/sprint-$ARGUMENTS/INFORME.md`:
   - Resumen (5 líneas) · Issues (tabla: clave, #, título, estado, evidencia) · Decisiones tomadas · Hallazgos de revisión (corregidos / diferidos) · Resultados de verificación (números) · Uso de IA en el sprint (solicitudes, modelos por fase, correcciones del usuario, errores de la IA detectados) · Pendientes para el siguiente sprint.
3. Actualiza `README.md` solo en las secciones que este sprint afecta (§17 de la spec): «Cómo ejecutar» (comandos de Git Bash), «Decisiones», «Qué dejé fuera», «Uso y validación de la IA». En Sprint 3 completa todas las secciones.
4. Escribe en cada `docs/sprints/sprint-$ARGUMENTS/evidencias/issue-<n>.md` una línea final «Resumen para cierre:» de 1–2 frases (la usa `/sprint-cerrar` como comentario del issue).
5. Actualiza `ESTADO.md` (fase: cierre). Haz commit `docs(sprint-$ARGUMENTS): informe y bitácora` con trailer de Claude.
