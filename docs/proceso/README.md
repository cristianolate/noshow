# Registro del proceso de desarrollo con IA

| Archivo | Lo escribe | Contenido |
|---|---|---|
| `prompts.jsonl` | hook `UserPromptSubmit` (automático) | Cada solicitud a Claude Code: fecha, sprint, rama, modo, texto (con secretos enmascarados) |
| `cambios.jsonl` | hook `PostToolUse` (automático) | Cada archivo creado o editado por Claude y qué agente lo hizo |
| `CORRECCIONES.md` | `/registrar-correccion` | Correcciones y cambios hechos por el usuario, con motivo |
| `BITACORA.md` | `python scripts/bitacora.py` (lo llama `/documentar`) | Resumen por sprint, commits del usuario vs. asistidos, solicitudes |

Estos archivos se versionan: son la evidencia para la sección «Uso y validación de la IA» del README.
Los registros no guardan el modelo usado en cada solicitud (Claude Code no lo entrega al hook); la política por fase está en `CLAUDE.md` y en el frontmatter de skills y subagentes.
