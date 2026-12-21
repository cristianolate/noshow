# Issue #24 — [S2-05] Dominio puro: estados R1, liberación R2, orden R3 y ventana R7

## Qué se hizo
- `backend/app/dominio/{estados,liberacion,lista_espera,riesgo}.py` según §8.1, 8.2, 8.3-8.4 y 8.7 (sin BD).

## Pruebas
`tests/unitarias/test_estados.py` (36 combinaciones, 7 válidas), `test_liberacion.py`, `test_orden_lista_espera.py` (CA1, Baja tras Media, desempate, 4 casos de motivo p=1/p>1, nota de riesgo), `test_riesgo_ventana.py` (ventana, bordes 17-09/16-09, umbral, dedup). Resultado: 144 passed (`python scripts/tareas.py test`), cobertura total 93 %; lint limpio. Nota: las pruebas se escribieron junto con el código (no se ejecutó una corrida previa en rojo).

## Decisiones
D73.

## Commits
Ver `git log` (feat(dominio): ..., Refs #24).

Resumen para cierre: Dominio puro de R1, R2, R3 y R7 sin BD, con 144 pruebas en verde (36 combinaciones de estados y los 4 casos de motivo). Las pruebas se escribieron junto con el código.
