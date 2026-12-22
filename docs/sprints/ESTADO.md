# Estado actual

<!-- Este archivo lo lee el hook SessionStart: mantenlo CORTO (≤ 25 líneas). -->

- Sprint: Mejora UI — rediseño de la interfaz (spec `docs/spec/23-rediseno-ui.md`), antes del Sprint 3
- Rama: mejora-ui (desde `main` con el PR #36 fusionado)
- Fase: cierre (verificación: docs/sprints/mejora-ui/VERIFICACION.md; informe: docs/sprints/mejora-ui/INFORME.md)
- Issue en curso: ninguno (terminados: #38 UI-1, #39 UI-2, #41 UI-4, #42 UI-5, #43 UI-6, #40 UI-3, #44 UI-7, #45 UI-8)
- Issues: 8/8 (#38–#45; `docs/sprints/mejora-ui/issues.json`)
- Plan: `docs/sprints/mejora-ui/PLAN.md`
- Decisiones nuevas: D95–D104 registradas (D104 = revisión); D94 = puerto configurable, PR #37 abierto (pendiente de verificar en DECISIONES.md)
- E2E: Playwright con API mockeada (`page.route` + fixtures), proyectos de 390, 820 y 1440 px
- Bloqueos / preguntas abiertas: ninguno
- Pendientes heredados: 7 medios y 6 bajos de `docs/sprints/sprint-2/REVISION.md` sin decidir; recorrido en navegador real
- Próximo paso: `/sprint-cerrar` y PR a `main` (lo fusiona el usuario); pendientes en INFORME.md. Puerto: el cambio local a 8001 (`scripts/tareas.py`, `frontend/proxy.conf.json`, `frontend/angular.json`) está sin commit; `NOSHOW_API_PORT` no existe en el código (8000 ocupado por Manager.exe)
