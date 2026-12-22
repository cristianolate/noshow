"""D111: tope de 366 días en el panel, `observacion` ≤ 500 y `importar --reporte`."""

from __future__ import annotations

import pytest
from typer.testing import CliRunner

import app.cli as modulo_cli
from app.cli import app as cli

H1 = {"X-Usuario-Id": "1"}
H3 = {"X-Usuario-Id": "3"}
LARGA = "x" * 501
OK = "x" * 500


@pytest.mark.parametrize("ruta", ["/api/panel/resumen", "/api/panel/serie-diaria"])
def test_panel_rango_mayor_a_366_dias_422(cliente, ruta):
    r = cliente.get(ruta, params={"desde": "2025-01-01", "hasta": "2026-01-03"}, headers=H3)
    assert r.status_code == 422
    assert r.json()["error"]["codigo"] == "VALIDACION"


@pytest.mark.parametrize("ruta", ["/api/panel/resumen", "/api/panel/serie-diaria"])
def test_panel_rango_de_366_dias_ok(cliente, ruta):
    r = cliente.get(ruta, params={"desde": "2026-01-01", "hasta": "2026-12-31"}, headers=H3)
    assert r.status_code == 200


@pytest.mark.parametrize(
    ("metodo", "ruta", "cuerpo"),
    [
        ("post", "/api/cupos/1/ofertas", {}),
        ("post", "/api/ofertas/1/respuesta", {"respuesta": "acepta"}),
        ("post", "/api/citas/1/transiciones", {"estado_destino": "atendida"}),
        ("post", "/api/recordatorios", {"cita_id": "1", "resultado": "confirma"}),
    ],
)
def test_observacion_mayor_a_500_422(cliente, metodo, ruta, cuerpo):
    r = getattr(cliente, metodo)(ruta, json={**cuerpo, "observacion": LARGA}, headers=H1)
    assert r.status_code == 422, r.text
    campos = [e["campo"] for e in r.json()["error"]["detalle"]["errores"]]
    assert "body.observacion" in campos


@pytest.mark.parametrize(
    ("ruta", "cuerpo"),
    [
        ("/api/cupos/1/ofertas", {}),
        ("/api/ofertas/1/respuesta", {"respuesta": "acepta"}),
        ("/api/citas/1/transiciones", {"estado_destino": "atendida"}),
        ("/api/recordatorios", {"cita_id": "1", "resultado": "confirma"}),
    ],
)
def test_observacion_de_500_pasa_la_validacion(cliente, ruta, cuerpo):
    r = cliente.post(ruta, json={**cuerpo, "observacion": OK}, headers=H1)
    campos = [
        e["campo"] for e in (r.json().get("error", {}).get("detalle", {}) or {}).get("errores", [])
    ]
    assert "body.observacion" not in campos


def test_cli_importar_con_reporte_escribe_en_la_ruta(tmp_path, monkeypatch):
    llamadas = {}

    def falso(directorio, **kw):
        llamadas.update(kw, directorio=directorio)
        return {}

    monkeypatch.setattr(modulo_cli, "importar_datos", falso)
    monkeypatch.setattr(modulo_cli, "resumen", lambda r: "ok")
    datos, destino = tmp_path / "ro", tmp_path / "salida" / "rep.json"
    r = CliRunner().invoke(cli, ["importar", "--dir", str(datos), "--reporte", str(destino)])
    assert r.exit_code == 0, r.output
    assert llamadas["ruta_reporte"] == destino
    assert f"Reporte: {destino}" in r.output


def test_cli_importar_sin_reporte_conserva_d64(tmp_path, monkeypatch):
    llamadas = {}
    monkeypatch.setattr(modulo_cli, "importar_datos", lambda d, **kw: llamadas.update(kw) or {})
    monkeypatch.setattr(modulo_cli, "resumen", lambda r: "ok")
    r = CliRunner().invoke(cli, ["importar", "--dir", str(tmp_path)])
    assert r.exit_code == 0, r.output
    assert llamadas["ruta_reporte"] is None
    assert str(tmp_path / "reporte_importacion.json") in r.output


@pytest.mark.parametrize("ruta", ["/api/panel/resumen", "/api/panel/serie-diaria"])
@pytest.mark.parametrize("params", [{"desde": "2020-01-01"}, {"hasta": "2099-12-31"}])
def test_panel_tope_366_rige_con_un_solo_extremo(cliente, ruta, params):
    """Revisión S3: el rango efectivo (extremo faltante resuelto) también está acotado (D111)."""
    r = cliente.get(ruta, params=params, headers=H3)
    assert r.status_code == 422, r.text
    assert r.json()["error"]["codigo"] == "VALIDACION"


@pytest.mark.parametrize("ruta", ["/api/panel/resumen", "/api/panel/serie-diaria"])
def test_panel_filtros_con_largo_maximo(cliente, ruta):
    r = cliente.get(ruta, params={"centro_id": "x" * 65}, headers=H3)
    assert r.status_code == 422, r.text
