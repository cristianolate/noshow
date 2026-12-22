# Estado actual

<!-- Este archivo lo lee el hook SessionStart: mantenlo CORTO (≤ 25 líneas). -->

- Sprint: 3 — Documentación, despliegue en GCP y CI/CD (proyecto GCP `noshow-ucchristus`)
- Rama: sprint-3-docs-deploy (desde `main` con #46 y #47 fusionados)
- Fase: documentación (verificación aceptada con 2 fallas no de código: cerrar issues en /sprint-cerrar; proteger main a mano)
- Issue en curso: S3-07 #55 (S3-08 #56 y S3-09 #57 hechos) (VM desplegada y verificada; faltan secretos CD, fusión de prueba y URL en README)
- Issues: 10/11 (#48–#58 = S3-00 a S3-10; `docs/sprints/sprint-3/issues.json`); S3-00 a S3-06 y S3-08 y S3-09 listos
- Plan: `docs/sprints/sprint-3/PLAN.md`
- Decisiones nuevas: D108–D125 (sitio sin protección, CD por SSH, imagen en la VM, endurecimiento, Makefile delgado; correcciones de la revisión S3: D121–D125); siguiente D126
- Recursos GCP: creados 2026-12-22 (D118). URL: https://34-122-210-49.sslip.io · VM `noshow-vm` · IP `noshow-ip` · presupuesto 1.000 CLP. El clon de la VM sigue la rama del sprint: tras fusionar, `git checkout main` en la VM. Revertir el comentario de `gcloud` en `.claude/hooks/guardia.py` al terminar
- Puerto local: `export NOSHOW_API_PORT=8001` (D94; el 8000 lo ocupa otro programa)
- Bloqueos / preguntas abiertas: ninguno
- Pendientes heredados: B3 y B5 de Mejora UI (diferidos); medios/bajos de la revisión S2 no incluidos en D111 → README «Qué dejé fuera»
- Próximo paso: `/documentar 3`, luego PR nuevo y `/sprint-cerrar 3`; tras fusionar: `git checkout main` en la VM, revertir bloqueo gcloud de guardia.py y proteger main
