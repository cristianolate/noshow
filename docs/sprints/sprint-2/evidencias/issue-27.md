# Evidencia issue #27 (S2-08)

## Qué se hizo
Cupos, candidatos R4 y flujo de ofertas R5: `GET /api/cupos`, `GET /api/cupos/{id}` (con ofertas, pendiente y cita recuperada), `GET /api/cupos/{id}/candidatos` (elegibles, `total_elegibles`, `excluidos` con motivo, riesgo en lote, motivo determinista), `POST /api/cupos/{id}/ofertas` (201 / 200 `oferta: null` / 409), `POST /api/ofertas/{id}/respuesta` (rechaza y no_contesta crean la siguiente en la misma transacción; acepta revalida R4(4) y R6, crea `REC-{nextval:06d}` confirmada con historial `NULL → confirmada`, entrada `asignada`, cupo `recuperado`) y `GET /api/ofertas/{id}` (permite el 405 de DELETE/PUT/PATCH). `expirar_vencidos` se invoca en los GET de cupos, ofrecer y responder.

## Archivos
`backend/app/servicios/{cupos,ofertas}.py`, `backend/app/api/rutas_cupos.py`, `backend/app/main.py`; pruebas `tests/integracion/{test_candidatos,test_flujo_ofertas,test_inmutabilidad_ofertas}.py`, `tests/aceptacion/test_criterios_aceptacion.py` (`test_ca1`, `test_ca2`), fixtures `crear_cupo` y `reiniciar_secuencia_rec` en `tests/conftest.py`.

## Pruebas
`python scripts/tareas.py test`: 234 passed (cobertura total 94 %). `ruff check` y `ruff format --check` limpios. Incluye la prueba de propiedad (80 entradas aleatorias, semilla fija: el orden SQL coincide con `sorted(key=clave_orden)`). Nota: `ALTER SEQUENCE ... RESTART` dentro de la transacción de la prueba permite afirmar `REC-000001` (la secuencia no se revierte con el rollback).

## Decisiones
D76, D77, D78 (en `docs/DECISIONES.md`).

## Para S2-09
Declarar `GET /api/ofertas` y `/api/ofertas/export.csv` sin chocar con `/api/ofertas/{oferta_id:int}` (el convertidor `int` ya lo evita).

Resumen para cierre: Cupos, candidatos R4, ofertas y respuestas R5 con `REC-` y prueba de propiedad del orden; 234 pruebas en verde y cobertura total 94  0.000000e+00n esa corrida.
