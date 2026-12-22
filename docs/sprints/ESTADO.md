# Estado actual

<!-- Este archivo lo lee el hook SessionStart: mantenlo CORTO (≤ 25 líneas). -->

- Sprint: 3 — Documentación, despliegue en GCP y CI/CD (proyecto GCP `noshow-ucchristus`)
- Rama: sprint-3-docs-deploy (desde `main` con #46 y #47 fusionados)
- Fase: cierre (informe `docs/sprints/sprint-3/INFORME.md` y bitácora regenerados el 22-12-2026 con `/documentar 3`; pendiente el PR y `/sprint-cerrar 3`)
- Issue en curso: ninguno. S3-00 a S3-10 con evidencia (#48–#58); en GitHub solo #48 está cerrado. Falta cerrar #49–#58 en `/sprint-cerrar`
- Issues: 11/11 con evidencia (`docs/sprints/sprint-3/issues.json`); S3-07 #55 con captura de la SPA pendiente
- Plan: `docs/sprints/sprint-3/PLAN.md`
- Decisiones nuevas: D108–D125 (sitio sin protección, CD por SSH, imagen en la VM, endurecimiento, Makefile delgado; correcciones de la revisión S3: D121–D125); siguiente D126
- Recursos GCP: creados 2026-12-22 (D118). URL: https://34-122-210-49.sslip.io · VM `noshow-vm` · IP `noshow-ip` · presupuesto 1.000 CLP. El clon de la VM sigue la rama del sprint: tras fusionar, `git checkout main` en la VM. Revertir el comentario de `gcloud` en `.claude/hooks/guardia.py` al terminar
- Puerto local: `export NOSHOW_API_PORT=8001` (D94; el 8000 lo ocupa otro programa)
- Bloqueos / preguntas abiertas: ninguno
- Pendientes heredados: B3 y B5 de Mejora UI (diferidos); medios/bajos de la revisión S2 no incluidos en D111 → README «Qué dejé fuera»
- Próximo paso: PR nuevo de `sprint-3-docs-deploy` a `main` (lo fusiona el usuario) y `/sprint-cerrar 3`; tras fusionar: `git checkout main` en la VM, revertir bloqueo gcloud de guardia.py, proteger main a mano y reimportar la demo con `--reset` (pendiente de verificar)
