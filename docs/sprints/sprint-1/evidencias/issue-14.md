# Issue #14 — S1-13 Recordatorios priorizados (S2)

## Qué se hizo
Página `/recordatorios` (§13/§11.6): lista en el orden entregado por la API (en riesgo, inasistencias 90d, hora, id) con prioridad, `riesgo-badge`, hora, paciente, especialidad, motivo y último intento; botones «Confirmó», «No contestó», «Dejé mensaje»; leyenda «… No se envían mensajes reales.»; selector de fecha. «Confirmó» saca la cita de la lista; los otros resultados actualizan el último intento. Ruta protegida con `rolGuard` (solo secretaria).

## Archivos
- frontend/src/app/recordatorios/{recordatorios.page.ts,recordatorios.spec.ts}
- frontend/src/app/app.routes.ts

## Pruebas
`ng test --no-watch`: 100 pasan (orden con CIT-0054 primero, leyenda, confirmar, no contestó). ESLint y Prettier limpios.

## Decisiones
D46.

## Commits
Ver `git log` (Refs #14).

Resumen para cierre: Recordatorios con el orden de §13, «Confirmó» y guard de secretaria. Las pruebas de la fase pasan en verde.
