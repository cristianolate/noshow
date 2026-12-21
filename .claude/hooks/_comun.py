"""Utilidades compartidas por los hooks (solo stdlib; compatible con Windows/Git Bash)."""

from __future__ import annotations

import datetime as _dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
PROCESO = RAIZ / "docs" / "proceso"

_SECRETOS = re.compile(
    r"(?i)(password|contrase[nñ]a|passwd|secret|token|api[_-]?key|authorization)\s*[:=]\s*\S+"
)


def leer_entrada() -> dict:
    try:
        datos = sys.stdin.buffer.read().decode("utf-8", errors="replace")
        return json.loads(datos) if datos.strip() else {}
    except Exception:
        return {}


def ahora() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def redactar(texto: str, limite: int = 4000) -> str:
    texto = _SECRETOS.sub(lambda m: m.group(1) + "=***", texto or "")
    return texto if len(texto) <= limite else texto[:limite] + " …[truncado]"


def rama_actual() -> str:
    try:
        r = subprocess.run(
            ["git", "branch", "--show-current"], cwd=RAIZ, capture_output=True, text=True, timeout=5
        )
        return r.stdout.strip()
    except Exception:
        return ""


def sprint_actual() -> str:
    estado = RAIZ / "docs" / "sprints" / "ESTADO.md"
    try:
        for linea in estado.read_text(encoding="utf-8").splitlines():
            if linea.lower().startswith("- sprint:"):
                return linea.split(":", 1)[1].strip()
    except Exception:
        pass
    return ""


def anexar_jsonl(nombre: str, registro: dict) -> None:
    PROCESO.mkdir(parents=True, exist_ok=True)
    with open(PROCESO / nombre, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")


def relativa(ruta: str) -> str:
    try:
        return Path(ruta).resolve().relative_to(RAIZ.resolve()).as_posix()
    except Exception:
        return str(ruta).replace("\\", "/")
