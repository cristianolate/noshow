"""Genera docs/proceso/BITACORA.md a partir de los registros automáticos y de git.

Fuentes:
- docs/proceso/prompts.jsonl   (hook UserPromptSubmit: solicitudes a Claude Code)
- docs/proceso/cambios.jsonl   (hook PostToolUse: archivos editados por Claude)
- docs/proceso/CORRECCIONES.md (/registrar-correccion: correcciones del usuario)
- git log: commits con trailer «Co-Authored-By: Claude» = asistidos; sin trailer = del usuario

Uso:  python scripts/bitacora.py
"""

from __future__ import annotations

import collections
import json
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PROC = RAIZ / "docs" / "proceso"


def leer_jsonl(nombre: str) -> list[dict]:
    ruta = PROC / nombre
    if not ruta.exists():
        return []
    salida = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        try:
            salida.append(json.loads(linea))
        except json.JSONDecodeError:
            pass
    return salida


def commits() -> list[dict]:
    fmt = "%h%x1f%an%x1f%ad%x1f%s%x1f%(trailers:key=Co-Authored-By,valueonly,separator=%x2C)%x1e"
    r = subprocess.run(["git", "log", "--all", f"--format={fmt}", "--date=format:%Y-%m-%d %H:%M"],
                       cwd=RAIZ, capture_output=True, text=True, encoding="utf-8")
    salida = []
    for bloque in r.stdout.split("\x1e"):
        partes = bloque.strip("\n").split("\x1f")
        if len(partes) == 5:
            h, autor, fecha, asunto, coautor = partes
            salida.append({"hash": h, "autor": autor, "fecha": fecha, "asunto": asunto,
                           "claude": "claude" in coautor.lower()})
    return salida


def corto(texto: str, n: int = 160) -> str:
    texto = " ".join((texto or "").split()).replace("|", "\\|")
    return texto if len(texto) <= n else texto[:n] + "…"


def main() -> None:
    prompts = leer_jsonl("prompts.jsonl")
    cambios = leer_jsonl("cambios.jsonl")
    log = commits()

    por_sprint = collections.defaultdict(lambda: {"prompts": 0, "comandos": 0, "archivos": set(), "ediciones": 0})
    for p in prompts:
        s = por_sprint[p.get("sprint") or "-"]
        s["prompts"] += 1
        s["comandos"] += 1 if p.get("es_comando") else 0
    for c in cambios:
        s = por_sprint[c.get("sprint") or "-"]
        s["ediciones"] += 1
        s["archivos"].add(c.get("archivo"))

    md = ["# Bitácora del proceso de desarrollo con Claude Code\n",
          "_Generado por `scripts/bitacora.py`. No editar a mano._\n",
          "## Resumen por sprint\n",
          "| Sprint | Solicitudes | Comandos `/` | Ediciones de Claude | Archivos distintos |",
          "|---|---|---|---|---|"]
    for sprint, s in sorted(por_sprint.items()):
        md.append(f"| {sprint} | {s['prompts']} | {s['comandos']} | {s['ediciones']} | {len(s['archivos'])} |")

    asistidos = [c for c in log if c["claude"]]
    usuario = [c for c in log if not c["claude"]]
    md += ["\n## Commits\n",
           f"- Asistidos por Claude (trailer Co-Authored-By): **{len(asistidos)}**",
           f"- Hechos por el usuario (correcciones o cambios manuales): **{len(usuario)}**\n",
           "### Commits del usuario\n", "| Fecha | Hash | Autor | Asunto |", "|---|---|---|---|"]
    md += [f"| {c['fecha']} | `{c['hash']}` | {c['autor']} | {corto(c['asunto'], 100)} |" for c in usuario] or ["| — | — | — | — |"]

    md += ["\n## Correcciones registradas\n", "Ver `docs/proceso/CORRECCIONES.md`.\n",
           "## Solicitudes a Claude Code (orden cronológico)\n",
           "| Fecha | Sprint | Rama | Modo | Solicitud |", "|---|---|---|---|---|"]
    md += [f"| {p.get('ts', '')[:16]} | {p.get('sprint', '')} | {p.get('rama', '')} | {p.get('modo', '')} | {corto(p.get('prompt', ''))} |"
           for p in prompts] or ["| — | — | — | — | — |"]

    (PROC / "BITACORA.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"BITACORA.md: {len(prompts)} solicitudes, {len(cambios)} ediciones, {len(usuario)} commits del usuario")


if __name__ == "__main__":
    main()
