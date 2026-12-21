# Evidencia issue #4 (S1-03) — Contratos TypeScript `core/modelos.ts`

## Qué se hizo
Interfaces y tipos literales de la API (spec §10, §12, §13), con nombres snake_case idénticos al backend.
`cancelaciones_sin_registro?` es opcional en `KpisPanel` (D34).

## Archivos
- `frontend/src/app/core/modelos.ts`
- `frontend/src/app/core/modelos.spec.ts` (fixtures tipados de §10.1, §10.5 y D34)

## Pruebas
- `npm run build`: compila. `npm test` (vía `resumen_pruebas.py`): 4 archivos, 8 pruebas OK. `eslint` y `prettier` sin errores.

## Tabla endpoint → interfaz (para el PR)
| Endpoint | Interfaz |
|---|---|
| error común (§10.1) | `ErrorApi`, `CodigoError` |
| GET /api/salud | `Salud` |
| GET /api/usuarios | `Usuario[]` |
| GET/PUT /api/sistema/reloj, POST .../reiniciar | `Reloj` (body `RelojEntrada`) |
| GET /api/catalogos | `Catalogos` |
| GET /api/agenda | `Agenda` (consulta `ConsultaAgenda`) |
| GET /api/citas/{id} | `Cita` |
| GET /api/citas/{id}/historial | `HistorialEstadoCita[]` |
| POST /api/citas/{id}/transiciones | `TransicionEntrada` → `TransicionRespuesta` |
| GET /api/cupos | `Cupo[]` (`ConsultaCupos`) |
| GET /api/cupos/{id} | `CupoDetalle` |
| GET /api/cupos/{id}/candidatos | `CandidatosRespuesta` (`ConsultaCandidatos`) |
| POST /api/cupos/{id}/ofertas | `OfrecerEntrada` → `OfrecerRespuesta` |
| POST /api/ofertas/{id}/respuesta | `ResponderOfertaEntrada` → `ResponderOfertaRespuesta` |
| GET /api/ofertas | `PaginaOfertas` (`ConsultaOfertas`) |
| GET /api/ofertas/export.csv | CSV (sin interfaz; mismos filtros) |
| GET /api/panel/resumen | `PanelResumen` (`ConsultaPanel`) |
| GET /api/panel/serie-diaria | `SerieDiariaItem[]` |
| GET /api/pacientes/{id}/riesgo | `RiesgoPaciente` |
| GET /api/recordatorios | `RecordatorioItem[]` (`ConsultaRecordatorios`) |
| POST /api/recordatorios | `RecordatorioEntrada` → `RecordatorioRespuesta` |
| GET /api/auditoria | `PaginaAuditoria` (`ConsultaAuditoria`) |

## Decisiones
Ninguna nueva (la forma de `Recordatorio`, `EventoAuditoria` y `CandidatoExcluido` se infiere de §7/§13/§8 al no estar ejemplificada en §10; ajustar si S2 la difiere).

## Commits
- 6472c95 feat(frontend): contratos TypeScript core/modelos.ts (Refs #4)

Resumen para cierre: Contratos `modelos.ts` alineados con §10, §12 y §13, con tabla 1:1 endpoint a interfaz para el PR. Compilan y sus pruebas pasan.
