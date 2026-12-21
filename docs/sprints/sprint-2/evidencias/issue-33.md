# Evidencia issue #33 (S2-14) — Rendimiento: lista de espera de 5.000 personas

## Qué se hizo
- `app/semillas/rendimiento.py`: siembra reproducible (5.000 entradas activas, 5.000 citas, 1 cupo) y limpieza.
- CLI `sembrar-rendimiento --n 5000` en `app/cli.py`.
- `tests/rendimiento/test_lista_5000.py` (`@pytest.mark.rendimiento`): p95 de 50 llamadas a `GET /api/cupos/{id}/candidatos?limite=20`; `EXPLAIN` de la consulta de elegibles tras `ANALYZE`; orden SQL == `clave_orden` (filtrando a quienes ya tienen cita a la hora del cupo, R4).

## Resultado medido (equipo local, Windows 10, PostgreSQL 15.1)
- p95 = 64,4 ms (mediana 51,1 ms, máx. 74,6 ms) < 150 ms. Para el README §20.
- Plan: `Index Scan using idx_lista_espera_orden on lista_espera`; sin `Seq Scan` sobre `lista_espera` (los Seq Scan restantes son de `oferta`/`cupo`, tablas casi vacías).
- `python scripts/tareas.py test-perf`: 2 passed, 293 deselected. `python scripts/tareas.py test`: 293 passed, 2 deselected (rendimiento excluido). ruff sin errores.

## Commits
- 9e7c34d

## Decisiones
- D88 (agregada a `docs/DECISIONES.md`).

Resumen para cierre: Lista de espera de 5.000 personas con p95 de 64,4 ms en la medición del issue (53,2 ms en la verificación final), sin Seq Scan sobre `lista_espera`.
