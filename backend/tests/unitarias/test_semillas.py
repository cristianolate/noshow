import json
from pathlib import Path

import pytest

from app.semillas import generar_catalogos_n231 as gen

SEM = Path(__file__).resolve().parents[2] / "app" / "semillas"
CAT = json.loads((SEM / "catalogos_n231.json").read_text(encoding="utf-8"))


def codigos(k):
    return {x["codigo"] for x in CAT[k]}


def test_forma():
    assert set(CAT) == {"especialidad", "tipo_consulta", "tipo_identificador", "region", "comuna"}
    for k, filas in CAT.items():
        assert filas, k
        for f in filas:
            assert isinstance(f["codigo"], str) and f["glosa"]
    assert all("region_codigo" in c for c in CAT["comuna"])


def test_codigos_requeridos():
    assert {"3", "12", "18", "30", "48", "53"} <= codigos("especialidad")
    assert {"13123", "13120"} <= codigos("comuna")
    assert "13" in codigos("region")
    assert {"1", "2"} <= codigos("tipo_consulta")
    assert "7" in codigos("tipo_identificador")


def test_region_de_comunas():
    por = {c["codigo"]: c["region_codigo"] for c in CAT["comuna"]}
    assert por["13123"] == "13" and por["13120"] == "13" and por["1101"] == "1"
    assert all(v in codigos("region") for v in por.values())


def test_codigos_son_texto_sin_bom():
    for filas in CAT.values():
        for f in filas:
            assert f["codigo"] == f["codigo"].strip() and "\ufeff" not in f["codigo"]
    assert "Psiquiatría Adulto" in {x["glosa"] for x in CAT["especialidad"] if x["codigo"] == "48"}


def test_generador_reproduce_el_json():
    assert gen.generar() == CAT


def test_leer_csv_preserva_ceros(tmp_path):
    p = tmp_path / "x.csv"
    p.write_bytes("\ufeffCódigo;Valor\n007;Algo\n".encode())
    assert gen.leer_csv(p) == [{"codigo": "007", "glosa": "Algo"}]
    assert pytest is not None
