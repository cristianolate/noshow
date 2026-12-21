# Issue #11 — S1-10 Página Agenda (HU1, HU2)

## Qué se hizo
Página `/agenda`: selectores de fecha y centro, segment por profesional/box, buscador por `paciente_id`, filtro por estado (chips), tarjetas resumen, lista agrupada con `estado-chip`, `riesgo-badge`, badge «Recuperada» y chip «Cupo: {estado}» a `/cupos/{id}`. Botones solo desde `acciones_permitidas` (función `botonesAccion`; jefa sin botones; «No asistió» solo con `ahora >= fecha_hora`). Cancelar con alertas de motivo y observación; toasts verde/amarillo según `avisoTrasTransicion`. Estado vacío explicativo para CEN-02 (D31). Recarga cada 60 s y tras cada acción.

## Archivos
- `frontend/src/app/agenda/acciones.ts`, `agenda.page.ts`, `agenda.spec.ts`
- `frontend/src/app/app.routes.ts` (ruta `agenda`, `/` redirige a ella)
- `docs/DECISIONES.md` (D43)

## Pruebas
`python scripts/resumen_pruebas.py -- npm --prefix frontend run test:unit`: 80 pruebas pasan. ESLint, Prettier y `ng build` sin errores. Cubre mapeo de acciones, «No asistió» oculto antes de la hora, jefa sin acciones, avisos de cancelación y estado vacío CEN-02. Los casos CIT-0068/CIT-0049 de datos ya los cubre `simulador-api.spec.ts`; no se hizo prueba manual en navegador.

## Decisiones
D43.

Resumen para cierre: Agenda con botones solo desde `acciones_permitidas` y «No asistió» según la hora. Las pruebas de la fase pasan; falta la prueba manual en navegador.
