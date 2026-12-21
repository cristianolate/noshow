"""Hook PostToolUse (Edit|Write|MultiEdit): formatea archivos Python con ruff si está disponible.

Silencioso: solo informa a Claude (stderr + exit 2) si quedan errores de lint que ruff no pudo arreglar,
para que los corrija en el mismo turno. Si ruff no está instalado, no hace nada.
"""

import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _comun import RAIZ, leer_entrada  # noqa: E402

e = leer_entrada()
ruta = (e.get("tool_input", {}) or {}).get("file_path", "")
if not ruta.endswith(".py"):
    sys.exit(0)

ruff = shutil.which("ruff") or shutil.which("ruff.exe")
if not ruff:
    venv = RAIZ / "backend" / ".venv" / ("Scripts" if sys.platform == "win32" else "bin")
    candidato = next((p for p in venv.glob("ruff*")), None)
    ruff = str(candidato) if candidato else None
if not ruff:
    sys.exit(0)

subprocess.run([ruff, "format", "--quiet", ruta], cwd=RAIZ, capture_output=True)
r = subprocess.run(
    [ruff, "check", "--fix", "--quiet", "--output-format", "concise", ruta],
    cwd=RAIZ, capture_output=True, text=True,
)
if r.returncode != 0 and r.stdout.strip():
    print("ruff encontró problemas:\n" + r.stdout.strip()[:1500], file=sys.stderr)
    sys.exit(2)
sys.exit(0)
