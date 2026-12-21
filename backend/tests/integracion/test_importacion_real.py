"""Importa `data/` real contra `noshow_test_importacion` (D59, D53, D54)."""

from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy import create_engine, text

from app.config import get_settings
from app.importador.importar import importar_datos

DATA = Path(__file__).resolve().parents[3] / "data"

pytestmark = [
    pytest.mark.datos_reales,
    pytest.mark.skipif(not (DATA / "agenda.csv").exists(), reason="no existe data/agenda.csv"),
]


@pytest.fixture(scope="module")
def url() -> str:
    return get_settings().database_url_test.rsplit("_test", 1)[0] + "_test_importacion"


@pytest.fixture(scope="module")
def reporte(url, tmp_path_factory):
    return importar_datos(
        DATA, url=url, reset=True, ruta_reporte=tmp_path_factory.mktemp("rep") / "reporte.json"
    )


def _escalar(url: str, sql: str):
    eng = create_engine(url)
    try:
        with eng.connect() as c:
            return c.execute(text(sql)).scalar()
    finally:
        eng.dispose()


def test_conteos_reales(reporte, url):
    assert reporte["agenda"]["leidas"] == 153
    assert reporte["agenda"]["insertadas"] == 153
    assert reporte["agenda"]["rechazadas"] == []
    assert reporte["centros"]["insertadas"] == 2
    assert reporte["usuarios"]["insertadas"] == 3
    assert reporte["lista_espera"]["insertadas"] == 40
    assert reporte["historial_asistencia"]["insertadas"] == 396
    assert _escalar(url, "SELECT count(*) FROM cita WHERE origen = 'importada'") == 153


def test_especialidades_en_catalogo(reporte, url):
    huerfanas = _escalar(
        url,
        "SELECT count(*) FROM cita c LEFT JOIN especialidad e ON e.codigo = c.especialidad_codigo "
        "WHERE e.codigo IS NULL",
    )
    assert huerfanas == 0


def test_duplicado_pac_206_informado_e_insertado(reporte, url):
    dups = [a for a in reporte["advertencias"] if a["tipo"] == "DUPLICADO_INFORMATIVO"]
    assert any("PAC-206" in a["mensaje"] for a in dups)
    n = _escalar(
        url,
        "SELECT count(*) FROM historial_asistencia "
        "WHERE paciente_id = 'PAC-206' AND fecha = '2026-11-02'",
    )
    assert n == 2


def test_cancelada_sin_cupo(reporte, url):
    assert _escalar(url, "SELECT count(*) FROM cupo") == 0
    assert _escalar(url, "SELECT count(*) FROM cita WHERE estado = 'cancelada'") == 5


def test_fechas_con_agenda_reales(reporte, url):
    """D33: la API de catálogos entrega 16, 17 y 18-12 con los datos reales."""
    from fastapi.testclient import TestClient
    from sqlalchemy.orm import sessionmaker

    from app.db import get_db
    from app.main import app

    eng = create_engine(url)
    sesion = sessionmaker(bind=eng)()
    app.dependency_overrides[get_db] = lambda: sesion
    try:
        r = TestClient(app).get("/api/catalogos", headers={"X-Usuario-Id": "1"})
    finally:
        app.dependency_overrides.clear()
        sesion.close()
        eng.dispose()
    assert r.json()["fechas_con_agenda"] == ["2026-12-16", "2026-12-17", "2026-12-18"]
