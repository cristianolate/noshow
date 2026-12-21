# Plan del Sprint 2 — Backend, estándares de salud e integración

Fecha: 2026-12-21 · Modelo: Opus (modo Plan) · Rama: `sprint-2-backend` (desde `main`; el PR #19 ya está fusionado) · Milestone «Sprint 2 — Backend» · Etiqueta `sprint-2`

## Contexto
El Sprint 1 dejó el frontend Angular/Ionic funcionando contra una API simulada (D28). El Sprint 2 construye el backend real: FastAPI, PostgreSQL 15 local (15.1 instalado, `btree_gist` disponible), reglas R1–R7, CA1–CA5, `ejemplos_aceptacion.json`, la fachada FHIR R4 de solo lectura y la auditoría. Después conecta el frontend a la API y retira el simulador. Hoy no existe `backend/`; `scripts/tareas.py` ya trae los objetivos `db-crear`, `backend-install`, `migrate`, `import`, `api`, `test`, `test-perf` y `lint`.

## 1. Objetivo y criterio de término
API completa según §10, §12, §13 y §22.5, con pruebas §14.1–14.5 en verde contra PostgreSQL local (`noshow_test`) y cobertura ≥ 85 % en `app/dominio` y `app/servicios`. El frontend funciona contra la API real, sin simulador. El guion de demo D27 se recorre de extremo a extremo.

## 2. Decisiones tomadas (respuestas del usuario del 2026-12-21; registradas en `docs/DECISIONES.md`)
| # | Decisión | Origen |
|---|---|---|
| D51 | H2: todas las citas de `agenda.csv` son de CEN-01. Regla §6.2(b), citando el LEEME | usuario |
| D52 | H3: `asistio` es un estado final válido **solo** del historial de asistencia, no un estado de cita | usuario |
| D53 | H8: se usa siempre la glosa oficial N231 por código. Si el nombre del CSV no coincide, el importador lo reporta como **advertencia** (no como rechazo). «Salud mental» = 48 Psiquiatría Adulto | usuario |
| D54 | H9: **no** se deduplica el historial. Las filas repetidas se insertan todas, porque una persona puede tener más de una cita el mismo día. El reporte las anota como informativas. R7 no cambia: la unión ya deduplica por `(paciente_id, fecha)` (§8.7) | usuario |
| D55 | H7: `cancelaciones_tardias` cuenta solo las cancelaciones con `cancelada_en` que no generaron cupo. Las importadas sin `cancelada_en` se informan en el nuevo KPI `cancelaciones_sin_registro` y no suman a `horas_perdidas`, `minutos_perdidos` ni `causas_perdida` | usuario |
| D56 | H5: `test_fhir_coherencia` espera **2** `Task` (rejected, completed) | planificador (el flujo CA2 + aceptación solo produce 2 ofertas) |
| D57 | H6, igual que D38: si `ofrecer` encuentra el cupo abierto con `ahora >= fecha_hora`, lo expira en la misma llamada y responde `CUPO_VENCIDO`. Si el cupo ya estaba `expirado` o `recuperado`, responde `CUPO_NO_DISPONIBLE` | planificador |
| D58 | Semilla N231 desde `data/codigos_n231/*.csv` (`;`, UTF-8 con BOM), no desde `CODIGOS_N231.md`. Se genera una vez `app/semillas/catalogos_n231.json`, se revisa y se versiona. La región de cada comuna es el código de comuna sin sus 3 últimos dígitos | planificador (HALLAZGOS, columnas) |
| D59 | H11: PostgreSQL 15.1 local. Pruebas contra `noshow_test`; `test_importacion_real` usa una BD propia (`noshow_test_importacion`), porque `--reset` recrea el esquema y dejaría datos que afectan a las demás pruebas. `db-crear` crea las 3 BD. Al iniciar la sesión de pruebas se aplican la semilla de usuarios y los catálogos (commit); cada prueba corre en un SAVEPOINT con rollback | planificador |
| D60 | Auditoría: un `EscritorAuditoria` inyectable. En producción abre su propia sesión (transacción separada, §22.7). En pruebas escribe en un SAVEPOINT propio de la conexión de la prueba, para conservar el aislamiento y la FK a `usuario` | planificador |
| D61 | Se retira el simulador por completo: `frontend/src/app/mock/`, `fixtures.json`, `scripts/generar_fixtures.py`, la tarea `fixtures` y `useMock` de los environments. Las pruebas front usan `HttpTestingController` | usuario |
| D62 | Prueba de contrato: un pytest lee las interfaces de `frontend/src/app/core/modelos.ts` con expresiones regulares y compara campos y opcionalidad con `openapi.json`, usando una tabla interfaz→esquema. Sin dependencias nuevas | usuario |
| D63 | Export CSV: se antepone `'` a los valores que empiecen con `=`, `+`, `-` o `@` (inyección de fórmulas; pendiente de REVISION S1) | planificador |
| D64 | `RELOJ_INICIAL` por defecto `2026-12-16T12:00:00-03:00` en `config.py` (D26). El reporte de importación se escribe en `data/reporte_importacion.json` (§6.5; ya está en `.gitignore`) | planificador |
| D65 | `test_api_transiciones`: el flujo agendada→confirmada→llego→atendida de una cita importada deja **3** filas de historial (una por transición); §14.3 dice 4, pero las importadas no tienen fila de creación | planificador |

## 3. Inconsistencias detectadas
| # | Descripción | Evidencia | Propuesta |
|---|---|---|---|
| I1 | §6.3 pide parsear `CODIGOS_N231.md`; las listas completas están en CSV | `data/codigos_n231/` | D58 |
| I2 | §14.1/§15 asumen Docker y `make` | H11 | `scripts/tareas.py` (D59) |
| I3 | §15.2 `RELOJ_INICIAL=08:00` | H1/D26 | D64 |
| I4 | §14.4 bis: 3 `Task` | H5 | D56 |
| I5 | §8.5 vs §10.8: `CUPO_VENCIDO` inalcanzable | H6 | D57 |
| I6 | §12: tardías incluyen las importadas | H7 | D55 |
| I7 | §14.7, guion imposible | H4 | D27 (ya decidido) |
| I8 | §12 enlaza a `/ofertas`; el frontend usa `/historial` | D47 (aprobada con el PR #19) | sin cambio |
| I9 | Auditoría en transacción separada vs. pruebas con rollback (FK a usuario invisible desde otra conexión) | §22.7, §14.1 | D60 |
| I10 | §14.3 espera 4 filas de historial en un flujo de 3 transiciones | §14.3 `test_api_transiciones` | D65 |

## 4. Issues del sprint
| Clave | Título | Depende de | Tam. | Spec | Criterios de aceptación |
|---|---|---|---|---|---|
| S2-01 | Andamiaje backend: `pyproject.toml` con versiones `==`, `config.py`, `db.py`, `reloj.py` (base), `errores.py`, `main.py`, `/api/salud`, ruff, pytest/conftest base, `tareas.py` (`db-crear` con 3 BD) | — | M | §4.1–4.2, §5, §9, §15 | `backend-install`, `db-crear` y `api` funcionan en Git Bash; `/api/salud` → `{"estado":"ok","bd":"ok"}`; `ruff check` y `format --check` sin errores; prueba de salud en verde |
| S2-02 | ⛔ Verificación §6.2 + `mapeo_columnas.py` + `normalizacion.py` + semilla `catalogos_n231.json` (D58) + `usuarios.json` | S2-01 | M | §6.1–6.4, §10.2 | Mapeo completo de los 5 archivos (ningún otro módulo usa nombres de columna); unitarias de normalización (fechas, estados, prioridades, `asistio` solo en historial); el JSON contiene los 6 códigos de especialidad de los datos, las comunas 13123/13120 y la región 13; D51–D54 registradas |
| S2-03 | Migración 0001 (DDL §7 completo, triggers append-only de `oferta`, `historial_estado_cita` y `evento_auditoria`) + modelos ORM | S2-01 | L | §7, §8.6 | `upgrade` y `downgrade base` limpios; `test_inmutabilidad_ofertas` (DELETE/UPDATE/TRUNCATE fallan) y `test_box` (solapada → `BOX_OCUPADO`, adyacente OK, otro centro OK, solapada con cancelada OK) en verde; append-only probado en las 3 tablas |
| S2-04 | Importador §6.5 + CLI Typer (`importar`, `reloj --fijar/--reiniciar`) + reloj inicial + reporte JSON | S2-02, S2-03 | L | §6.5, §9 | `test_importador` con CSV mínimos en `tests/datos/` (conteos, normalización, especialidad inexistente rechazada, solape rechazado, cancelada importada sin cupo, advertencia de glosa, duplicado del historial insertado e informado); `test_importacion_real` en verde (153 citas, 0 rechazos inesperados); sin `--reset` y con datos → error sin cambios |
| S2-05 | Dominio puro: `estados.py` (R1), `liberacion.py` (R2), `lista_espera.py` (R3 + texto «motivo»), `riesgo.py` (ventana R7) | S2-01 | M | §8.1–8.4, §8.7, §14.2 | `test_estados` (36 combinaciones), `test_liberacion`, `test_orden_lista_espera` (incluye los 3 textos de comparación, posición > 1 y la nota de riesgo), `test_riesgo_ventana` en verde |
| S2-06 | `seguridad.py` (X-Usuario-Id, roles, matriz §10.2/§10.12), errores §10.1 (incluye 422→`VALIDACION`), rutas de usuarios, catálogos y reloj (GET/PUT/reiniciar, `RELOJ_NO_EDITABLE`) | S2-03 | M | §9, §10.1–10.3 | Prueba parametrizada de la matriz de permisos (401 sin cabecera o con usuario inválido; 403 por rol); formato de error único; `fechas_con_agenda` desde la BD; reloj simulado avanza y se reinicia a D26 |
| S2-07 | Agenda + citas: detalle, historial, transiciones con FOR UPDATE, cancelación con cupo R2, riesgo en lote | S2-04, S2-05, S2-06 | L | §8.1–8.2, §8.7, §10.4–10.5 | `test_agenda` (agrupación por profesional y box, orden, ≤ 5 consultas por request), `test_api_transiciones`, `test_cancelacion_cupo`, `test_ca3`, `test_ca4`, `test_ca5` en verde |
| S2-08 | Cupos, candidatos (R4 + excluidos + motivo), ofrecer, responder, `expirar_vencidos` (R5, D57) | S2-07 | L | §8.3–8.6, §10.6–10.9 | `test_candidatos`, `test_flujo_ofertas` (incluye `CUPO_VENCIDO`/`CUPO_NO_DISPONIBLE` según D57 y 409 `BOX_OCUPADO`/`PACIENTE_CON_CITA_A_ESA_HORA` al aceptar), `test_ca1`, `test_ca2` en verde; prueba de propiedad: el orden SQL coincide con `sorted(clave_orden)` |
| S2-09 | Historial de ofertas paginado + `export.csv` | S2-08 | S | §10.10 | Pruebas de filtros (fechas locales, centro, especialidad, respuesta, paciente), orden y paginación; CSV con BOM, `;`, 18 columnas en orden, prefijo D63 |
| S2-10 | `test_ejemplos_json.py`: adaptador sobre `data/ejemplos_aceptacion.json` (CA1–CA5 + ejemplos adicionales CIT-0068 y CIT-0088) | S2-08 | M | §14.4 | Ejecuta todos los casos sin skip; falla con mensaje explícito si una clave no se reconoce o falta el archivo |
| S2-11 | Recordatorios (§13) + panel `resumen` y `serie-diaria` (§12, D55) + `GET /pacientes/{id}/riesgo` | S2-08 | L | §10.11, §12, §13 | `test_recordatorios` (orden, solo `agendada`, `confirma` → `confirmada` con historial); `test_panel` con un escenario armado a mano y valores exactos de todos los KPI, incluido `cancelaciones_sin_registro`; secretaria → 403 |
| S2-12 | Auditoría: tabla, middleware con `EscritorAuditoria` (D60), entidades por servicio, `/api/auditoria` | S2-08 | M | §10.12, §22.7 | `test_auditoria`: 1 evento por request salvo exclusiones; CA4 rechazada → `resultado=4`; agenda lista los `Patient`; ruta sin query string; UPDATE/DELETE/TRUNCATE fallan; `registrado_en` en hora real; el evento persiste aunque el caso de uso haga rollback; filtro `paciente_id` con `@>` |
| S2-13 | Fachada FHIR R4: `sistemas`, `mapeos`, `convertidores`, `capability`, `outcome`, `rutas_fhir` (incluye `AuditEvent` solo para jefa) | S2-11, S2-12 | L | §22.2–22.5 | `test_mapeos_fhir`, `test_recursos_fhir_validos` (`fhir.resources.R4B`), `test_api_fhir` (Bundle searchset, paginación, `application/fhir+json`, 400/403/404/405/406 con OperationOutcome), `test_fhir_coherencia` (D56) en verde |
| S2-14 | Rendimiento: CLI `sembrar-rendimiento --n 5000`, `test_lista_5000` | S2-08 | M | §14.5, §20 | p95 < 150 ms en 50 llamadas (valor medido anotado en la evidencia); EXPLAIN usa `idx_lista_espera_orden` sin Seq Scan sobre `lista_espera`; orden SQL == `clave_orden` |
| S2-15 | **Integración**: retirar el simulador (D61), ajustar `modelos.ts` a la API real (`cancelaciones_sin_registro`), prueba de contrato (D62), recorrido de la demo D27 contra la API | S2-09–S2-13 | L | §5.1, §11, §14.6–14.7 | Build de producción sin warnings; pruebas front en verde sin `mock/`; `test_contrato_frontend` en verde; guion D27 recorrido con `api` + `front` y documentado con evidencia |
| S2-16 | Cobertura ≥ 85 % en dominio y servicios + revisión de N+1 | todas | S | §14.1 | Informe `--cov` con ≥ 85 % en `app/dominio` y `app/servicios`; contador de consultas en agenda, candidatos, recordatorios, panel y FHIR Appointment; hallazgos corregidos o registrados |

Cada cuerpo de issue incluye: Contexto, Secciones de spec, Criterios (checklist), Pruebas esperadas y Fuera de alcance (despliegue, CI, README, `fhir-validate` y CL Core quedan para S3).

## 5. Orden y paralelismo
S2-01 → {S2-02, S2-03, S2-05 (dominio puro, en paralelo)} → S2-04 → S2-06 → S2-07 → S2-08 → {S2-09, S2-10, S2-11, S2-12, S2-14} → S2-13 → S2-15 → S2-16.
Detalle de cada issue (contexto, criterios, pruebas, fuera de alcance): `docs/sprints/sprint-2/issues.json`.
Bajo `/sprint-implementar`, ejecución secuencial en ese orden (una sola BD de pruebas local, así que no conviene correr issues con BD en paralelo).

## 6. Riesgos y mitigaciones
| Riesgo | Mitigación |
|---|---|
| Auditoría en una transacción separada vs. pruebas con rollback (I9) | D60 |
| `--reset` (downgrade/upgrade) mientras se prueba | BD propia `noshow_test_importacion` (D59) |
| Zona horaria en Windows (`zoneinfo` sin base del sistema) | Dependencia `tzdata` fijada; pruebas de fechas en America/Santiago |
| p95 en un equipo Windows con PostgreSQL local | `ANALYZE` antes de medir; se anota el valor real; si no se cumple, se revisa el plan EXPLAIN antes de tocar el umbral |
| Deriva del contrato frontend↔backend | D62 + recorrido D27 en S2-15 |
| `fhir.resources` R4B: cambios de API entre versiones | Versión fijada; validación con `model_validate` |
| Contraseña de admin de PostgreSQL en `.env` | Solo en `.env` (no versionado); `db-crear` no la imprime |

## 7. Definición de terminado
- [ ] Issues S2-01…S2-16 cerrados con comentario de evidencia
- [ ] `/revisar` sin hallazgos críticos abiertos
- [ ] `/verificar` en verde: `python scripts/tareas.py test`, `test-perf`, `lint`, `test-front`, `build-front`
- [ ] Cobertura ≥ 85 % en dominio y servicios
- [ ] `/documentar` ejecutado (informe del sprint + bitácora)
- [ ] PR `sprint-2-backend` → `main` con checklist; el usuario lo aprueba y fusiona
