# Issue #35 (S2-16): cobertura >= 85 % y revisión de N+1

## Qué se hizo
- Medición de cobertura con `python scripts/tareas.py test` (296 pruebas pasan; total `app` 93 %).
- Umbral `--fail-under=85` para `app/dominio` y `app/servicios` agregado a `tareas.py test` (D91).
- Prueba `tests/integracion/test_consultas_n1.py`: 6 endpoints (agenda, candidatos, recordatorios, panel, historial de ofertas, `GET /api/fhir/Appointment`); cuenta consultas con 3 y con 15 filas, exige igualdad y un tope por endpoint.

## Cobertura (informe)
- `app/dominio`: 100 % (estados, liberacion, lista_espera, riesgo).
- `app/servicios`: agenda 100, auditoria 89, citas 91, cupos 99, historial_ofertas 99, ofertas 94, panel 100, recordatorios 100, riesgo 100.
- Dominio + servicios combinados: 686 sentencias, 18 sin cubrir, 97 %.

## Resultado N+1
Sin N+1: el conteo es idéntico con 3 y 15 filas en los 6 endpoints. Topes: 8 / 15 / 10 / 15 / 16 / 12. No hay hallazgos que corregir.

## Archivos
`backend/tests/integracion/test_consultas_n1.py`, `scripts/tareas.py`, `docs/DECISIONES.md`, `docs/sprints/ESTADO.md`.

Resumen para cierre: Cobertura de dominio y servicios por encima del 85 % (97 % en la medición del issue) y prueba de N+1 en 6 endpoints sin hallazgos; el umbral corre en `tareas.py test` (D91).
