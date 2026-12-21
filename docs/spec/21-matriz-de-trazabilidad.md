## 21. Matriz de trazabilidad

| Requisito | Implementación | Prueba |
|---|---|---|
| R1 | `dominio/estados.py`, `servicios/citas.py` | `test_estados.py`, `test_api_transiciones.py`, CA4 |
| R2 | `dominio/liberacion.py`, `servicios/citas.py` | `test_liberacion.py`, `test_cancelacion_cupo.py`, CA3 |
| R3 | `dominio/lista_espera.py`, consulta en `servicios/cupos.py`, `idx_lista_espera_orden` | `test_orden_lista_espera.py`, CA1, `test_lista_5000.py` |
| R4 | consulta de candidatos (`servicios/cupos.py`) | `test_candidatos.py` |
| R5 | `servicios/ofertas.py`, triggers `oferta_inmutable` | `test_flujo_ofertas.py`, `test_inmutabilidad_ofertas.py`, CA2 |
| R6 | constraint `cita_box_sin_solape`, validación en servicios | `test_box.py` |
| R7 | `dominio/riesgo.py`, `servicios/riesgo.py` | `test_riesgo_ventana.py`, CA5 |
| HU1 | `GET /api/agenda`, página Agenda | `test_agenda.py`, demo |
| HU2 | `POST /api/citas/{id}/transiciones` | `test_api_transiciones.py` |
| HU3 | `GET /api/cupos/{id}/candidatos` (motivo) | `test_candidatos.py`, CA1 |
| HU4 | `POST /api/cupos/{id}/ofertas`, `POST /api/ofertas/{id}/respuesta` | `test_flujo_ofertas.py`, CA2 |
| HU5 | `/api/panel/*`, `/api/ofertas`, páginas Panel e Historial | `test_panel.py` |
| S1 | Panel | `test_panel.py` |
| S2 | `/api/recordatorios` | `test_recordatorios.py` |
| S3 | tabla `especialidad` con código N231 + FKs | `test_importacion_real.py` |
| S4 | Sección 16 | verificación manual de URL |
| Entregable pruebas | `tests/` | `make test` |
| Entregable README | `README.md` | revisión |
| `ejemplos_aceptacion.json` | adaptador | `test_ejemplos_json.py` |
| E1 FHIR R4 | `app/fhir/*`, `rutas_fhir.py` | `test_api_fhir.py`, `test_recursos_fhir_validos.py`, `test_fhir_coherencia.py` |
| E2 CL Core | regla 22.6 | `make fhir-validate` |
| E3 NT N°231 en FHIR | `app/fhir/sistemas.py` | `test_mapeos_fhir.py` |
| E4 Auditoría | `evento_auditoria`, `middleware_auditoria.py` | `test_auditoria.py` |
| E5 Privacidad/seguridad | sección 22.8 | `test_auditoria.py`, revisión de checklist 22.8 en README |

---

