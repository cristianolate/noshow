# Sprint 2 — Backend, estándares de salud e integración

Rama: `sprint-2-backend` · Milestone: «Sprint 2 — Backend» · Etiqueta: `sprint-2`

## Objetivo
API FastAPI + PostgreSQL local que cumple R1–R7, CA1–CA5, `ejemplos_aceptacion.json`, la fachada FHIR R4 de solo lectura y la auditoría; el frontend del Sprint 1 deja de usar el simulador.

## Secciones de la spec a leer (por issue, no todas a la vez)
§4.1–4.2, §5, §6, §7, §8, §9, §10, §12, §13, §14.1–14.5, §15, §19, §20, §22. Más `docs/HALLAZGOS.md`.

## Backlog sugerido
| Clave | Issue | Criterio de término |
|---|---|---|
| S2-01 | Andamiaje backend: `pyproject.toml` fijado, `config.py`, `db.py`, `/api/salud`, ruff, objetivos backend en `scripts/tareas.py` | `python scripts/tareas.py api` levanta; `/api/salud` ok con PostgreSQL local |
| S2-02 | ⛔ Verificación de datos §6.2 (con H2, H3, H8, H9) + `mapeo_columnas.py` + semilla N231 desde `data/codigos_n231/` | Mapeo completo; decisiones registradas |
| S2-03 | Migración 0001 (DDL §7 completo, triggers append-only) + modelos ORM | `test_inmutabilidad_ofertas`, `test_box` en verde |
| S2-04 | Importador §6.5 + CLI Typer + reloj inicial (H1) + reporte | `test_importador`, `test_importacion_real` en verde |
| S2-05 | Dominio: estados (R1), liberación (R2), lista de espera (R3 + motivo), riesgo (R7) | Unitarias §14.2 en verde |
| S2-06 | Seguridad por cabecera, errores §10.1, usuarios, catálogos, reloj | Matriz de permisos probada |
| S2-07 | Agenda + citas/transiciones + historial (HU1/HU2) | `test_agenda`, `test_api_transiciones`, `test_cancelacion_cupo`, CA3–CA5 |
| S2-08 | Cupos, candidatos (R4), ofrecer/responder/expirar (R5) (H6) | `test_candidatos`, `test_flujo_ofertas`, CA1, CA2 |
| S2-09 | Historial de ofertas + export CSV | Pruebas de filtros y formato CSV |
| S2-10 | `test_ejemplos_json.py` con adaptador sobre `data/ejemplos_aceptacion.json` (sin skips) | Todos los casos en verde |
| S2-11 | Recordatorios (§13) y panel (§12, con H7) | `test_recordatorios`, `test_panel` |
| S2-12 | Auditoría: tabla, middleware en transacción separada, `/api/auditoria` | `test_auditoria` |
| S2-13 | Fachada FHIR R4 (sistemas, mapeos, convertidores, CapabilityStatement, OperationOutcome, rutas) | Pruebas §14.4 bis (con H5) |
| S2-14 | Rendimiento: `sembrar-rendimiento`, `test_lista_5000` (p95, EXPLAIN) | p95 < 150 ms medido y anotado |
| S2-15 | **Integración**: retirar el simulador (o dejarlo solo para pruebas front), prueba de contrato `openapi.json` vs `modelos.ts`, guion de demo de extremo a extremo | Demo §14.7 (corregida) contra API real |
| S2-16 | Cobertura ≥ 85 % en dominio/servicios y revisión N+1 | Informe de cobertura |

## Decisiones que el planificador debe presentar
H2, H3, H5–H9, H11 (versión de PostgreSQL local y `btree_gist`), estrategia de BD de pruebas (`noshow_test` local), y si el simulador del S1 se conserva para pruebas del frontend.
