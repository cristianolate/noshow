## 20. Respuesta preparada: lista de espera de 5.000 personas

(Incluir en el README con los números medidos.)

- La regla de orden **no se aplica en memoria**: se ejecuta en PostgreSQL con el índice parcial `idx_lista_espera_orden (especialidad_codigo, centro_id, prioridad_orden, fecha_ingreso, paciente_id) WHERE estado='activa'`, cuyo orden coincide con el `ORDER BY`. La base recorre el índice ya ordenado y se detiene al juntar `LIMIT` elegibles: costo ≈ O(log n + k), no O(n log n).
- Los filtros de R4 son `NOT EXISTS` apoyados en índices (`idx_cita_paciente_fecha`, `uq_oferta…`, `idx_oferta_paciente_pendiente`), evaluados solo para las filas recorridas.
- Se pagina (`limite=20`) y la UI solo necesita el primero para ofrecer; `total_elegibles` es un `COUNT` sobre el mismo índice.
- El riesgo se calcula en lote con una consulta, sin N+1.
- Riesgos a escala y mitigaciones: muchas personas inelegibles al tope de la lista (con cita a esa hora) obligan a recorrer más filas → aún acotado; concurrencia entre secretarias → `SELECT … FOR UPDATE` del cupo y unique parcial de oferta pendiente; crecimiento del historial de ofertas → índices por fecha y paginación; si la lista llegara a cientos de miles, particionar `lista_espera` por especialidad/centro.
- Evidencia: `make test-perf` (p95 medido y plan `EXPLAIN`).

---

