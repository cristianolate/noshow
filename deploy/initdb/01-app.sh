#!/bin/sh
# Se ejecuta una sola vez al inicializar el volumen (como superusuario POSTGRES_USER).
# Crea el rol de aplicación NOSUPERUSER, dueño de la BD, y la extensión btree_gist (P9).
set -eu
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v app_user="$APP_DB_USER" -v app_pass="$APP_DB_PASSWORD" -v db="$POSTGRES_DB" <<'SQL'
CREATE ROLE :"app_user" LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD :'app_pass';
ALTER DATABASE :"db" OWNER TO :"app_user";
CREATE EXTENSION IF NOT EXISTS btree_gist;
GRANT ALL ON SCHEMA public TO :"app_user";
SQL
