"""Verificación estática de los archivos de despliegue (S3-02; el humo real corre en CI, S3-03)."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def _txt(rel: str) -> str:
    return (RAIZ / rel).read_text(encoding="utf-8")


def test_dockerfile_multietapa_no_root():
    t = _txt("backend/Dockerfile")
    assert t.count("FROM python:3.11-slim") == 2
    assert "USER " in t and "USER root" not in t
    assert "--workers" in t and "app.main:app" in t


def test_compose_prod():
    t = _txt("docker-compose.prod.yml")
    for s in (
        "postgres:15-alpine",
        "caddy:2-alpine",
        "mem_limit: 300m",
        "pgdata",
        "caddy_data",
        "CLOCK_MODE: simulado",
        "./data:/data:ro",
        "./deploy/initdb",
    ):
        assert s in t
    assert "5432:" not in t and "8000:" not in t


def test_caddyfile_cabeceras():
    t = _txt("deploy/Caddyfile")
    for s in (
        "{$DOMINIO}",
        "Strict-Transport-Security",
        "X-Frame-Options",
        "-Server",
        "reverse_proxy backend:8000",
        "try_files {path} /index.html",
    ):
        assert s in t


def test_initdb_rol_no_superusuario():
    t = _txt("deploy/initdb/01-app.sh")
    assert "btree_gist" in t and "NOSUPERUSER" in t


def test_env_prod_ignorado_y_ejemplo_sin_secretos():
    assert ".env.prod" in _txt(".gitignore")
    t = _txt(".env.prod.example")
    for k in ("POSTGRES_PASSWORD", "APP_DB_USER", "APP_DB_PASSWORD", "DOMINIO", "CORS_ORIGINS"):
        assert k in t


def test_workflow_cd():
    t = _txt(".github/workflows/deploy.yml")
    assert "branches: [main]" in t and "workflow_dispatch" in t
    for s in (
        "npm run build",
        "rsync",
        "git pull --ff-only",
        "up -d --build",
        "alembic upgrade head",
        "/api/salud",
    ):
        assert s in t, s
    for s in ("VM_HOST", "VM_USER", "VM_SSH_KEY", "VM_KNOWN_HOSTS"):
        assert f"secrets.{s}" in t, s
    assert "StrictHostKeyChecking=no" not in t
    assert "curl -fsS" in t


def test_workflow_cd_no_interpola_secretos_en_run():
    """Revisión S3: los secretos van por `env:` del paso, nunca dentro del script `run`."""
    import re

    t = _txt(".github/workflows/deploy.yml")
    for bloque in re.findall(r"run: \|\n((?:\s{10}.*\n?)+)", t):
        assert "${{" not in bloque, bloque


def test_makefile_delgado_delega_en_tareas():
    """S3-06 / D112: cada objetivo del Makefile existe en tareas.py y se delega allí."""
    import re

    mk = _txt("Makefile")
    assert "python scripts/tareas.py $@" in mk
    objetivos = re.search(r"^\.PHONY:(.*)$", mk, re.M).group(1).split()
    tareas = _txt("scripts/tareas.py")
    for o in objetivos:
        assert f'@tarea("{o}")' in tareas, o
    assert "fhir-validate" in objetivos


def test_ci_tiene_job_fhir_con_java17():
    t = _txt(".github/workflows/ci.yml")
    assert "fhir-validate:" in t and 'java-version: "17"' in t
    assert "upload-artifact" in t and "build/fhir" in t


def test_humo_cd_funciona_con_ip_o_dominio():
    """Revisión S3 (medio): con VM_HOST=IP el certificado sslip.io exige el dominio (D121)."""
    t = _txt(".github/workflows/deploy.yml")
    assert "sslip.io" in t and "--resolve" in t
    assert "https://$VM_HOST/api/salud" not in t
    assert "https://$DOMINIO_HUMO/api/salud" in t


def test_dockerfile_confia_en_x_forwarded_for_de_caddy():
    """Revisión S3 (medio): sin esto, ip_origen de la auditoría sería la IP interna de Caddy."""
    t = _txt("backend/Dockerfile")
    assert "--proxy-headers" in t and "--forwarded-allow-ips" in t


def test_compose_no_interpola_la_contrasena_en_una_url():
    """D124: la contraseña no entra cruda en una URL; la app la codifica."""
    t = _txt("docker-compose.prod.yml")
    assert "DATABASE_URL" not in t and "DB_PASSWORD: ${APP_DB_PASSWORD}" in t


def test_respaldo_no_hace_source_de_env_prod():
    t = _txt("deploy/setup-vm.sh")
    assert ". ./.env.prod" not in t and "source .env.prod" not in t
    assert "leer_var POSTGRES_USER" in t


def test_limite_de_tasa_y_tope_de_cuerpo_d121():
    assert "RATE_LIMIT_POR_MIN" in _txt("docker-compose.prod.yml")
    assert "max_size" in _txt("deploy/Caddyfile")


def test_llave_del_cd_restringida_d125():
    assert "restrict" in _txt("deploy/setup-vm.sh")
    assert "grupo `docker`" in _txt("deploy/DESPLIEGUE.md")


def test_build_prod_sin_css_critico_inline_d126():
    """La CSP (`script-src 'self'`) bloquea el `onload` inline con que Angular carga el CSS."""
    import json

    conf = json.loads(_txt("frontend/angular.json"))
    prod = conf["projects"]["app"]["architect"]["build"]["configurations"]["production"]
    assert prod["optimization"]["styles"]["inlineCritical"] is False
    assert "script-src 'self'" in _txt("deploy/Caddyfile")

