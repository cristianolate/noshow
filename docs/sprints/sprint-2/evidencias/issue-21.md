# Issue #21 — [S2-02] Verificación de datos §6.2, mapeo de columnas y semillas N231

## Qué se hizo
- `mapeo_columnas.py`: único lugar con nombres de columna (agenda, lista_espera, centros, historial y `Código;Valor` de N231) y `mapear_fila`.
- `normalizacion.py` (§6.4): fechas-hora (ISO y `dd-mm-aaaa HH:MM`, localizadas en America/Santiago), fechas, estados de cita (variantes con tilde/guion/espacio), estado de historial (acepta `asistio`, D52), prioridad, IDs recortados.
- `app/semillas/generar_catalogos_n231.py` (solo stdlib; `python -m app.semillas.generar_catalogos_n231` desde `backend/`) genera `catalogos_n231.json` (76 especialidades, 2 tipos de consulta, 7 tipos de identificador, 16 regiones, 346 comunas con `region_codigo`).
- `app/semillas/usuarios.json` (§10.2).

## Resultado de la verificación §6.2 (para el README de S3)
- Centro de las citas: `agenda.csv` no trae columna de centro; el LEEME indica que son de CEN-01 (§6.2(b), D51).
- Estados de agenda: confirmada 62, atendida 39, agendada 38, no_asistio 9, cancelada 5 (todos mapeables). Historial: asistio 308, no_asistio 51, cancelada 37 (`asistio` solo en historial, D52).
- Prioridad: Alta 10, Media 18, Baja 12. tipo_identificador siempre 7. Fechas: `AAAA-MM-DD HH:MM` y `AAAA-MM-DD`.
- No apareció ningún valor ambiguo; no hubo que detenerse.

## Pruebas
`tests/unitarias/test_normalizacion.py` y `test_semillas.py`: todo el backend pasa (`python scripts/tareas.py test`); `lint` sin errores.

## Decisiones
D68 (y D51–D54, D58 aplicadas).

## Commits
Ver `git log` (Refs #21).

Resumen para cierre: Verificación §6.2 sin valores ambiguos, mapeo de columnas único y normalización con semillas N231 (76 especialidades, 346 comunas) generadas desde `data/codigos_n231/`. No hubo que detenerse.
