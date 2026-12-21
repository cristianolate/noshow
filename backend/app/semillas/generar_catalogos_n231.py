"""Genera `app/semillas/catalogos_n231.json` desde `data/codigos_n231/*.csv` (D58).

Solo stdlib. Uso (desde `backend/`):

    python -m app.semillas.generar_catalogos_n231

Los CSV son `;`, UTF-8 con BOM, columnas `Código;Valor`. Los códigos se copian como texto
sin modificar. La región de cada comuna es su código sin los 3 últimos dígitos. El JSON
resultante se versiona y es la semilla oficial; este script lo reproduce de forma idéntica.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

from app.importador.mapeo_columnas import ARCHIVOS_N231, mapear_fila

RAIZ = Path(__file__).resolve().parents[3]
DIR_CSV = RAIZ / "data" / "codigos_n231"
SALIDA = Path(__file__).resolve().parent / "catalogos_n231.json"


def leer_csv(ruta: Path) -> list[dict[str, str]]:
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        filas = csv.DictReader(f, delimiter=";")
        return [{k: v.strip() for k, v in mapear_fila("n231", fila).items()} for fila in filas]


def generar(dir_csv: Path = DIR_CSV) -> dict[str, list[dict[str, str]]]:
    cat = {clave: leer_csv(dir_csv / archivo) for clave, archivo in ARCHIVOS_N231.items()}
    for c in cat["comuna"]:
        c["region_codigo"] = c["codigo"][:-3]
    return cat


def main() -> None:
    cat = generar()
    with open(SALIDA, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(cat, ensure_ascii=False, indent=2) + "\n")
    print(f"escrito {SALIDA} ({', '.join(f'{k}={len(v)}' for k, v in cat.items())})")


if __name__ == "__main__":
    main()
