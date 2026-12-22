#!/usr/bin/env bash
# Preparación de la VM e2-micro (Debian 12). Idempotente: se puede ejecutar varias veces.
# Uso (con el usuario de gcloud, que tiene sudo):
#   sudo CD_PUBKEY="ssh-ed25519 AAAA... noshow-cd" bash deploy/setup-vm.sh
# Variables opcionales: REPO_URL, APP_DIR, SWAP_GB, CD_PUBKEY.
set -euo pipefail

REPO_URL="${REPO_URL:-https://github.com/cristianolate/noshow.git}"
DEPLOY_USER="deploy"
APP_DIR="${APP_DIR:-/home/${DEPLOY_USER}/noshow}"
SWAP_GB="${SWAP_GB:-2}"
CD_PUBKEY="${CD_PUBKEY:-}"
BACKUP_DIR="/home/${DEPLOY_USER}/respaldos"

if [ "$(id -u)" -ne 0 ]; then
  echo "Ejecuta con sudo: sudo bash deploy/setup-vm.sh" >&2
  exit 1
fi

echo "==> 1/6 Docker y plugin compose"
if ! command -v docker >/dev/null 2>&1 || ! docker compose version >/dev/null 2>&1; then
  apt-get update -y
  apt-get install -y ca-certificates curl gnupg git
  install -m 0755 -d /etc/apt/keyrings
  if [ ! -f /etc/apt/keyrings/docker.asc ]; then
    curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
    chmod a+r /etc/apt/keyrings/docker.asc
  fi
  . /etc/os-release
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian ${VERSION_CODENAME} stable" \
    > /etc/apt/sources.list.d/docker.list
  apt-get update -y
  apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi
systemctl enable --now docker
apt-get install -y git >/dev/null

echo "==> 2/6 Swap de ${SWAP_GB} GB"
if ! swapon --show=NAME --noheadings | grep -q '^/swapfile$'; then
  if [ ! -f /swapfile ]; then
    fallocate -l "${SWAP_GB}G" /swapfile
    chmod 600 /swapfile
    mkswap /swapfile
  fi
  swapon /swapfile
fi
grep -q '^/swapfile ' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
sysctl -q vm.swappiness=10
echo 'vm.swappiness=10' > /etc/sysctl.d/99-noshow.conf

echo "==> 3/6 Usuario ${DEPLOY_USER} (sin sudo, grupo docker)"
id "${DEPLOY_USER}" >/dev/null 2>&1 || adduser --disabled-password --gecos "" "${DEPLOY_USER}"
gpasswd -d "${DEPLOY_USER}" sudo >/dev/null 2>&1 || true
usermod -aG docker "${DEPLOY_USER}"
install -d -m 700 -o "${DEPLOY_USER}" -g "${DEPLOY_USER}" "/home/${DEPLOY_USER}/.ssh"
AK="/home/${DEPLOY_USER}/.ssh/authorized_keys"
touch "${AK}"
if [ -n "${CD_PUBKEY}" ]; then
  # D125: `restrict` desactiva pty, reenvíos (agente, X11, puertos) y ~/.ssh/rc; el CD solo usa
  # comandos y rsync, así que no necesita `command=` (rompería rsync). Riesgo residual: docker ≈ root.
  LINEA_CD="restrict ${CD_PUBKEY#restrict }"
  grep -qxF "${LINEA_CD}" "${AK}" || { grep -vxF "${CD_PUBKEY}" "${AK}" > "${AK}.nuevo" || true; \
    cat "${AK}.nuevo" > "${AK}"; rm -f "${AK}.nuevo"; echo "${LINEA_CD}" >> "${AK}"; }
else
  echo "    (sin CD_PUBKEY: agrega la llave pública del CD a ${AK} después)"
fi
chown "${DEPLOY_USER}:${DEPLOY_USER}" "${AK}"
chmod 600 "${AK}"

echo "==> 4/6 Clon del repositorio en ${APP_DIR}"
if [ -d "${APP_DIR}/.git" ]; then
  sudo -u "${DEPLOY_USER}" git -C "${APP_DIR}" pull --ff-only
else
  sudo -u "${DEPLOY_USER}" git clone "${REPO_URL}" "${APP_DIR}"
fi
install -d -m 755 -o "${DEPLOY_USER}" -g "${DEPLOY_USER}" "${APP_DIR}/frontend/www"

echo "==> 5/6 Respaldo diario pg_dump (conserva 7, permisos 600)"
install -d -m 700 -o "${DEPLOY_USER}" -g "${DEPLOY_USER}" "${BACKUP_DIR}"
cat > /usr/local/bin/noshow-respaldo.sh <<SCRIPT
#!/usr/bin/env bash
# Respaldo diario de PostgreSQL (generado por setup-vm.sh).
set -euo pipefail
umask 077
cd "${APP_DIR}"
# D124: no se hace `source` de .env.prod (valores con $, espacios o comillas); se leen solo 2 variables.
leer_var() { sed -n "s/^\$1=//p" .env.prod | head -n 1; }
POSTGRES_USER="\$(leer_var POSTGRES_USER)"
POSTGRES_DB="\$(leer_var POSTGRES_DB)"
archivo="${BACKUP_DIR}/noshow-\$(date +%F).sql.gz"
docker compose -f docker-compose.prod.yml --env-file .env.prod exec -T db \\
  pg_dump -U "\${POSTGRES_USER}" "\${POSTGRES_DB}" | gzip > "\${archivo}.tmp"
mv "\${archivo}.tmp" "\${archivo}"
chmod 600 "\${archivo}"
ls -1t "${BACKUP_DIR}"/noshow-*.sql.gz | tail -n +8 | xargs -r rm -f
SCRIPT
chmod 755 /usr/local/bin/noshow-respaldo.sh
echo "30 3 * * * /usr/local/bin/noshow-respaldo.sh >> ${BACKUP_DIR}/respaldo.log 2>&1" \
  | crontab -u "${DEPLOY_USER}" -

echo "==> 6/6 Listo"
echo "Siguiente: crear ${APP_DIR}/.env.prod (permisos 600) y levantar el compose (ver deploy/DESPLIEGUE.md)."
