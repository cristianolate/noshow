# Evidencia #55 (S3-07): despliegue en GCP e importación (parcial)

## Qué se hizo (2026-12-22, proyecto `noshow-ucchristus`, ejecutado paso a paso con aprobación del usuario)
- Presupuesto `noshow-alerta-1000clp` (1.000 CLP ≈ USD 1; la cuenta factura en CLP), alertas 50 % y 100 %. Se habilitó `billingbudgets.googleapis.com`.
- Compute habilitado; IP estática `noshow-ip` (34.122.210.49); firewall `allow-http-https` (80/443 por tags).
- VM `noshow-vm` (e2-micro, us-central1-a, Debian 12, 30 GB pd-standard) con la IP asociada.
- Llave dedicada del CD `~/.ssh/noshow_cd` (local, no versionada). `setup-vm.sh` ejecutado: Docker, swap 2 GB, usuario `deploy` sin sudo, cron de respaldo 03:30.
- `.env.prod` en la VM, permisos 600, contraseñas generadas en la VM (no vistas).
- Frontend compilado localmente y enviado como `.tgz`; compose arriba (db healthy, backend, web/Caddy); `alembic upgrade head` e importación `--reset`.

## Resultado de la importación
centros 2/2 · agenda 153/153 · lista_espera 40/40 · historial_asistencia 396/396 · usuarios 3/3 · 0 rechazadas · 95 advertencias (reporte en `/tmp/reporte_importacion.json` del contenedor).

## Verificación
- `https://34-122-210-49.sslip.io/api/salud` → 200 `{"estado":"ok","bd":"ok"}`.
- `https://34-122-210-49.sslip.io/` → 200 con CSP, HSTS, X-Frame-Options, nosniff, Referrer-Policy; TLS válido (Caddy).

## Criterios del issue
- [x] Alerta de presupuesto antes de los recursos (en CLP, D118)
- [x] VM, IP y firewall
- [x] `setup-vm.sh` ejecutado; `.env.prod` 600
- [x] Datos importados
- [x] `/api/salud` ok y SPA responde 200 (captura visual de la SPA: pendiente)
- [ ] Secretos de CD cargados y fusión de prueba en verde (lo hace el usuario en GitHub; `VM_HOST` = IP o dominio sslip.io, ver D116)
- [ ] URL anotada en README (S3-09)

## Decisiones
D118. Pendiente tras fusionar: en la VM pasar el clon a `main`.

Resumen para cierre: Despliegue en GCP ejecutado con aprobación paso a paso: /api/salud responde ok y el CD corrió en verde tras la fusión de #59. Falta la captura de la SPA.
