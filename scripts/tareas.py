"""Ejecutor de tareas multiplataforma (reemplaza a `make` en Windows/Git Bash sin WSL).

Uso:  python scripts/tareas.py <objetivo>      ·   python scripts/tareas.py ayuda
Equivale a los objetivos de la spec §15.4, adaptados a PostgreSQL local (sin Docker).
Los sprints completan o ajustan estos objetivos a medida que existe el código (issue S1-01 y S2-01).
"""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BACK = RAIZ / "backend"
FRONT = RAIZ / "frontend"
WIN = os.name == "nt"
VENV_PY = BACK / ".venv" / ("Scripts/python.exe" if WIN else "bin/python")


def correr(cmd: list[str] | str, cwd: Path = RAIZ) -> None:
    print(f"$ {cmd if isinstance(cmd, str) else ' '.join(cmd)}  (en {cwd.relative_to(RAIZ) if cwd != RAIZ else '.'})")
    r = subprocess.run(cmd, cwd=cwd, shell=isinstance(cmd, str))
    if r.returncode != 0:
        sys.exit(r.returncode)


def py() -> str:
    if not VENV_PY.exists():
        sys.exit("No existe backend/.venv: ejecuta primero `python scripts/tareas.py backend-install`")
    return str(VENV_PY)


def npm() -> str:
    return shutil.which("npm.cmd" if WIN else "npm") or "npm"


def env_bd() -> dict[str, str]:
    """Lee POSTGRES_* desde .env (raíz) sin exponer valores en pantalla."""
    valores = {}
    archivo = RAIZ / ".env"
    if archivo.exists():
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            if "=" in linea and not linea.lstrip().startswith("#"):
                k, v = linea.split("=", 1)
                valores[k.strip()] = v.strip()
    return valores


TAREAS = {}


def tarea(nombre: str):
    def deco(f):
        TAREAS[nombre] = f
        return f
    return deco


@tarea("db-crear")
def db_crear():
    """Crea el rol y las BD noshow, noshow_test y noshow_test_importacion con btree_gist (D59)."""
    e = env_bd()
    usuario, bd = e.get("POSTGRES_USER", "noshow"), e.get("POSTGRES_DB", "noshow")
    clave = e.get("POSTGRES_PASSWORD", "noshow_dev")
    entorno = {**os.environ, "PGPASSWORD": e.get("POSTGRES_ADMIN_PASSWORD", os.environ.get("PGPASSWORD", ""))}
    admin = e.get("POSTGRES_ADMIN_USER", "postgres")

    def psql(sql: str, base: str = "postgres") -> str:
        r = subprocess.run(
            ["psql", "-U", admin, "-h", "localhost", "-d", base, "-tA", "-v", "ON_ERROR_STOP=1", "-c", sql],
            env=entorno, capture_output=True, text=True,
        )
        if r.returncode != 0:
            sys.exit(f"psql falló ({sql.split()[0]} {base}): {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else 'sin detalle'}")
        return r.stdout.strip()

    if not psql(f"SELECT 1 FROM pg_roles WHERE rolname='{usuario}'"):
        psql(f"CREATE ROLE {usuario} LOGIN PASSWORD '{clave}'")
        print(f"rol {usuario}: creado")
    else:
        psql(f"ALTER ROLE {usuario} LOGIN PASSWORD '{clave}'")
        print(f"rol {usuario}: contraseña sincronizada con .env")
    for nombre in (bd, f"{bd}_test", f"{bd}_test_importacion"):
        if psql(f"SELECT 1 FROM pg_database WHERE datname='{nombre}'"):
            print(f"{nombre}: ya existe")
        else:
            psql(f"CREATE DATABASE {nombre} OWNER {usuario}")
            print(f"{nombre}: creada")
        psql("CREATE EXTENSION IF NOT EXISTS btree_gist", nombre)


@tarea("backend-install")
def backend_install():
    """Crea backend/.venv e instala el backend con extras dev."""
    if not VENV_PY.exists():
        correr([sys.executable, "-m", "venv", ".venv"], BACK)
    correr([str(VENV_PY), "-m", "pip", "install", "-e", ".[dev]"], BACK)


@tarea("migrate")
def migrate():
    correr([py(), "-m", "alembic", "upgrade", "head"], BACK)


@tarea("import")
def importar():
    correr([py(), "-m", "app.cli", "importar", "--dir", "../data", "--reset"], BACK)


@tarea("api")
def api():
    puerto = os.environ.get("NOSHOW_API_PORT", "8000")
    with socket.socket() as s:
        if s.connect_ex(("127.0.0.1", int(puerto))) == 0:
            sys.exit(
                f"El puerto {puerto} ya está en uso por otro programa. Elige otro y reintenta:\n"
                "  export NOSHOW_API_PORT=8001   # Git Bash\n"
                "  python scripts/tareas.py api\n"
                "(y el mismo valor al correr `tareas.py front` y `demo`)."
            )
    correr([py(), "-m", "uvicorn", "app.main:app", "--reload", "--port", puerto], BACK)


@tarea("test")
def test():
    correr([sys.executable, str(RAIZ / "scripts/resumen_pruebas.py"), "--", py(), "-m", "pytest", "-m", "not rendimiento", "--cov=app"], BACK)
    # Umbral S2-16 (§14.1): >= 85 % en dominio y servicios (D91)
    correr([py(), "-m", "coverage", "report", "--include=app/dominio/*,app/servicios/*", "--fail-under=85"], BACK)


@tarea("test-perf")
def test_perf():
    correr([sys.executable, str(RAIZ / "scripts/resumen_pruebas.py"), "--", py(), "-m", "pytest", "-m", "rendimiento"], BACK)


@tarea("front-install")
def front_install():
    """Instala las dependencias del frontend (npm ci)."""
    correr([npm(), "ci"], FRONT)


@tarea("front")
def front():
    """Levanta el frontend en modo desarrollo (npm start)."""
    correr([npm(), "start"], FRONT)


@tarea("test-front")
def test_front():
    """Corre las pruebas unitarias del frontend (Vitest vía `ng test --no-watch`, D30/D35)."""
    correr([sys.executable, str(RAIZ / "scripts/resumen_pruebas.py"), "--", npm(), "run", "test:unit"], FRONT)


@tarea("build-front")
def build_front():
    """Compila el frontend para producción (npm run build)."""
    correr([npm(), "run", "build"], FRONT)


@tarea("lint")
def lint():
    if VENV_PY.exists():
        correr([py(), "-m", "ruff", "check", "."], BACK)
        correr([py(), "-m", "ruff", "format", "--check", "."], BACK)
    if (FRONT / "package.json").exists():
        correr([npm(), "run", "lint", "--if-present"], FRONT)


@tarea("fhir-validate")
def fhir_validate():
    """Valida un recurso de cada tipo con el validador HL7 (requiere Java 17 y la API levantada, H14)."""
    correr([sys.executable, str(RAIZ / "scripts/fhir_validar.py")])


@tarea("demo")
def demo():
    """Recorre el guion D27 contra la API real (requiere `api` levantada e `import`)."""
    correr([sys.executable, str(RAIZ / "scripts/demo_d27.py")])


@tarea("bitacora")
def bitacora():
    correr([sys.executable, str(RAIZ / "scripts/bitacora.py")])


@tarea("ayuda")
def ayuda():
    for nombre, f in TAREAS.items():
        print(f"  {nombre:16} {(f.__doc__ or '').strip()}")


if __name__ == "__main__":
    objetivo = sys.argv[1] if len(sys.argv) > 1 else "ayuda"
    if objetivo not in TAREAS:
        sys.exit(f"Objetivo desconocido: {objetivo}. Usa `python scripts/tareas.py ayuda`.")
    TAREAS[objetivo]()
