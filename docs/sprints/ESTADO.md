# Estado actual

<!-- Este archivo lo lee el hook SessionStart: mantenlo CORTO (≤ 25 líneas). -->

- Sprint: 3 — Documentación, despliegue en GCP y CI/CD (proyecto GCP `noshow-ucchristus`)
- Rama: sprint-3-docs-deploy (desde `main` con #46 y #47 fusionados)
- Fase: implementación
- Issue en curso: ninguno (S3-04 #52 listo, pendiente de revisión del usuario)
- Issues: 5/11 (#48–#58 = S3-00 a S3-10; `docs/sprints/sprint-3/issues.json`); S3-00 a S3-04 listos
- Plan: `docs/sprints/sprint-3/PLAN.md`
- Decisiones nuevas: D108–D115 (sitio sin protección, CD por SSH, imagen en la VM, endurecimiento, Makefile delgado); siguiente D116
- Recursos GCP: los crea el usuario con `deploy/DESPLIEGUE.md` (Claude no ejecuta `gcloud`)
- Puerto local: `export NOSHOW_API_PORT=8001` (D94; el 8000 lo ocupa otro programa)
- Bloqueos / preguntas abiertas: ninguno
- Pendientes heredados: B3 y B5 de Mejora UI (diferidos); medios/bajos de la revisión S2 no incluidos en D111 → README «Qué dejé fuera»
- Próximo paso: `/clear` y `/sprint-implementar 3` (siguiente: S3-05 #53)
