# Issue #16 — S1-15 Página Auditoría (jefa)

## Qué se hizo
Página `/auditoria` (§10.12/§11.1): tabla paginada (50 por página) de eventos, orden del API (`registrado_en DESC`), con filtros desde, hasta, usuario, paciente y acción; los filtros reinician a la página 1. Ruta con `rolGuard` (solo jefa); el simulador ya responde 403 a la secretaria.

## Archivos
- frontend/src/app/auditoria/{auditoria.page.ts,consulta.ts,auditoria.spec.ts}
- frontend/src/app/app.routes.ts

## Pruebas
`ng test --no-watch`: 112 pasan (construcción de consulta, consulta inicial y re-consulta al filtrar, guard de rol en la ruta). ESLint y Prettier OK.

## Decisiones
D48.

## Commits
Ver `git log` (Refs #16).

Resumen para cierre: Auditoría con filtros, paginación y guard de jefa. Las pruebas de la fase pasan en verde.
