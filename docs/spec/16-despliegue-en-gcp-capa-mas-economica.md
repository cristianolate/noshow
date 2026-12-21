## 16. Despliegue en GCP (capa más económica)

**Decisión:** una VM **Compute Engine e2-micro** del nivel *Always Free* (regiones elegibles de EE. UU.; usar `us-central1`), con Docker Compose ejecutando PostgreSQL 15, el backend y Caddy. Motivo: Cloud SQL no tiene nivel gratuito permanente; Cloud Run + Cloud SQL tendría costo mensual. El nivel gratuito de Compute Engine incluye una e2-micro al mes y no cobra la IP externa de esa instancia; confirmar condiciones vigentes en https://cloud.google.com/free/docs/free-cloud-features antes de crear recursos.

### 16.1 Recursos

| Recurso | Configuración |
|---|---|
| VM | `e2-micro`, `us-central1-a`, Debian 12, disco **pd-standard 30 GB** (dentro del límite gratuito) |
| Red | IP externa estática reservada en la misma región; reglas de firewall `allow-http` (80) y `allow-https` (443) mediante tags |
| Dominio | `<ip-con-guiones>.sslip.io` (p. ej., `34-123-45-67.sslip.io`), resuelve a la IP sin comprar dominio |
| TLS | Caddy (Let's Encrypt automático) |

### 16.2 `docker-compose.prod.yml`

- `db`: `postgres:15-alpine`, sin puerto publicado, volumen `pgdata`, `command: postgres -c shared_buffers=64MB -c max_connections=20 -c work_mem=4MB`, `mem_limit: 300m`.
- `backend`: build `backend/`, `uvicorn ... --workers 1`, `CLOCK_MODE=simulado`, `mem_limit: 300m`, sin puerto publicado.
- `web`: `caddy:2-alpine`, puertos 80/443, volúmenes `./frontend/www:/srv`, `./deploy/Caddyfile:/etc/caddy/Caddyfile`, `caddy_data`.

`deploy/Caddyfile`:
```
{$DOMINIO} {
  encode gzip
  header {
    Strict-Transport-Security "max-age=31536000"
    X-Content-Type-Options "nosniff"
    Referrer-Policy "no-referrer"
    X-Frame-Options "DENY"
    Content-Security-Policy "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'"
    -Server
  }
  handle /api/* { reverse_proxy backend:8000 }
  handle {
    root * /srv
    try_files {path} /index.html
    file_server
  }
}
```

### 16.3 Procedimiento (documentar en `deploy/DESPLIEGUE.md` con comandos exactos)

1. `gcloud compute addresses create noshow-ip --region=us-central1`
2. `gcloud compute instances create noshow-vm --zone=us-central1-a --machine-type=e2-micro --image-family=debian-12 --image-project=debian-cloud --boot-disk-size=30GB --boot-disk-type=pd-standard --address=noshow-ip --tags=http-server,https-server`
3. `gcloud compute firewall-rules create allow-http-https --allow=tcp:80,tcp:443 --target-tags=http-server,https-server` (si no existen).
4. `gcloud compute ssh noshow-vm` y ejecutar `deploy/setup-vm.sh`: instala Docker + plugin compose, crea **swap de 2 GB** (la VM tiene 1 GB de RAM), clona el repositorio.
5. **Construir el frontend localmente** (`npm run build`; Angular no debe compilarse en la e2-micro) y copiar `frontend/www` con `gcloud compute scp --recurse`.
6. En la VM: crear `.env.prod` (contraseña fuerte de PostgreSQL, `DOMINIO=<ip>.sslip.io`), `docker compose -f docker-compose.prod.yml up -d --build`.
7. `docker compose -f docker-compose.prod.yml exec backend python -m app.cli importar --dir /data --reset` (montar `data/` en el contenedor como solo lectura).
8. Verificar `https://<ip>.sslip.io/api/salud` y la SPA; anotar la URL en el README.
9. Actualizaciones: `git pull` + rebuild del backend + nuevo `www` + `alembic upgrade head`.

Respaldo opcional: cron diario `pg_dump` a archivo local en la VM (conservar 7).

---

