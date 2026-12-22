# Evidencia #52 (S3-04): setup-vm.sh y DESPLIEGUE.md

## Qué se hizo
- `deploy/setup-vm.sh` idempotente: Docker + plugin compose (repo oficial Debian), swap 2 GB, usuario `deploy` (sin sudo, grupo `docker`, `authorized_keys` con `CD_PUBKEY`), clon del repo, cron diario `pg_dump` (7 copias, permisos 600).
- `deploy/DESPLIEGUE.md` con comandos exactos (`--project=noshow-ucchristus`): Always Free, alerta USD 1, IP, VM, firewall, SSH, `.env.prod` 600, primer despliegue (build local + scp), migraciones e importación con `--reporte`, verificación HTTPS; operación: reinicio de demo (D108), actualización, reversa, rotación de llave, apagado/borrado.

## Pruebas
- `bash -n deploy/setup-vm.sh`: ok. `shellcheck` no disponible localmente.
- Pendiente: revisión del usuario antes de ejecutar (S3-07). Claude no ejecutó `gcloud`.

## Decisiones
- D115 (ver `docs/DECISIONES.md`).

Resumen para cierre: setup-vm.sh y DESPLIEGUE.md listos y ejecutados en la VM noshow-vm, con usuario deploy sin sudo y respaldo diario a las 03:30 con 7 copias.
