"""Hook UserPromptSubmit: registra cada solicitud del usuario a Claude Code.

Salida: docs/proceso/prompts.jsonl (una línea JSON por solicitud). Nunca bloquea.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _comun import ahora, anexar_jsonl, leer_entrada, rama_actual, redactar, sprint_actual  # noqa: E402

e = leer_entrada()
prompt = e.get("prompt", "")
anexar_jsonl(
    "prompts.jsonl",
    {
        "ts": ahora(),
        "sesion": e.get("session_id", ""),
        "sprint": sprint_actual(),
        "rama": rama_actual(),
        "modo": e.get("permission_mode", ""),
        "es_comando": prompt.strip().startswith("/"),
        "prompt": redactar(prompt),
    },
)
sys.exit(0)
