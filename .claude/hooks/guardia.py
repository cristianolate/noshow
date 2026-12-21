"""Hook PreToolUse: protege ramas, datos y tokens.

Bloquea (exit 2, el motivo vuelve a Claude por stderr):
- Lectura de carpetas pesadas o generadas (node_modules, .venv, www, dist, locks…) → ahorro de tokens.
- Edición de data/ y ESPECIFICACION.md (deben quedar sin modificar).
- Lectura de .env reales (no .env.example).
- Commits/push sobre main, push --force, merge de PR, borrado de repo o ramas remotas.
- Comandos gcloud que crean, borran o cambian recursos (los ejecuta el usuario).
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _comun import leer_entrada, rama_actual, relativa  # noqa: E402

PESADAS = re.compile(
    r"(^|/)(node_modules|\.venv|venv|frontend/www|www|dist|\.angular|htmlcov|__pycache__|\.pytest_cache|build/fhir)(/|$)"
    r"|(^|/)(package-lock\.json|yarn\.lock|pnpm-lock\.yaml|poetry\.lock|uv\.lock)$"
)
PROTEGIDAS = re.compile(r"^(data/|ESPECIFICACION\.md$)")
ENV_REAL = re.compile(r"(^|/)\.env(\.[^/]*)?$")

BASH_PROHIBIDOS = [
    (r"\bgit\s+push\b.*\s(-f|--force)(\s|$)", "push forzado prohibido"),
    (r"\bgit\s+push\b.*\b(origin\s+)?main\b", "no se hace push a main: usa la rama del sprint y un PR"),
    (r"\bgh\s+pr\s+merge\b", "los PR los fusiona el usuario"),
    (r"\bgh\s+repo\s+delete\b", "operación destructiva"),
    (r"\bgit\s+push\b.*\s--delete\b|\bgit\s+push\b.*\s:\S+", "no borrar ramas remotas"),
    (r"\bgit\s+reset\s+--hard\b", "reset --hard bloqueado; pide confirmación al usuario"),
    (r"\brm\s+-rf?\s+(/|~|\.|\*)(\s|$)", "borrado masivo bloqueado"),
    (r"\bgcloud\b.*\b(create|delete|update|resize|set-iam-policy|add-iam-policy-binding)\b",
     "los recursos de GCP los crea o cambia el usuario (comandos en deploy/DESPLIEGUE.md)"),
    (r"\b(cat|type|less|more|head|tail)\b[^|;&]*\.env(\s|$)", "no leer .env reales"),
]


def bloquear(motivo: str) -> None:
    print(f"Bloqueado por .claude/hooks/guardia.py: {motivo}", file=sys.stderr)
    sys.exit(2)


e = leer_entrada()
herramienta = e.get("tool_name", "")
entrada = e.get("tool_input", {}) or {}

if herramienta in {"Read", "Edit", "Write", "MultiEdit", "NotebookEdit"}:
    ruta = entrada.get("file_path") or entrada.get("notebook_path") or ""
    rel = relativa(ruta)
    if herramienta == "Read":
        if PESADAS.search(rel):
            bloquear(f"'{rel}' es generado o pesado; usa Grep/Glob o el subagente Explore")
        if ENV_REAL.search(rel) and not rel.endswith(".env.example"):
            bloquear("no se leen archivos .env reales")
    else:
        if PROTEGIDAS.match(rel):
            bloquear(f"'{rel}' debe quedar sin modificar (datos del desafío / fuente de verdad)")

elif herramienta == "Bash":
    cmd = entrada.get("command", "")
    for patron, motivo in BASH_PROHIBIDOS:
        if re.search(patron, cmd):
            bloquear(motivo)
    if re.search(r"\bgit\s+(commit|merge|rebase)\b", cmd) and rama_actual() == "main":
        bloquear("estás en main: cambia a la rama del sprint antes de hacer commit")

sys.exit(0)
