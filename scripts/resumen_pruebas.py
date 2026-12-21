"""Ejecuta un comando de pruebas/lint/build y muestra SOLO fallas y totales (ahorro de tokens).

Uso:  python scripts/resumen_pruebas.py -- pytest -m "not rendimiento" --cov=app
      python scripts/resumen_pruebas.py --max 120 -- npm run build
La salida completa queda en .logs/ultima_ejecucion.log (para buscar con Grep si hace falta).
Devuelve el mismo código de salida que el comando.
"""

from __future__ import annotations

import re
import shlex
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CLAVES = re.compile(
    r"(FAILED|FAIL\b|ERROR|Error:|error TS\d+|✗|✖|AssertionError|Traceback|E   |"
    r"passed|failed|errors?\b.*in \d|TOTAL|Cover|Coverage|warning.*budget|Executed \d+ of \d+|"
    r"Tests:|Test Suites:|Found \d+ error|All checks passed|would reformat)",
    re.IGNORECASE,
)


def main() -> int:
    args = sys.argv[1:]
    maximo = 80
    if args[:1] == ["--max"]:
        maximo, args = int(args[1]), args[2:]
    if args[:1] == ["--"]:
        args = args[1:]
    if not args:
        print(__doc__)
        return 2
    comando = subprocess.list2cmdline(args) if sys.platform == "win32" else shlex.join(args)
    r = subprocess.run(comando, shell=True, cwd=Path.cwd(), capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    salida = (r.stdout or "") + "\n" + (r.stderr or "")
    logs = RAIZ / ".logs"
    logs.mkdir(exist_ok=True)
    (logs / "ultima_ejecucion.log").write_text(salida, encoding="utf-8")

    lineas = salida.splitlines()
    relevantes = [l for l in lineas if CLAVES.search(l)]
    if r.returncode != 0 and not relevantes:
        relevantes = lineas[-30:]
    if len(relevantes) > maximo:
        relevantes = relevantes[: maximo // 2] + [f"… ({len(relevantes) - maximo} líneas omitidas) …"] + relevantes[-maximo // 2:]
    print("\n".join(relevantes) or "(sin líneas relevantes)")
    print(f"\n[exit {r.returncode}] {'OK' if r.returncode == 0 else 'FALLÓ'} · log completo: .logs/ultima_ejecucion.log")
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
