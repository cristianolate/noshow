# Despliegue en GCP (capa más económica)

Procedimiento de la spec §16.3 para el proyecto existente `noshow-ucchristus`. Quien ejecuta los comandos es el usuario; en el despliegue real de S3-07 los ejecutó Claude con aprobación explícita paso a paso (D118). Todo se corre desde Git Bash (o Cloud Shell) en tu equipo, salvo lo marcado «En la VM».

Resultado: `https://<ip-con-guiones>.sslip.io` con PostgreSQL 15, backend y Caddy (TLS automático) en una VM e2-micro. Datos 100 % ficticios.

## 0. Variables y verificaciones previas

```bash
export PROYECTO=noshow-ucchristus
export REGION=us-central1
export ZONA=us-central1-a
gcloud config set project $PROYECTO
gcloud auth list
gcloud projects describe $PROYECTO --format="value(projectId,lifecycleState)"
```

### 0.1 Condiciones Always Free vigentes

Abre https://cloud.google.com/free/docs/free-cloud-features y confirma, antes de crear recursos:

- 1 instancia **e2-micro** al mes, solo en `us-west1`, `us-central1` o `us-east1`.
- Disco estándar (pd-standard) de hasta 30 GB-mes.
- La IP externa de esa instancia no se cobra mientras esté asociada a una VM encendida (una IP reservada sin uso sí cuesta).
- Tráfico de salida: cuota gratuita limitada; confirmar el valor vigente.

Si algo cambió, detente y avisa antes de seguir.

### 0.2 Alerta de presupuesto de USD 1

```bash
gcloud billing accounts list
export CUENTA_FACTURACION=<ID_DE_LA_LISTA_ANTERIOR>
# Si el proyecto activo de gcloud no es noshow-ucchristus, agrega --billing-project=$PROYECTO
# y habilita antes: gcloud services enable billingbudgets.googleapis.com --project=$PROYECTO
gcloud billing budgets create \
  --billing-account=$CUENTA_FACTURACION \
  --display-name="noshow-alerta-1usd" \
  --budget-amount=1000CLP \   # la cuenta factura en CLP (≈ USD 1); con 1USD falla «invalid argument»
  --filter-projects=projects/$PROYECTO \
  --threshold-rule=percent=0.5 \
  --threshold-rule=percent=1.0
```

Si el comando `billing budgets` no está disponible, créalo en la consola: Facturación > Presupuestos y alertas > Crear presupuesto (USD 1, alertas al 50 % y 100 %, correo al administrador). La alerta avisa, no corta el gasto.

## 1. Red

```bash
gcloud services enable compute.googleapis.com --project=$PROYECTO

# IP externa estática (gratuita mientras esté asociada a la VM)
gcloud compute addresses create noshow-ip --region=$REGION --project=$PROYECTO

# Firewall 80/443 por tags (si no existe)
gcloud compute firewall-rules describe allow-http-https --project=$PROYECTO >/dev/null 2>&1 || \
gcloud compute firewall-rules create allow-http-https \
  --project=$PROYECTO --allow=tcp:80,tcp:443 \
  --target-tags=http-server,https-server --source-ranges=0.0.0.0/0
```

Anota la IP y calcula el dominio (puntos por guiones):

```bash
export IP=$(gcloud compute addresses describe noshow-ip --region=$REGION --project=$PROYECTO --format="value(address)")
export DOMINIO="${IP//./-}.sslip.io"
echo "$IP  $DOMINIO"        # p. ej. 34.123.45.67  34-123-45-67.sslip.io
```

## 2. VM

```bash
gcloud compute instances create noshow-vm \
  --project=$PROYECTO --zone=$ZONA \
  --machine-type=e2-micro \
  --image-family=debian-12 --image-project=debian-cloud \
  --boot-disk-size=30GB --boot-disk-type=pd-standard \
  --address=noshow-ip \
  --tags=http-server,https-server
```

El puerto 22 lo cubre la regla `default-allow-ssh` de la red `default`. Si no existe:
`gcloud compute firewall-rules create allow-ssh --project=$PROYECTO --allow=tcp:22`.

Prueba de SSH:

```bash
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="uname -a; free -m"
```

## 3. Llave SSH del CD (S3-05)

En tu equipo genera una llave **dedicada** (sin frase de paso, solo para el CD):

```bash
ssh-keygen -t ed25519 -N "" -C "noshow-cd" -f ~/.ssh/noshow_cd
cat ~/.ssh/noshow_cd.pub     # se usa en el paso 4 como CD_PUBKEY
```

La privada (`~/.ssh/noshow_cd`) va al secreto `VM_SSH_KEY` de GitHub (paso 9). Nunca se versiona.

**Restricción y riesgo residual (D125).** `setup-vm.sh` registra la llave con la opción `restrict` de `authorized_keys` (sin pty, sin reenvío de agente, X11 ni puertos). No se usa `command=` porque el CD ejecuta varios comandos y `rsync`, y un script forzado los rompería. El riesgo residual es que `deploy` pertenece al grupo `docker`, lo que equivale a root en la VM: quien obtenga la llave del CD puede ejecutar contenedores privilegiados. Mitigaciones: llave dedicada, secreto solo en GitHub, rotación (ver «Rotación de la llave SSH del CD») y VM con datos ficticios (D108). En una VM ya creada, agrega `restrict ` al inicio de la línea de `~/.ssh/authorized_keys` de `deploy`.

## 4. Preparar la VM con `setup-vm.sh`

El script es idempotente: instala Docker y el plugin compose, crea swap de 2 GB, el usuario `deploy` (sin sudo, grupo `docker`, con la llave del CD en `authorized_keys`), clona el repositorio en `/home/deploy/noshow` y deja un cron diario de `pg_dump` (conserva 7, permisos 600).

```bash
export CD_PUBKEY="$(cat ~/.ssh/noshow_cd.pub)"
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo apt-get update -y && sudo apt-get install -y git && sudo rm -rf /tmp/noshow-setup && git clone --depth 1 --branch main https://github.com/cristianolate/noshow.git /tmp/noshow-setup"
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo CD_PUBKEY='$CD_PUBKEY' bash /tmp/noshow-setup/deploy/setup-vm.sh"
```

Verifica:

```bash
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo -u deploy docker ps; swapon --show; sudo crontab -u deploy -l; id deploy"
```

Debe verse Docker sin errores, `/swapfile` de 2G, la línea de cron y `deploy` sin el grupo `sudo`.

> Mientras el sprint no esté fusionado, `deploy/` y `docker-compose.prod.yml` solo existen en `sprint-3-docs-deploy`: usa `--branch sprint-3-docs-deploy` en el clon de `/tmp` y, tras `setup-vm.sh`, `sudo -u deploy git -C /home/deploy/noshow checkout -B sprint-3-docs-deploy origin/sprint-3-docs-deploy`. Después de fusionar, vuelve a `main` (`git checkout main && git pull --ff-only`) para que el CD funcione (D118).

> Si el repositorio es privado, el clon HTTPS fallará: usa un token de solo lectura en `REPO_URL` o haz público el repositorio.

## 5. `.env.prod` en la VM

Genera contraseñas fuertes y crea el archivo con permisos 600 (nunca se versiona):

```bash
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo -u deploy bash -c '
set -e
cd /home/deploy/noshow
umask 077
cat > .env.prod <<ENV
POSTGRES_USER=postgres_admin
POSTGRES_PASSWORD=\$(openssl rand -hex 24)
POSTGRES_DB=noshow
APP_DB_USER=noshow_app
APP_DB_PASSWORD=\$(openssl rand -hex 24)
DOMINIO=$DOMINIO
CORS_ORIGINS=https://$DOMINIO
ENV
chmod 600 .env.prod
ls -l .env.prod
'"
```

Las contraseñas quedan solo en la VM. La app arma la URL de la BD por partes y codifica la contraseña (D124), así que puede llevar cualquier carácter; el respaldo lee solo `POSTGRES_USER` y `POSTGRES_DB` de `.env.prod`, sin ejecutarlo. Si prefieres definirlas tú, copia `.env.prod.example` a `.env.prod` y edita los valores `CAMBIAR_*` con `nano`.

## 6. Primer despliegue manual

### 6.1 Frontend: build local y `scp`

Angular no se compila en la e2-micro.

```bash
cd frontend
npm ci
npm run build            # genera frontend/www
cd ..
gcloud compute scp --recurse frontend/www/* deploy@noshow-vm:/home/deploy/noshow/frontend/www/ \
  --zone=$ZONA --project=$PROYECTO
```

En Windows/Git Bash `pscp` no copia directorios y convierte rutas `/tmp/...`. Camino probado: `tar -czf www.tgz -C frontend/www .`, `gcloud compute scp www.tgz noshow-vm:www.tgz`, y en la VM `sudo tar -xzf ~/www.tgz -C /home/deploy/noshow/frontend/www && sudo chown -R deploy:deploy /home/deploy/noshow/frontend/www`.

Si `gcloud compute scp` no puede entrar como `deploy`, copia con tu usuario de gcloud a `/tmp/www` y mueve con `sudo cp -r /tmp/www/* /home/deploy/noshow/frontend/www/ && sudo chown -R deploy:deploy /home/deploy/noshow/frontend/www`.

### 6.2 Levantar el compose

```bash
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo -u deploy bash -c 'cd /home/deploy/noshow && docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build && docker compose -f docker-compose.prod.yml ps'"
```

La primera construcción tarda varios minutos; la swap evita que se agote la memoria.

### 6.3 Migraciones e importación

`data/` va montado de solo lectura en `/data`, por eso el reporte se escribe en `/tmp`. `--reset` hace `downgrade base` + `upgrade head` antes de importar.

```bash
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo -u deploy bash -c 'cd /home/deploy/noshow && docker compose -f docker-compose.prod.yml --env-file .env.prod exec -T backend alembic upgrade head && docker compose -f docker-compose.prod.yml --env-file .env.prod exec -T backend python -m app.cli importar --dir /data --reset --reporte /tmp/reporte_importacion.json'"
```

Revisa el resumen impreso: filas importadas y rechazadas por tabla.

## 7. Verificación HTTPS

```bash
curl -i https://$DOMINIO/api/salud          # 200 y JSON de salud
curl -sI https://$DOMINIO/ | head -n 12     # 200, cabeceras de seguridad, sin Server
```

Abre `https://$DOMINIO` en el navegador: la SPA carga y la agenda muestra datos. El certificado lo emite Caddy en la primera visita (puede tardar un minuto; requiere 80/443 abiertos). Anota la URL en el README.

## 8. Respaldo

El cron diario (03:30) ejecuta `/usr/local/bin/noshow-respaldo.sh` y guarda `~/respaldos/noshow-AAAA-MM-DD.sql.gz` (permisos 600, se conservan 7). Prueba manual:

```bash
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo -u deploy /usr/local/bin/noshow-respaldo.sh; ls -l /home/deploy/respaldos"
```

Restaurar (en la VM, como `deploy`, desde `/home/deploy/noshow`; reemplaza datos actuales):

```bash
gunzip -c ~/respaldos/noshow-AAAA-MM-DD.sql.gz | docker compose -f docker-compose.prod.yml --env-file .env.prod exec -T db psql -U postgres_admin -d noshow
```

## 9. Secretos de GitHub para el CD (S3-05)

En el repositorio: Settings > Secrets and variables > Actions > New repository secret:

| Secreto | Valor |
|---|---|
| `VM_HOST` | la IP estática (`$IP`) |
| `VM_USER` | `deploy` |
| `VM_SSH_KEY` | contenido de `~/.ssh/noshow_cd` (llave privada) |
| `VM_KNOWN_HOSTS` | salida de `ssh-keyscan -t ed25519 $IP` |

## Operación

### Reinicio de la demo (D108)

El sitio no tiene protección delante: cualquiera puede cambiar el reloj o los datos. Para devolver la demo al estado inicial (datos y reloj):

```bash
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo -u deploy bash -c 'cd /home/deploy/noshow && docker compose -f docker-compose.prod.yml --env-file .env.prod exec -T backend python -m app.cli importar --dir /data --reset --reporte /tmp/reporte_importacion.json'"
```

### Actualización

Normalmente la hace el CD al fusionar en `main`. A mano:

```bash
# 1. Front nuevo (local)
cd frontend && npm ci && npm run build && cd ..
gcloud compute scp --recurse frontend/www/* deploy@noshow-vm:/home/deploy/noshow/frontend/www/ --zone=$ZONA --project=$PROYECTO
# 2. Backend y migraciones (VM)
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo -u deploy bash -c 'cd /home/deploy/noshow && git pull --ff-only && docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build && docker compose -f docker-compose.prod.yml --env-file .env.prod exec -T backend alembic upgrade head'"
curl -fsS https://$DOMINIO/api/salud
```

### Reversa

```bash
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo -u deploy git -C /home/deploy/noshow log --oneline -n 5"
# Elige el commit bueno (<SHA>) y vuelve a él:
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="sudo -u deploy bash -c 'cd /home/deploy/noshow && git checkout <SHA> && docker compose -f docker-compose.prod.yml --env-file .env.prod up -d --build'"
```

Si el commit malo trajo una migración, antes de reconstruir ejecuta `alembic downgrade -1` con el backend actual o restaura el respaldo (sección 8). El frontend se revierte compilando el commit bueno y copiando `www`. Para volver a seguir `main`: `git checkout main && git pull --ff-only`.

### Rotación de la llave SSH del CD

```bash
ssh-keygen -t ed25519 -N "" -C "noshow-cd" -f ~/.ssh/noshow_cd_nueva
# Reemplaza la llave vieja en la VM (deja solo la nueva):
export NUEVA_PUB="$(cat ~/.ssh/noshow_cd_nueva.pub)"
gcloud compute ssh noshow-vm --zone=$ZONA --project=$PROYECTO --command="echo '$NUEVA_PUB' | sudo tee /home/deploy/.ssh/authorized_keys >/dev/null && sudo chmod 600 /home/deploy/.ssh/authorized_keys && sudo chown deploy:deploy /home/deploy/.ssh/authorized_keys"
# Actualiza el secreto VM_SSH_KEY en GitHub con ~/.ssh/noshow_cd_nueva y dispara el CD (workflow_dispatch) para comprobar.
rm -f ~/.ssh/noshow_cd ~/.ssh/noshow_cd.pub
```

### Apagado y borrado de recursos

Detener (conserva disco e IP; una IP reservada sin VM encendida puede cobrar):

```bash
gcloud compute instances stop noshow-vm --zone=$ZONA --project=$PROYECTO
```

Borrado total (irreversible; respalda antes lo que quieras conservar):

```bash
gcloud compute instances delete noshow-vm --zone=$ZONA --project=$PROYECTO --delete-disks=all
gcloud compute addresses delete noshow-ip --region=$REGION --project=$PROYECTO
gcloud compute firewall-rules delete allow-http-https --project=$PROYECTO
gcloud billing budgets list --billing-account=$CUENTA_FACTURACION     # borra la alerta si ya no aplica
```

## Problemas frecuentes

- Caddy no emite certificado: revisa `docker compose ... logs web`; confirma 80/443 abiertos y que `DOMINIO` coincide con la IP actual.
- `backend` se reinicia: `docker compose ... logs backend`; suele ser `DATABASE_URL` o la BD aún iniciando.
- Poca memoria al construir: confirma `swapon --show` y reintenta `up -d --build`.
- Cambió la IP (se recreó la VM): actualiza `DOMINIO` y `CORS_ORIGINS` en `.env.prod` y recrea con `up -d`.
