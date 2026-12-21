"""Hook SessionStart: inyecta un contexto mínimo (estado del sprint, rama y últimos commits).

Lo que se imprime en stdout entra al contexto de Claude: se mantiene corto a propósito.
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from _comun import RAIZ, rama_actual  # noqa: E402

estado = RAIZ / "docs" / "sprints" / "ESTADO.md"
lineas = []
if estado.exists():
    lineas = [x for x in estado.read_text(encoding="utf-8").splitlines() if x.startswith("- ")][:12]

try:
    log = subprocess.run(
        ["git", "log", "--oneline", "-3"], cwd=RAIZ, capture_output=True, text=True, timeout=5
    ).stdout.strip()
except Exception:
    log = ""

print("## Contexto noshow (hook SessionStart)")
print(f"Rama actual: {rama_actual() or '(sin git)'}")
print("\n".join(lineas))
if log:
    print("Últimos commits:\n" + log)
print("Lee solo las secciones de docs/spec/ que el issue necesite.")
sys.exit(0)
