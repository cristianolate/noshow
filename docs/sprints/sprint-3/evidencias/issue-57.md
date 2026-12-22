# Evidencia #57 (S3-09): README §17 completo

## Qué se hizo
- `README.md` reordenado en las secciones de §17: 1 Qué es + URL, 2 Cómo ejecutar (local, rendimiento, prod-like/CI), 3 Guion de demo (D26/D27), 4 Reglas R1–R7 → archivo/función → prueba, 5 CA1–CA5 → prueba, 6 Decisiones (+ D108–D118), 7 Qué dejé fuera (+ recortes S3), 7 bis Estándares (tabla 22.1, mapeo 22.4, `curl`, resultado de `fhir-validate`, brechas CL Core, verificación H13, checklist §22.8), 8 5.000 personas con números medidos, 9 Uso y validación de la IA, 10 Datos.
- Se reutilizó el contenido previo (verificación H13 y checklist P1–P10 de #56) y se quitaron los «pendiente de verificar» ya resueltos (versión de Node, puerto D94).

## Pruebas / verificación
- `python scripts/tareas.py test-perf`: 2 passed. Medido: p95 32,5 ms, mediana 22,2 ms, máx. 33,3 ms; plan con `Index Scan using idx_lista_espera_orden`.
- `curl` a `/api/fhir/metadata` (fhirVersion 4.0.1, 11 recursos), `Appointment?date=2026-12-16` (total 51), `Slot?status=free` y `AuditEvent` (jefa 200, secretaria 403) contra https://34-122-210-49.sslip.io.
- Rutas de archivos y pruebas citadas verificadas con `ls`/`grep`. No hay prueba automática (el issue pide revisión del usuario).

## Decisiones
D119.

## Pendiente
- `docs/proceso/BITACORA.md` no incluye aún el Sprint 3 (se regenera en `/documentar`).
- Los comandos de `demo`, `lint`, `test` del README no se re-ejecutaron en esta sesión (solo `test-perf` y los `curl`).

Resumen para cierre: README reordenado según §17, con datos medidos (p95 de 32,5 ms) y curl a /api/fhir/* contra la URL pública. Queda pendiente la revisión del usuario.
