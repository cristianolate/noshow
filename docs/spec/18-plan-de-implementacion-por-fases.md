## 18. Plan de implementación por fases

Cada fase termina solo cuando se cumplen sus criterios. Hacer commit al cierre de cada fase.

### Fase 0 — Andamiaje
- Estructura de carpetas (5.2), `pyproject.toml`, `docker-compose.yml`, `Makefile`, `.env.example`, `ruff`.
- FastAPI con `/api/salud`; proyecto Ionic Angular standalone creado con proxy.
- ✅ `make db`, `make api`, `make front` funcionan; `/api/salud` → ok.

### Fase 1 — Verificación de datos y catálogos
- Ejecutar el ⛔ punto de verificación 6.2. Crear `mapeo_columnas.py`, `catalogos_n231.json`.
- ✅ Mapeo completo; centro de cada cita resuelto o pregunta hecha; estructura de `ejemplos_aceptacion.json` documentada en un comentario de `test_ejemplos_json.py`.

### Fase 2 — Esquema e importador
- Migración 0001 (sección 7), modelos ORM, importador (6.5), semilla de usuarios, reloj inicial.
- ✅ `make import` sin errores; `reporte_importacion.json` revisado; `test_importador.py` y `test_inmutabilidad_ofertas.py` y `test_box.py` en verde.

### Fase 3 — Dominio y citas
- `dominio/*`, servicio y rutas de citas, agenda, reloj, usuarios, catálogos, riesgo, manejo de errores, seguridad por cabecera.
- ✅ `test_estados`, `test_liberacion`, `test_riesgo_ventana`, `test_api_transiciones`, `test_cancelacion_cupo`, `test_agenda`, CA3, CA4, CA5 en verde.

### Fase 4 — Cupos y ofertas
- Candidatos, motivo, ofrecer, responder, expirar, historial y export CSV.
- ✅ `test_orden_lista_espera`, `test_candidatos`, `test_flujo_ofertas`, CA1, CA2, `test_ejemplos_json` en verde.

### Fase 5 — Recordatorios y panel
- Servicios y rutas de 12 y 13.
- ✅ `test_recordatorios`, `test_panel` en verde; cobertura ≥ 85 % en dominio/servicios.

### Fase 5 bis — Estándares de salud (sección 22)
- Tabla `evento_auditoria` + middleware; módulo `app/fhir/` (sistemas, mapeos, convertidores, CapabilityStatement, OperationOutcome); rutas `/api/fhir/*` y `/api/auditoria`; comando `exportar-fhir`.
- ✅ Todas las pruebas de 14.4 bis en verde; `make fhir-validate` ejecutado (o documentado por qué no) y resultado anotado en el README.

### Fase 6 — Frontend
- Núcleo, layout, páginas en orden: Seleccionar usuario → Agenda → Cupo → Historial → Recordatorios → Panel.
- ✅ Guion de demo 14.7 completo en `make front`; `npm run build` limpio; pruebas front en verde.

### Fase 7 — Rendimiento y endurecimiento
- `test_lista_5000.py`, revisión de N+1, `make full` funcionando.
- ✅ p95 < 150 ms y EXPLAIN con índice; demo completa en `http://localhost:8080`.

### Fase 8 — Despliegue y README
- Sección 16 y README (17).
- ✅ URL pública HTTPS funcionando con datos importados; README completo.

---

