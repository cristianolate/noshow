# Evidencia issue #29 (S2-10)

## Qué se hizo
`tests/aceptacion/test_ejemplos_json.py`: adaptadores para CA1–CA5 y `ejemplos_adicionales_con_los_archivos` (CIT-0068 → PAC-022, PAC-014 sin PAC-070; CIT-0088 → PAC-061 sin PAC-060) contra la API, leyendo `data/ejemplos_aceptacion.json`. Sin skips; falla explícito si falta el archivo o hay clave sin adaptador.

## Archivos
`backend/tests/aceptacion/test_ejemplos_json.py`, `docs/DECISIONES.md` (D80).

## Pruebas
Aceptación: 13 passed; suite completa (sin rendimiento): 249 passed. `ruff check` y `ruff format` limpios. No hizo falta cambiar código de la app (las pruebas pasaron a la primera, por lo que no hubo fase roja).

## Decisiones
D80.

Resumen para cierre: Pruebas de `ejemplos_aceptacion.json` (CA1–CA5 y ejemplos CIT-0068 y CIT-0088) sin skips; 13 pasan en aceptación y no hizo falta cambiar la app.
