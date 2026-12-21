"""Divide ESPECIFICACION.md en un archivo por sección de nivel 2 (## N. Título).

Uso:  python scripts/dividir_spec.py
Genera docs/spec/NN-titulo.md y docs/spec/INDICE.md.
Objetivo: que cada agente lea solo las secciones que su issue necesita (ahorro de tokens).
Volver a ejecutar si cambia ESPECIFICACION.md (la fuente de verdad sigue siendo ese archivo).
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = RAIZ / "ESPECIFICACION.md"
DESTINO = RAIZ / "docs" / "spec"

# Qué sprint usa cada sección (guía para los agentes)
USO = {
    "0": "índice",
    "1": "todos",
    "2": "todos (alcance)",
    "3": "todos (glosario)",
    "4": "S1 (4.3), S2 (4.1-4.2), S3 (4.4)",
    "5": "S1 (estructura), S2",
    "6": "S2",
    "7": "S2",
    "8": "S2 (reglas); S1 solo para el mock",
    "9": "S1 (reloj en UI), S2",
    "10": "S1 (contratos para el mock y modelos.ts), S2",
    "11": "S1",
    "12": "S1 (UI panel), S2 (métricas)",
    "13": "S1 (UI), S2",
    "14": "S1 (14.6), S2 (14.1-14.5), S3 (14.7)",
    "15": "S2, S3",
    "16": "S3",
    "17": "S3",
    "18": "referencia (fases originales)",
    "19": "todos (decisiones)",
    "20": "S2 (rendimiento), S3 (README)",
    "21": "S3 (trazabilidad)",
    "22": "S2 (FHIR/auditoría), S3 (README)",
}


def slug(texto: str) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t).strip("-").lower()
    return t[:50]


def main() -> None:
    lineas = ORIGEN.read_text(encoding="utf-8").splitlines(keepends=True)
    DESTINO.mkdir(parents=True, exist_ok=True)
    for viejo in DESTINO.glob("[0-9][0-9]-*.md"):
        viejo.unlink()

    secciones: list[tuple[str, str, list[str]]] = []
    actual: tuple[str, str, list[str]] | None = None
    en_codigo = False
    for linea in lineas:
        if linea.lstrip().startswith("```"):
            en_codigo = not en_codigo
        m = None if en_codigo else re.match(r"^## (\d+)\.\s+(.*)$", linea)
        if m:
            actual = (m.group(1), m.group(2).strip(), [linea])
            secciones.append(actual)
        elif actual:
            actual[2].append(linea)

    indice = [
        "# Índice de la especificación dividida\n\n",
        "Fuente de verdad: `ESPECIFICACION.md`. Lee SOLO las secciones que tu tarea necesita.\n\n",
        "| Sección | Archivo | Líneas | Uso |\n|---|---|---|---|\n",
    ]
    for num, titulo, cuerpo in secciones:
        nombre = f"{int(num):02d}-{slug(titulo)}.md"
        (DESTINO / nombre).write_text("".join(cuerpo), encoding="utf-8")
        indice.append(f"| {num}. {titulo} | `docs/spec/{nombre}` | {len(cuerpo)} | {USO.get(num, '')} |\n")
    (DESTINO / "INDICE.md").write_text("".join(indice), encoding="utf-8")
    print(f"{len(secciones)} secciones escritas en {DESTINO}")


if __name__ == "__main__":
    main()
