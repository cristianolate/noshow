# Hallazgos preliminares: especificación vs. datos de prueba

Análisis hecho al preparar el kit (21-12-2026), contrastando `ESPECIFICACION.md` con los archivos de `data/`.
Cada hallazgo trae una **propuesta**. En la planificación del sprint que corresponde, el usuario confirma o cambia la decisión y esta pasa a `docs/DECISIONES.md`.
Estado: `abierto` → `decidido (D-n)`.

## Bloqueantes de la spec (⛔ puntos de verificación §6.2)

| # | Hallazgo | Evidencia | Propuesta | Sprint | Estado |
|---|---|---|---|---|---|
| H1 | **Hora de referencia contradictoria.** LEEME fija «16-12-2026 12:00 (las citas anteriores ya ocurrieron)», pero la spec pone `RELOJ_INICIAL = 08:00`. A las 08:00 las 48 citas del 16-12 entre 09:00 y 11:30 ya estarían en `atendida`/`no_asistio`, en el futuro. | `LEEME.txt` línea 2; spec §9 | `RELOJ_INICIAL=2026-12-16T12:00:00-03:00` | S1 (mock) y S2 | decidido (D26) |
| H2 | **Centro de cada cita.** `agenda.csv` no tiene columna de centro. | LEEME: «agenda.csv: citas … de un centro médico ficticio (CEN-01)» | Regla §6.2(b): todas las citas son de `CEN-01`, citando el LEEME. No requiere preguntar. | S2 | decidido (D51) |
| H3 | **Valor `asistio` en el historial** no está en la tabla de normalización §6.4 (la spec obliga a detenerse). | `historial_asistencia.csv`: 308 `asistio`, 51 `no_asistio`, 37 `cancelada` | Aceptar `asistio` como estado final válido **solo** del historial (no es estado de cita). | S2 | decidido (D52) |

## Inconsistencias que afectan pruebas o demo

| # | Hallazgo | Evidencia | Propuesta | Sprint |
|---|---|---|---|---|
| H4 | **Guion de demo §14.7 imposible**: pide cancelar una Cardiología de las 10:00 del 16-12, pero CIT-0017 y CIT-0018 están `atendida`. | `agenda.csv` | Usar el 17-12: cancelar **CIT-0068** (10:00, PROF-01, confirmada) con reloj 16-12 12:00 → libera; candidatos PAC-022, PAC-014. Paso 6: reloj 17-12 09:31 y cancelar **CIT-0069** (10:00, PROF-02) → no libera. | S1 y S3 — **decidido (D27)** |
| H5 | **`test_fhir_coherencia` espera 3 `Task`** tras CA2 + aceptación, pero ese flujo produce 2 ofertas (PAC-022 rechaza, PAC-014 acepta). | spec §14.4 bis vs. §14.4 | Esperar 2 `Task` (rejected, completed). | S2 — **decidido (D56)** |
| H6 | **`CUPO_VENCIDO` inalcanzable**: `expirar_vencidos()` corre antes de ofrecer, así que el cupo ya está `expirado` y responde `CUPO_NO_DISPONIBLE`. | spec §8.5 y §10.8 | Responder `CUPO_VENCIDO` cuando el cupo pasó a `expirado` **en esa misma llamada**; `CUPO_NO_DISPONIBLE` si ya lo estaba. | S2 — **decidido (D57)** |
| H7 | **Panel: `cancelaciones_tardias` engañoso.** Las 5 canceladas importadas (CIT-0052, 0092, 0097, 0146, 0148) no generan cupo (D13), así que se contarían como «tardías» sin saber cuándo se cancelaron. | spec §12 | Excluir las citas importadas sin `cancelada_en` de `cancelaciones_tardias` y mostrarlas aparte como `cancelaciones_sin_registro`. | S2 (y UI en S1) — **decidido (D55)** |
| H8 | **Glosas de especialidad del CSV ≠ catálogo oficial** (códigos sí coinciden): «Traumatología» (53 = Traumatología y Ortopedia), «Gastroenterología» (18 = … Adulto), «Medicina interna», **«Salud mental» (48 = Psiquiatría Adulto)**. | `agenda.csv`, `lista_espera.csv` vs. `codigos_n231/` | Usar siempre la glosa oficial por código; el importador reporta la diferencia como **advertencia** (no rechazo). Confirmar que «Salud mental» = Psiquiatría Adulto es aceptable. | S2 — **decidido (D53)** |
| H9 | **Duplicado exacto** en historial: `PAC-206, 2026-11-02, asistio` dos veces. | `historial_asistencia.csv` | Insertar una vez y reportar como duplicado (no afecta R7). | S2 — **decidido (D54): se insertan todas las filas (no se deduplica)** |
| H10 | **CEN-02 sin agenda.** Solo existe agenda de CEN-01; Javiera Soto (secretaria CEN-02) verá agenda vacía; PAC-070 y PAC-018 nunca serán elegibles. | `agenda.csv`, `lista_espera.csv` | Mantener (demuestra el filtro por centro, R4.3). UI con estado vacío explicativo. | S1 — **decidido (D31)** |

## Diferencias de nombres de columnas (para `mapeo_columnas.py`)

| Archivo | Columnas reales | Nota |
|---|---|---|
| agenda.csv | `cita_id,fecha_hora,duracion_min,profesional_id,box,especialidad,especialidad_codigo,tipo_consulta_codigo,paciente_id,tipo_identificador,estado` | `tipo_identificador` es el código (7); `fecha_hora` = `AAAA-MM-DD HH:MM` sin offset |
| lista_espera.csv | `paciente_id,tipo_identificador,especialidad,especialidad_codigo,prioridad,fecha_ingreso,centro_id` | trae `tipo_identificador` (la spec no lo menciona): usarlo para poblar `paciente` |
| centros.csv | `centro_id,nombre,codigo_deis,region_codigo,comuna_codigo` | — |
| historial_asistencia.csv | `paciente_id,fecha,estado_final` | — |
| codigos_n231/*.csv | `Código;Valor`, UTF-8 con BOM, separador `;` | Usar estas listas completas como semilla (más fiable que parsear las tablas de `CODIGOS_N231.md`). Comuna: `region_codigo` = primeros dígitos del código (código sin los 3 últimos). |

## Del entorno y del plan de trabajo

| # | Hallazgo | Propuesta |
|---|---|---|
| H11 | La spec asume Docker Compose y `make` en local; el desarrollador trabaja en Windows 10 sin Docker ni WSL, con PostgreSQL local y Git Bash (sin `make`). | `scripts/tareas.py` como ejecutor multiplataforma; Makefile solo como atajo opcional. Verificar versión de PostgreSQL local (≥ 15) y que `btree_gist` esté disponible (`CREATE EXTENSION`). Pruebas contra BD local `noshow_test`. — **decidido (D59)**: PostgreSQL 15.1 con `btree_gist` Sprint 3: decidido (D112). |
| H12 | El orden pedido (frontend → backend) es inverso a las fases §18. | Sprint 1 «contract-first»: interfaces TS fieles a §10 + **API simulada** (interceptor con fixtures generados desde `data/`). Sprint 2 implementa el backend y retira el simulador con un issue de integración. Riesgo: deriva de contratos → prueba de contrato en S2 que compara `openapi.json` con `modelos.ts`. — **decidido (D28)** |
| H13 | Afirmaciones normativas posteriores al corte de conocimiento del modelo (Ley 21.855 que posterga la 21.719; versión de CL Core 2.0.0 en ballot). | Verificar con fuentes oficiales antes de escribirlas en el README (Sprint 3); si no se pueden verificar, redactar con cautela. Planificado en Sprint 3 (S3-08). |
| H14 | `make fhir-validate` requiere Java 17 y descarga del validador HL7. | Opcional; si no hay Java en Windows, ejecutarlo en CI (GitHub Actions) en Sprint 3. decidido (plan Sprint 3, S3-06): objetivo `fhir-validate` en `tareas.py` y job en CI. |

## Desviaciones de la spec detectadas en el Sprint 1 (para aprobación en el PR)

| # | Hallazgo | Evidencia | Propuesta | Sprint | Estado |
|---|---|---|---|---|---|
| H15 | **Agenda se aparta de §11.4.** La spec pide `ion-datetime` en popover y un único `ion-alert` con radio + observación. Se implementó `ion-select` con `fechas_con_agenda` + fecha de referencia (el `ion-datetime` no restringe bien a una lista) y dos `ion-alert` encadenados (radio de motivos y luego textarea), porque Ionic no mezcla radios y textarea en un alert. | `docs/DECISIONES.md` D43; `frontend/src/app/agenda/agenda.page.ts` | Aprobar la desviación en el PR o pedir el cambio a `ion-datetime`. | S1 | pendiente de aprobación en el PR (D43) |
| H16 | **Ruta del historial.** §12 nombra la ruta `/ofertas`; el frontend usa `/historial` y el enlace «Ver historial completo» del panel apunta a ella. | `docs/DECISIONES.md` D47; `frontend/src/app/app.routes.ts` | Aprobar `/historial` o renombrar la ruta a `/ofertas`. | S1 | pendiente de aprobación en el PR (D47) |

## Datos útiles para pruebas (calculados del dataset real, ventana R7 = 17-09 a 16-12)

- Pacientes en riesgo (≥ 2 inasistencias): PAC-002, PAC-052, PAC-105, PAC-142, PAC-164, PAC-181, PAC-184, PAC-209, PAC-212, PAC-239, PAC-240.
- Agenda del 16-12 con riesgo: CIT-0021 (PAC-184, 4), CIT-0026 (PAC-239), CIT-0030 (PAC-181, 3), CIT-0034 (PAC-212), CIT-0047 (PAC-240), **CIT-0049 (PAC-052, CA5)**.
- Recordatorios 17-12 (`agendada`) con riesgo: CIT-0054 (PAC-209). Con reloj a las 12:00 del 16-12.
- Orden real de lista Cardiología CEN-01: PAC-022, PAC-014, PAC-031, PAC-042, PAC-067, PAC-017, PAC-002, PAC-036, PAC-007 (coincide con CA1; PAC-070 es de CEN-02).
- Dermatología CIT-0088 (17-12 11:00): PAC-060 (Alta) tiene CIT-0086 a esa hora → primero PAC-061 (coincide con el ejemplo adicional).
- Estados en agenda: 62 confirmada, 39 atendida, 38 agendada, 9 no_asistio, 5 cancelada (153 citas).
