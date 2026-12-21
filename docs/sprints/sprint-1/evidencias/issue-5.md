# Evidencia issue #5 (S1-04) — Generador de fixtures desde `data/`

## Qué se hizo
`scripts/generar_fixtures.py` (solo stdlib, UTF-8 sin BOM, LF) lee `data/*.csv` y `data/codigos_n231/` y escribe `frontend/src/app/mock/fixtures.json`. Objetivo `python scripts/tareas.py fixtures`.
Contenido: `usuarios` (3, §10.2), `catalogos` (centros con región/comuna, especialidades usadas, estados, motivos, `fechas_con_agenda`), `tipos_consulta`, `tipos_identificador`, `citas` (153, todas CEN-01 por H2), `lista_espera` (40), `historial_asistencia` (396).

## Archivos
- `scripts/generar_fixtures.py`, `scripts/tareas.py`, `frontend/src/app/mock/fixtures.json`

## Pruebas y resultado
- Dos ejecuciones consecutivas: mismo md5 (determinista). `data/` sin cambios (`git status`).
- Conteos: 153 citas, 40 espera; `fechas_con_agenda` = 2026-12-16/17/18.
- Advertencias H8 impresas (stderr): códigos 18, 30, 48 y 53 difieren del CSV; se usa la glosa oficial.

## Decisiones
- Citas con offset `-03:00` (Santiago, horario de verano) y `fecha_hora_fin` calculada; el riesgo, acciones y cupos los calcula el mock del simulador (issues posteriores).
- `catalogos.especialidades` incluye solo las especialidades usadas en datos (no las ~100 oficiales). Sin número D nuevo.

Resumen para cierre: Generador de fixtures determinista: 153 citas, 40 entradas de espera y fechas con agenda 16 a 18-12. Dos ejecuciones producen el mismo archivo.
