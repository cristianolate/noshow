"""Hook PostToolUse (Edit|Write|MultiEdit|NotebookEdit): registra cada archivo modificado por Claude.

Salida: docs/proceso/cambios.jsonl. Nunca bloquea. Omite los propios archivos de registro.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _comun import ahora, anexar_jsonl, leer_entrada, rama_actual, relativa, sprint_actual  # noqa: E402

e = leer_entrada()
entrada = e.get("tool_input", {}) or {}
ruta = entrada.get("file_path") or entrada.get("notebook_path") or ""
rel = relativa(ruta) if ruta else ""
if rel.startswith("docs/proceso/") and rel.endswith(".jsonl"):
    sys.exit(0)

anexar_jsonl(
    "cambios.jsonl",
    {
        "ts": ahora(),
        "sesion": e.get("session_id", ""),
        "sprint": sprint_actual(),
        "rama": rama_actual(),
        "herramienta": e.get("tool_name", ""),
        "archivo": rel,
        "agente": e.get("agent_type", "") or "principal",
    },
)
sys.exit(0)
