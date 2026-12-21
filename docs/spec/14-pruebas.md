## 14. Pruebas

### 14.1 Infraestructura

- Las pruebas de backend corren contra **PostgreSQL real** (base `noshow_test` en el mismo contenedor de desarrollo; nunca SQLite, porque R5/R6 dependen de triggers y constraints de PostgreSQL).
- `conftest.py`: crea la BD de prueba si no existe, aplica `alembic upgrade head` una vez por sesión; cada prueba corre dentro de una transacción con SAVEPOINT y rollback al final; fixtures `reloj_fijo(ahora)`, `cliente(usuario_id)`, fábricas `crear_centro`, `crear_cita`, `crear_entrada_lista`, `crear_historial`.
- Comando: `make test` (= `pytest -m "not rendimiento" --cov=app`). Cobertura mínima: **85 %** en `app/dominio` y `app/servicios`.

### 14.2 Unitarias (`tests/unit`)

| Archivo | Casos mínimos |
|---|---|
| `test_estados.py` | Parametrizado sobre **las 36 combinaciones** origen×destino: válidas exactamente las 7 de `TRANSICIONES`; resto lanza `TRANSICION_INVALIDA`. `acciones_permitidas` por estado. |
| `test_liberacion.py` | 60 min exactos → libera; 59 min 59 s → no; 30 min → no (CA3); cancelación tras la hora → no; `no_asistio` → `NO_ASISTIO_NO_LIBERA`; destino `confirmada` → no aplica. |
| `test_orden_lista_espera.py` | Datos de CA1 → orden PAC-022, PAC-014, PAC-031; Baja después de Media aunque sea más antigua; desempate por `paciente_id`; generación del texto `motivo` para los 3 casos de comparación. |
| `test_riesgo_ventana.py` | Ventana de 2026-12-16 = [2026-09-17, 2026-12-16]; evento el 2026-09-17 cuenta, el 2026-09-16 no; 1 evento → sin riesgo; 2 → riesgo; duplicado mismo día (historial + cita) cuenta 1. |

### 14.3 Integración (`tests/integracion`)

| Archivo | Casos mínimos |
|---|---|
| `test_api_transiciones.py` | Flujo completo agendada→confirmada→llego→atendida vía API con historial (4 filas); cada transición inválida devuelve 409 con formato de error; `agendada→llego` → 409; jefa → 403. |
| `test_cancelacion_cupo.py` | Cancelar a ≥ 60 min crea cupo `disponible` con datos copiados; a 30 min no crea cupo y `motivo_no_liberado='MENOS_DE_60_MIN'`; `no_asistio` no crea cupo. |
| `test_candidatos.py` | R4: excluye otra especialidad, otro centro, `asignada`, paciente con cita solapada (en cualquier centro), ya ofrecido en el cupo, oferta pendiente en cupo simultáneo; no excluye cita adyacente (termina justo a la hora de inicio). |
| `test_flujo_ofertas.py` | Ofrecer → pendiente; segunda oferta con pendiente → 409; rechaza → siguiente automática; no_contesta → siguiente; último rechaza → `sin_candidatos`; acepta → cita `REC-000001` confirmada, lista `asignada`, cupo `recuperado`; responder dos veces → 409 `OFERTA_YA_RESPONDIDA`; ofrecer con `ahora >= fecha_hora` → expira y 409 `CUPO_NO_DISPONIBLE`/`CUPO_VENCIDO`. |
| `test_inmutabilidad_ofertas.py` | `DELETE FROM oferta` → excepción; `UPDATE` de respuesta ya respondida → excepción; `UPDATE` de `motivo` → excepción; `TRUNCATE` → excepción; no existe ruta DELETE (`/api/ofertas/{id}` DELETE → 405). |
| `test_box.py` | Insertar cita solapada en mismo box/centro → `BOX_OCUPADO`; adyacente → OK; mismo box en otro centro → OK; solapada con una cita `cancelada` → OK. |
| `test_agenda.py` | Agrupación por profesional y por box; orden; `acciones_permitidas`; riesgo calculado en lote (verificar número de consultas ≤ 5 por request con un contador de eventos SQLAlchemy). |
| `test_recordatorios.py` | Orden por riesgo; solo `agendada`; `confirma` transiciona a `confirmada`. |
| `test_panel.py` | Escenario armado a mano con valores esperados exactos para todos los KPIs de la sección 12; secretaria → 403. |
| `test_importador.py` | Con CSV mínimos de prueba en `tests/datos/`: conteos, normalización de estados y fechas, rechazo de especialidad inexistente, rechazo de solape de box, cancelada importada sin cupo, reporte JSON. |
| `test_importacion_real.py` | Importa `data/` real (`--reset`): sin excepciones; todas las especialidades existen en catálogo N231; reporte generado. Marcar `@pytest.mark.datos_reales` (se omite solo si `data/agenda.csv` no existe). |

### 14.4 Aceptación (`tests/aceptacion`)

`test_criterios_aceptacion.py` — un test por criterio, con escenario explícito (años 2026):

| Test | Escenario | Verificación |
|---|---|---|
| `test_ca1` | Cupo Cardiología liberado (código N231 de Cardiología del catálogo); lista: PAC-014 (Alta, 2026-12-01), PAC-022 (Alta, 2026-11-28), PAC-031 (Media, 2026-11-20), mismo centro | `GET candidatos` → `candidatos[0].paciente_id == "PAC-022"`, luego PAC-014, PAC-031 |
| `test_ca2` | CA1 + ofrecer a PAC-022 + respuesta `rechaza` | `siguiente_oferta.paciente_id == "PAC-014"`; `GET /cupos/{id}` → 2 ofertas: (1, PAC-022, rechaza), (2, PAC-014, pendiente) |
| `test_ca3` | Cita 10:00, reloj 09:30, cancelar | `cupo_liberado == false`; no existe fila `cupo` para esa cita; no hay forma de ofrecer (no hay `cupo_id`) |
| `test_ca4` | Cita en `atendida`, transición a `no_asistio` | 409 `TRANSICION_INVALIDA`; estado sigue `atendida`; sin fila nueva en historial |
| `test_ca5` | PAC-052 con `no_asistio` en historial el 2026-10-05 y el 2026-11-20; cita de PAC-052 el 2026-12-16; reloj 2026-12-16 | `GET /agenda?fecha=2026-12-16` → la cita de PAC-052 tiene `riesgo_inasistencia.en_riesgo == true` |

`test_ejemplos_json.py` — carga `data/ejemplos_aceptacion.json` y ejecuta **cada** caso del archivo contra la API con un adaptador escrito tras inspeccionar su estructura (Fase 1). Reglas: ningún caso puede omitirse ni marcarse `skip`; si un caso no se puede mapear, el test falla con mensaje explícito y se pregunta al usuario. Si el archivo no existe, el test falla.

### 14.4 bis FHIR y auditoría (`tests/fhir`, `tests/integracion`)

| Archivo | Casos mínimos |
|---|---|
| `test_mapeos_fhir.py` | Parametrizado: cada uno de los 6 estados de cita → `Appointment.status` y `participant.status` de la tabla 22.4.2; cada estado de cupo → `Slot.status`; cada respuesta de oferta → `Task.status` + `businessStatus`; prioridad → `ServiceRequest.priority` + extensión. Una tabla de mapeo incompleta (estado interno sin entrada) hace fallar el test. |
| `test_recursos_fhir_validos.py` | Para cada tipo de recurso de 22.4 generado desde datos de prueba: `parse_obj` con `fhir.resources.R4B` sin errores; `resourceType` correcto; invariantes de Appointment (`start` y `end` presentes salvo `cancelled`; `cancelationReason` solo si `cancelled`). |
| `test_api_fhir.py` | `GET /api/fhir/metadata` → CapabilityStatement con `fhirVersion "4.0.1"` y los recursos/búsquedas de 22.5; búsquedas devuelven `Bundle` tipo `searchset` con `total` y `fullUrl`; `Content-Type: application/fhir+json`; recurso inexistente → 404 con `OperationOutcome`; parámetro no soportado → 400 con `OperationOutcome`; POST/PUT/DELETE → 405 con `OperationOutcome`; secretaria en `/AuditEvent` → 403. |
| `test_fhir_coherencia.py` | Tras el flujo de CA2 + aceptación: el `Slot` está `busy`, existen 3 `Task` (rejected, completed…) enlazadas al `Slot`, la nueva `Appointment` referencia `slot` y `basedOn`; la cita de PAC-052 en `/api/fhir/Appointment?date=2026-12-16` coincide con `/api/agenda`. |
| `test_auditoria.py` | Cada request a `/api/*` (salvo exclusiones de 22.7) crea exactamente 1 evento; la transición de CA4 rechazada genera evento con `resultado=4`; el evento de agenda lista los `Patient` expuestos; la `ruta` no contiene query string; `UPDATE`/`DELETE`/`TRUNCATE` sobre `evento_auditoria` fallan; `registrado_en` usa hora real aunque el reloj esté simulado. |

`make fhir-validate` (opcional, requiere Java 17): descarga el validador oficial de HL7 (`validator_cli.jar`), exporta con `python -m app.cli exportar-fhir --dir build/fhir` un recurso de cada tipo y los valida contra FHIR 4.0.1. Resultado documentado en el README.

### 14.5 Rendimiento (`tests/rendimiento`, `pytest -m rendimiento`)

`test_lista_5000.py`:
- Sembrar 5.000 entradas activas en una especialidad/centro (prioridades y fechas aleatorias con semilla fija), 5.000 citas distribuidas, y 1 cupo.
- Ejecutar `GET /api/cupos/{id}/candidatos?limite=20` 50 veces: **p95 < 150 ms** en local.
- Ejecutar `EXPLAIN` de la consulta de candidatos y afirmar que usa `idx_lista_espera_orden` (Index Scan) y no `Seq Scan` sobre `lista_espera`. (Ejecutar `ANALYZE` antes.)
- Verificar con datos aleatorios que el orden SQL == `sorted(key=clave_orden)`.

### 14.6 Frontend

- Pruebas unitarias mínimas con el runner del CLI: `estado-chip` (etiqueta y color por estado), función que mapea `acciones_permitidas` a botones (no dibuja acciones no permitidas), `usuario.interceptor` (añade cabecera).
- `npm run build` sin errores y sin warnings de presupuesto en modo producción.

### 14.7 Prueba manual guiada (documentar en README como «Guion de demo»)

1. Elegir «Carolina Muñoz». 2. Agenda 16-12, reloj 08:00. 3. Cancelar una cita de Cardiología de las 10:00 → cupo liberado. 4. Abrir cupo → candidatos con motivo. 5. Ofrecer → Rechazó → pasa al siguiente → Aceptó → cita REC creada y visible en agenda. 6. Cambiar reloj a 09:31 y cancelar otra de 10:00 → no libera. 7. Intentar marcar una atendida como no asistió (botón no aparece; por API → 409). 8. Ver PAC-052 con marca de riesgo. 9. Recordatorios del 17-12. 10. Cambiar a «Patricia Rojas» → panel.

---

