# Issue #15 — S1-14 Panel de la jefa (S1, HU5)

## Qué se hizo
Página `/panel` (§12/§11.8): filtros (rango, centro, especialidad) que recalculan resumen y serie diaria; fila de `kpi-card` (liberados, recuperados, tasa de recuperación, horas perdidas, tasa de pérdida con «línea base ~20 %»); barras por día y barras horizontales «¿Por qué se pierden?» (ng2-charts); tabla de motivos de cancelación; tabla por especialidad; embudo de ofertas; últimas 20 ofertas con enlace a historial. Tasas null se muestran «—». Ruta con `rolGuard` (solo jefa).

## Archivos
- frontend/src/app/panel/{panel.page.ts,formato.ts,panel.spec.ts}
- frontend/src/app/app.routes.ts

## Pruebas
`ng test --watch=false`: 107 pasan (formato de porcentajes/null, consulta, datos de gráficos, KPI y «—», recálculo al cambiar filtros, guard de rol). ESLint, Prettier y `ng build` OK. El flujo de la demo (recuperados = 1) lo cubre el simulador (S1-06); aquí el KPI se renderiza desde `cupos_recuperados`.

## Decisiones
D47.

## Commits
Ver `git log` (Refs #15).

Resumen para cierre: Panel con KPI, gráficos de ng2-charts y guard de jefa; las tasas null se muestran como «—». Las pruebas de la fase pasan en verde.
