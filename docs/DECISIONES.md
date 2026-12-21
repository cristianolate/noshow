# Registro de decisiones

Fuente para la sección «Decisiones» del README. Formato: número, decisión, justificación, origen (spec / kit / sprint-N / usuario), fecha.

## Heredadas de la especificación
D1–D25: ver `docs/spec/19-registro-de-decisiones-y-supuestos.md` (vigentes salvo que una decisión posterior las modifique explícitamente).

## Del kit de desarrollo

| # | Decisión | Justificación | Origen | Fecha |
|---|---|---|---|---|
| K1 | Tres sprints: S1 frontend (con API simulada), S2 backend + integración, S3 documentación, despliegue y CI/CD | Pedido del usuario; ver H12 | usuario | 2026-12-21 |
| K2 | GitHub Flow con una rama por sprint y PR a `main` aprobado y fusionado por el usuario | Pedido del usuario | usuario | 2026-12-21 |
| K3 | Desarrollo local sin Docker (PostgreSQL local, Git Bash); Docker solo en producción | Entorno del usuario; ver H11 | usuario | 2026-12-21 |
| K4 | Opus planifica (modo Plan); Sonnet implementa, revisa y prueba (modo Auto); Haiku documenta | Pedido del usuario | usuario | 2026-12-21 |
| K5 | Tour guiado con Driver.js en el frontend | Pedido del usuario | usuario | 2026-12-21 |

## Tomadas durante los sprints
<!-- /sprint-planificar y la implementación agregan filas aquí: | D26 | … | … | sprint-1 | AAAA-MM-DD | -->
| # | Decisión | Justificación | Origen | Fecha |
|---|---|---|---|---|
