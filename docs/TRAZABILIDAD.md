# Matriz de trazabilidad (§21) con enlaces

Cada fila de la matriz de la especificación (`docs/spec/21-matriz-de-trazabilidad.md`) apunta aquí a archivos y pruebas que existen en el repositorio (verificado con `ls` el 22-12-2026). Rutas relativas a la raíz.

Criterios de aceptación CA1–CA5: [`backend/tests/aceptacion/test_criterios_aceptacion.py`](../backend/tests/aceptacion/test_criterios_aceptacion.py).

| Requisito | Implementación | Prueba |
|---|---|---|
| R1 | [`dominio/estados.py`](../backend/app/dominio/estados.py), [`servicios/citas.py`](../backend/app/servicios/citas.py) | [`test_estados.py`](../backend/tests/unitarias/test_estados.py), [`test_api_transiciones.py`](../backend/tests/integracion/test_api_transiciones.py), CA4 |
| R2 | [`dominio/liberacion.py`](../backend/app/dominio/liberacion.py), [`servicios/citas.py`](../backend/app/servicios/citas.py) | [`test_liberacion.py`](../backend/tests/unitarias/test_liberacion.py), [`test_cancelacion_cupo.py`](../backend/tests/integracion/test_cancelacion_cupo.py), CA3 |
| R3 | [`dominio/lista_espera.py`](../backend/app/dominio/lista_espera.py), [`servicios/cupos.py`](../backend/app/servicios/cupos.py), índice `idx_lista_espera_orden` ([migración](../backend/alembic/versions/0001_esquema_inicial.py)) | [`test_orden_lista_espera.py`](../backend/tests/unitarias/test_orden_lista_espera.py), CA1, [`test_lista_5000.py`](../backend/tests/rendimiento/test_lista_5000.py) |
| R4 | [`servicios/cupos.py`](../backend/app/servicios/cupos.py) (candidatos) | [`test_candidatos.py`](../backend/tests/integracion/test_candidatos.py) |
| R5 | [`servicios/ofertas.py`](../backend/app/servicios/ofertas.py), triggers `oferta_inmutable` ([migración](../backend/alembic/versions/0001_esquema_inicial.py)) | [`test_flujo_ofertas.py`](../backend/tests/integracion/test_flujo_ofertas.py), [`test_inmutabilidad_ofertas.py`](../backend/tests/integracion/test_inmutabilidad_ofertas.py), CA2 |
| R6 | restricción `cita_box_sin_solape` ([migración](../backend/alembic/versions/0001_esquema_inicial.py)), validación en [`servicios/citas.py`](../backend/app/servicios/citas.py) | [`test_box.py`](../backend/tests/integracion/test_box.py) |
| R7 | [`dominio/riesgo.py`](../backend/app/dominio/riesgo.py), [`servicios/riesgo.py`](../backend/app/servicios/riesgo.py) | [`test_riesgo_ventana.py`](../backend/tests/unitarias/test_riesgo_ventana.py), CA5 |
| HU1 | `GET /api/agenda` ([`servicios/agenda.py`](../backend/app/servicios/agenda.py)), [página Agenda](../frontend/src/app/agenda) | [`test_agenda.py`](../backend/tests/integracion/test_agenda.py), demo |
| HU2 | `POST /api/citas/{id}/transiciones` ([`rutas_agenda.py`](../backend/app/api/rutas_agenda.py)) | [`test_api_transiciones.py`](../backend/tests/integracion/test_api_transiciones.py) |
| HU3 | `GET /api/cupos/{id}/candidatos` ([`rutas_cupos.py`](../backend/app/api/rutas_cupos.py), motivo) | [`test_candidatos.py`](../backend/tests/integracion/test_candidatos.py), CA1 |
| HU4 | `POST /api/cupos/{id}/ofertas`, `POST /api/ofertas/{id}/respuesta` ([`rutas_cupos.py`](../backend/app/api/rutas_cupos.py)) | [`test_flujo_ofertas.py`](../backend/tests/integracion/test_flujo_ofertas.py), CA2 |
| HU5 | `/api/panel/*`, `/api/ofertas` ([`rutas_panel.py`](../backend/app/api/rutas_panel.py)), páginas [Panel](../frontend/src/app/panel) e [Historial](../frontend/src/app/historial) | [`test_panel.py`](../backend/tests/integracion/test_panel.py), [`test_historial_ofertas.py`](../backend/tests/integracion/test_historial_ofertas.py) |
| S1 | [Panel](../frontend/src/app/panel) | [`test_panel.py`](../backend/tests/integracion/test_panel.py) |
| S2 | `/api/recordatorios` ([`servicios/recordatorios.py`](../backend/app/servicios/recordatorios.py)) | [`test_recordatorios.py`](../backend/tests/integracion/test_recordatorios.py) |
| S3 | tabla `especialidad` con código N231 y FKs ([migración](../backend/alembic/versions/0001_esquema_inicial.py)) | [`test_importacion_real.py`](../backend/tests/integracion/test_importacion_real.py) |
| S4 | [`deploy/DESPLIEGUE.md`](../deploy/DESPLIEGUE.md), [`docker-compose.prod.yml`](../docker-compose.prod.yml) | Verificación manual de la URL pública: [evidencia #58](sprints/sprint-3/evidencias/issue-58.md) |
| Entregable pruebas | [`backend/tests/`](../backend/tests) | `python scripts/tareas.py test` (equivale a `make test`) |
| Entregable README | [`README.md`](../README.md) | Revisión |
| `ejemplos_aceptacion.json` | adaptador de datos de aceptación | [`test_ejemplos_json.py`](../backend/tests/aceptacion/test_ejemplos_json.py) |
| E1 FHIR R4 | [`app/fhir/`](../backend/app/fhir), [`rutas_fhir.py`](../backend/app/api/rutas_fhir.py) | [`test_api_fhir.py`](../backend/tests/fhir/test_api_fhir.py), [`test_recursos_fhir_validos.py`](../backend/tests/fhir/test_recursos_fhir_validos.py), [`test_fhir_coherencia.py`](../backend/tests/fhir/test_fhir_coherencia.py) |
| E2 CL Core | regla 22.6 ([`scripts/fhir_validar.py`](../scripts/fhir_validar.py)) | `python scripts/tareas.py fhir-validate` (equivale a `make fhir-validate`) |
| E3 NT N°231 en FHIR | [`app/fhir/sistemas.py`](../backend/app/fhir/sistemas.py) | [`test_mapeos_fhir.py`](../backend/tests/fhir/test_mapeos_fhir.py) |
| E4 Auditoría | `evento_auditoria`, [`middleware_auditoria.py`](../backend/app/middleware_auditoria.py), [`servicios/auditoria.py`](../backend/app/servicios/auditoria.py) | [`test_auditoria.py`](../backend/tests/integracion/test_auditoria.py) |
| E5 Privacidad/seguridad | sección 22.8, checklist P1–P10 en [README §7 bis](../README.md) | [`test_auditoria.py`](../backend/tests/integracion/test_auditoria.py), [`test_seguridad.py`](../backend/tests/integracion/test_seguridad.py), checklist del README |
