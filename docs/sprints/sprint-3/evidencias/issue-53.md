# Evidencia #53 (S3-05): CD por SSH al fusionar en main

## Qué se hizo
- `.github/workflows/deploy.yml`: `push` a `main` y `workflow_dispatch`; compila el frontend en Actions; configura SSH con `VM_SSH_KEY` y `VM_KNOWN_HOSTS`; en la VM `git pull --ff-only`; `rsync --delete` de `frontend/www`; `docker compose up -d --build` y `alembic upgrade head`; humo final `curl -fsS https://$VM_HOST/api/salud` (falla el workflow si no responde 200).
- Secretos solo en GitHub (`VM_HOST`, `VM_USER`, `VM_SSH_KEY`, `VM_KNOWN_HOSTS`); `DESPLIEGUE.md` §9 ya explica cómo cargarlos (S3-04).
- Prueba estática `test_workflow_cd` en `backend/tests/test_despliegue.py`.

## Pruebas
- `pytest tests/test_despliegue.py`: 6 passed. `ruff check` ok; YAML válido.
- Ejecución verde real: pendiente hasta la fusión de prueba en S3-07.

## Decisiones
- D116 (ver `docs/DECISIONES.md`).

Resumen para cierre: CD por SSH al fusionar en main: el run 51028945149 (fusión de #59) terminó en success. La revisión corrigió el manejo de secretos y el humo con la IP (D116, D122).
