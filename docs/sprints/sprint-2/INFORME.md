# Informe del Sprint 2 — Backend, estándares de salud e integración

Fecha: 2026-12-21 · Rama: `sprint-2-backend` · Fuentes: `PLAN.md`, `REVISION.md`, `VERIFICACION.md`, `issues.json`, `evidencias/`, `docs/DECISIONES.md`, `docs/proceso/CORRECCIONES.md`, `docs/proceso/BITACORA.md` y `git log main..HEAD`.

## Resumen

- Backend FastAPI con PostgreSQL 15.1 local: reglas R1–R7, CA1–CA5, importador §6.5, auditoría, fachada FHIR R4 de solo lectura y prueba de rendimiento (lista de 5.000 personas).
- Frontend conectado a la API real: se retiró el simulador (D61) y se agregó prueba de contrato front↔API (D62).
- 16 issues (#20–#35) con commit y evidencia en `evidencias/`. Decisiones nuevas D51–D93 (43) en `docs/DECISIONES.md`.
- Revisión: 0 críticos; 2 altos (1 corregido en `1b44c31`, D92; 1 riesgo aceptado para la demo, D93). Quedan 7 medios y 6 bajos sin decisión del usuario.
- Verificación en verde: backend 303/303 pasadas, frontend 104/104, demo D27 14/14, p95 de 5.000 personas 53,2 ms. Pendiente: PR a `main` (lo aprueba y fusiona el usuario) y recorrido en navegador.

## Issues

| Clave | # | Título | Estado | Evidencia |
|---|---|---|---|---|
| S2-01 | 20 | Andamiaje del backend FastAPI con PostgreSQL local | Listo en rama | `evidencias/issue-20.md` |
| S2-02 | 21 | ⛔ Verificación de datos §6.2, mapeo de columnas y semillas N231 | Listo en rama | `evidencias/issue-21.md` |
| S2-03 | 22 | Migración 0001 (esquema §7) y modelos ORM | Listo en rama | `evidencias/issue-22.md` |
| S2-04 | 23 | Importador §6.5, CLI Typer y reloj inicial | Listo en rama | `evidencias/issue-23.md` |
| S2-05 | 24 | Dominio puro: estados R1, liberación R2, orden R3 con motivo y ventana R7 | Listo en rama | `evidencias/issue-24.md` |
| S2-06 | 25 | Seguridad por cabecera, errores §10.1, usuarios, catálogos y reloj | Listo en rama | `evidencias/issue-25.md` |
| S2-07 | 26 | Agenda, citas, transiciones R1 y cancelación con cupo R2 (HU1/HU2) | Listo en rama | `evidencias/issue-26.md` |
| S2-08 | 27 | Cupos, candidatos R4, ofrecer, responder y expirar (R5) | Listo en rama | `evidencias/issue-27.md` |
| S2-09 | 28 | Historial de ofertas paginado y exportación CSV (HU5) | Listo en rama | `evidencias/issue-28.md` |
| S2-10 | 29 | Pruebas sobre `data/ejemplos_aceptacion.json` (sin skips) | Listo en rama | `evidencias/issue-29.md` |
| S2-11 | 30 | Recordatorios priorizados y panel de la jefa (§12, §13) | Listo en rama | `evidencias/issue-30.md` |
| S2-12 | 31 | Auditoría: middleware en transacción separada y `/api/auditoria` | Listo en rama | `evidencias/issue-31.md` |
| S2-13 | 32 | Fachada HL7 FHIR R4 de solo lectura | Listo en rama | `evidencias/issue-32.md` |
| S2-14 | 33 | Rendimiento: lista de espera de 5.000 personas | Listo en rama | `evidencias/issue-33.md` |
| S2-15 | 34 | Integración: retirar el simulador, prueba de contrato y demo contra la API real | Listo en rama; recorrido en navegador pendiente | `evidencias/issue-34.md` |
| S2-16 | 35 | Cobertura ≥ 85 % en dominio y servicios y revisión de N+1 | Listo en rama | `evidencias/issue-35.md` |

«Listo en rama» significa commit y evidencia escritos. Según `VERIFICACION.md`, los issues siguen abiertos en GitHub y se cierran con el PR.

## Decisiones tomadas

Detalle completo en `docs/DECISIONES.md`. Sprint 2 agregó D51–D93 (43):

- **Planificación (D51–D65):** respuestas del usuario a la verificación §6.2 (D51–D55: citas todas de CEN-01, `asistio` solo en historial, glosa oficial N231 con advertencia, historial sin deduplicar, cancelaciones tardías separadas de las sin registro) y decisiones del planificador (D56–D65), entre ellas D57 (`CUPO_VENCIDO`), D59 (BD de prueba separadas), D64 (reloj inicial 16-12-2026 12:00, -03:00).
- **Usuario, D61–D62:** retiro del simulador y prueba de contrato `modelos.ts` vs OpenAPI.
- **Implementación (D66–D91):** entre ellas D60 (auditoría en transacción separada), D63 (neutralización de fórmulas en CSV), D75–D87 (servicios, panel, auditoría y FHIR) y D91 (umbral de cobertura y prueba de N+1).
- **Revisión (D92–D93):** D92 exige entrada de lista activa al aceptar (corrección); D93 registra la identidad por cabecera como riesgo aceptado para la demo.

## Hallazgos de revisión

Fuente: `REVISION.md` (revisión estática; no se ejecutó la suite en esa revisión). Conteo: crítica 0 · alta 2 · media 7 · baja 6.

**Corregidos**

- Alta: al aceptar una oferta no se revalidaba que la entrada de lista siguiera `activa`; una persona podía quedar con dos citas `REC-*`. Corregido en `1b44c31` con la prueba `test_acepta_falla_si_la_entrada_ya_no_esta_activa` (D92).

**Diferidos o aceptados**

- Alta: identidad solo por cabecera `X-Usuario-Id` y `/api/usuarios` público. Riesgo aceptado para datos ficticios de la demo (D93); mitigación en Sprint 3.
- Media (7): doble oferta pendiente por concurrencia sobre cupos solapados; los GET ejecutan `expirar_vencidos` con escritura; `PUT /api/sistema/reloj` abierto a ambos roles y con `CLOCK_MODE=simulado` por defecto; reloj en memoria (un solo worker); `serie-diaria` sin tope de rango; `registrar` de recordatorios sin bloqueo de la cita; control de acceso por centro sin decidir.
- Baja (6): neutralización CSV sin `\t` y `\r`; `observacion` sin `max_length`; auditoría fallida solo en log; `--reset` sin confirmación; reporte de importación escrito en `data/` (D64); credencial por defecto en `config.py`.

## Resultados de verificación

Fuente: `VERIFICACION.md` (2026-12-21).

| Verificación | Resultado |
|---|---|
| `ruff check` y `ruff format --check` (backend) | OK, sin errores |
| Pruebas backend (`-m "not rendimiento"`) | 303 pasadas, 0 falladas, 2 deseleccionadas; 14 warnings de dependencias |
| Pruebas de rendimiento | 2 pasadas; p95 = 53,2 ms (mediana 42,5; máx. 56,3) con umbral de 150 ms |
| Cobertura total `app` | 93 % |
| Cobertura dominio + servicios | 97 % (689 sentencias, 18 sin cubrir); umbral 85 % cumplido |
| CA1–CA5 y `ejemplos_aceptacion.json` | 16 pasadas en `tests/aceptacion` y `tests/contrato`, 0 falladas, sin skips |
| Contrato `modelos.ts` vs OpenAPI | 3 pasadas |
| N+1 en 6 endpoints | Pasa; conteo igual con 3 y 15 filas |
| Lint frontend | OK |
| Pruebas unitarias frontend | 16 archivos, 104 pasadas, 0 falladas |
| Build de producción | OK, sin warnings de presupuesto; inicial 1,22 MB bruto / 232,61 kB transferido |
| Guion D27 contra la API real | 14/14 pasos OK (puerto 8001; BD dev reimportada antes y después) |

Discrepancias entre evidencias (pendiente de verificar): `evidencias/issue-35.md` reporta 296 pruebas y 686 sentencias en dominio + servicios; `VERIFICACION.md` reporta 303 pruebas y 689 sentencias. `VERIFICACION.md` es la corrida posterior. La causa de la diferencia no está registrada en las fuentes.

Limitaciones registradas en `VERIFICACION.md` y `evidencias/issue-34.md`: no hubo recorrido en navegador (tour D49, 768 px) con la API real; el puerto 8000 lo ocupa otro servicio en el equipo de desarrollo, y la API se levantó en el 8001.

## Uso de IA en el sprint

**Solicitudes.** El hook registró 25 entradas para la rama `sprint-2-backend`. Solo 5 son comandos del usuario (`/sprint-issues 2`, `/sprint-implementar 2`, `/revisar 2`, `/verificar 2`, `/documentar 2`); las otras 20 son notificaciones de subagentes. Además, `/sprint-planificar 2` (modo plan) quedó registrado a las 06:26 bajo la rama `sprint-1-frontend`.

**Modelos por fase.** Según la declaración en `.claude/skills` y `.claude/agents`, sin registro del modelo efectivo por solicitud:

| Fase | Modelo declarado |
|---|---|
| Planificación (`/sprint-planificar`, `PLAN.md`) | Opus, modo plan |
| Issues (`/sprint-issues`) | Sonnet |
| Implementación (`/sprint-implementar`, `implementador`) | Sonnet |
| Revisión (`/revisar`, `revisor`) | Sonnet |
| Verificación (`/verificar`, `verificador`) | Sonnet |
| Documentación (`/documentar`, `documentador`) | Haiku |

**Correcciones del usuario.** Ninguna registrada en `docs/proceso/CORRECCIONES.md`. La bitácora no detecta commits del usuario en la rama: los 24 commits de `main..HEAD` llevan trailer de Claude.

**Cambios.** El hook registró 3 ediciones de 3 archivos en el sprint (`BITACORA.md`). El diff de la rama es de 159 archivos (`git diff --stat main...HEAD`: +12.545 / −8.529 líneas). La diferencia no está explicada en las fuentes (pendiente de verificar).

**Errores de la IA detectados:**

- Alta corregida: aceptación de oferta sin revalidar la entrada de lista (`REVISION.md`, corregida en `1b44c31`).
- Prueba después del código: `evidencias/issue-24.md` indica que las pruebas se escribieron junto con el código, sin corrida previa en rojo; `evidencias/issue-29.md` indica que no hubo fase roja. CLAUDE.md exige «prueba primero».
- `D64` escribe el reporte de importación en `data/`, en contra de la regla «no modificar `data/`» de CLAUDE.md. La revisión lo registra como baja diferida.
- Discrepancia de conteos entre `evidencias/issue-35.md` y `VERIFICACION.md` (ver arriba).

## Pendientes para el siguiente sprint

1. PR `sprint-2-backend` → `main` con checklist; lo aprueba y fusiona el usuario. Luego cerrar los issues #20–#35 en GitHub.
2. Decisión del usuario sobre los 7 hallazgos medios y 6 bajos de `REVISION.md`.
3. Registrar en `docs/DECISIONES.md` los riesgos aceptados que aún no lo están: reloj editable por ambos roles y reloj en memoria con un solo worker (`REVISION.md`, pendiente 2).
4. Validar rango en `resumen` y `serie-diaria` del panel (`desde <= hasta` y tope de días; `REVISION.md`, pendiente 3).
5. Despliegue (Sprint 3): `CLOCK_MODE=real` en `.env.prod`, `--workers 1`, `DATABASE_URL` obligatorio, Caddy con basicauth o token delante de la API (D93), y confirmación para `--reset`.
6. `fhir-validate` con Java y `meta.profile` de CL Core (H13/H14; `issues.json` S2-13).
7. Recorrido en navegador con la API real: tour D49 y responsive a 768 px (`evidencias/issue-34.md`).
8. Mensajes específicos para `OFERTA_PENDIENTE_EXISTENTE` y `CUPO_NO_DISPONIBLE`, opcionales y no implementados (D90).
9. Revisar el modelo efectivo de cada fase y las ediciones registradas por el hook (pendiente de verificar).
10. Sprint 3: README completo, CI/CD y despliegue (`PLAN.md` §4 y `issues.json` «Fuera de alcance»).
