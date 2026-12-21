"""Importador (§6.5) con CSV mínimos de `tests/datos/`, sobre `noshow_test_importacion` (D59)."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text
from typer.testing import CliRunner

from app.cli import app as cli
from app.config import get_settings
from app.importador.importar import ErrorImportacion, importar_datos
from app.reloj import leer_offset

DATOS = Path(__file__).resolve().parents[1] / "datos"
INICIAL = datetime.fromisoformat("2026-12-16T12:00:00-03:00")


@pytest.fixture(scope="module")
def url() -> str:
    return get_settings().database_url_test.rsplit("_test", 1)[0] + "_test_importacion"


@pytest.fixture(scope="module")
def reporte(url, tmp_path_factory):
    destino = tmp_path_factory.mktemp("reporte") / "reporte.json"
    rep = importar_datos(DATOS, url=url, reset=True, ruta_reporte=destino)
    return rep, destino


def _escalar(url: str, sql: str):
    eng = create_engine(url)
    try:
        with eng.connect() as c:
            return c.execute(text(sql)).scalar()
    finally:
        eng.dispose()


def test_conteos(reporte):
    rep, _ = reporte
    assert rep["centros"]["insertadas"] == 2
    assert rep["agenda"]["leidas"] == 7
    assert rep["agenda"]["insertadas"] == 4  # CIT-1, 2, 4 (cancelada) y 6
    assert rep["lista_espera"]["leidas"] == 3
    assert rep["lista_espera"]["insertadas"] == 2
    assert rep["historial_asistencia"]["insertadas"] == 3
    assert rep["usuarios"]["insertadas"] == 3


def test_rechazos(reporte):
    rep, _ = reporte
    motivos = {x["fila"]: x["motivo"] for x in rep["agenda"]["rechazadas"]}
    assert set(motivos) == {4, 6, 8}  # CIT-3 (R6), CIT-5 (especialidad), CIT-7 (estado)
    assert "R6" in motivos[4]
    assert "999" in motivos[6]
    assert "estado" in motivos[8]
    assert rep["lista_espera"]["rechazadas"][0]["fila"] == 4


def test_normalizacion_de_estados_y_fechas(reporte, url):
    estados = _escalar(
        url, "SELECT string_agg(cita_id || ':' || estado, ',' ORDER BY cita_id) FROM cita"
    )
    assert estados == "CIT-1:atendida,CIT-2:llego,CIT-4:cancelada,CIT-6:no_asistio"
    fin = _escalar(
        url,
        "SELECT (fecha_hora_fin - fecha_hora) = interval '30 minutes' AND origen = 'importada' "
        "AND fecha_hora = '2026-12-16 09:30 America/Santiago' FROM cita WHERE cita_id = 'CIT-2'",
    )
    assert fin is True


def test_cancelada_importada_sin_cupo(reporte, url):
    assert _escalar(url, "SELECT count(*) FROM cupo") == 0
    assert _escalar(url, "SELECT count(*) FROM cita WHERE estado = 'cancelada'") == 1


def test_advertencia_glosa_distinta(reporte):
    rep, _ = reporte
    glosas = [a for a in rep["advertencias"] if a["tipo"] == "GLOSA_DISTINTA"]
    assert [a["fila"] for a in glosas] == [7]
    assert "Cardiología" in glosas[0]["mensaje"]


def test_advertencia_duplicado_historial(reporte, url):
    rep, _ = reporte
    dups = [a for a in rep["advertencias"] if a["tipo"] == "DUPLICADO_INFORMATIVO"]
    assert len(dups) == 1 and "PAC-020" in dups[0]["mensaje"]
    assert _escalar(url, "SELECT count(*) FROM historial_asistencia") == 3


def test_pacientes_y_profesionales(reporte, url):
    # PAC-020 solo aparece en el historial: sin tipo de identificador
    assert (
        _escalar(
            url, "SELECT tipo_identificador_codigo FROM paciente WHERE paciente_id = 'PAC-020'"
        )
        is None
    )
    assert (
        _escalar(
            url, "SELECT tipo_identificador_codigo FROM paciente WHERE paciente_id = 'PAC-001'"
        )
        == "7"
    )
    assert _escalar(url, "SELECT count(*) FROM profesional WHERE centro_id = 'CEN-01'") == 2


def test_formato_reporte_json(reporte):
    rep, destino = reporte
    leido = json.loads(destino.read_text(encoding="utf-8"))
    assert leido == rep
    for archivo in ("centros", "agenda", "lista_espera", "historial_asistencia"):
        assert set(leido[archivo]) == {"leidas", "insertadas", "rechazadas"}
    assert "advertencias" in leido


def test_reloj_inicial(reporte, url):
    eng = create_engine(url)
    try:
        from sqlalchemy.orm import Session

        with Session(eng) as s:
            offset = leer_offset(s)
    finally:
        eng.dispose()
    ahora = datetime.now(INICIAL.tzinfo) + offset
    assert abs(ahora - INICIAL) < timedelta(seconds=30)


def test_reimportar_sin_reset_falla_sin_cambios(reporte, url, tmp_path):
    antes = _escalar(url, "SELECT count(*) FROM cita")
    with pytest.raises(ErrorImportacion, match="--reset"):
        importar_datos(DATOS, url=url, ruta_reporte=tmp_path / "r.json")
    assert _escalar(url, "SELECT count(*) FROM cita") == antes
    assert not (tmp_path / "r.json").exists()


def test_reset_recrea(reporte, url, tmp_path):
    rep = importar_datos(DATOS, url=url, reset=True, ruta_reporte=tmp_path / "r.json")
    assert rep["agenda"]["insertadas"] == 4
    assert _escalar(url, "SELECT count(*) FROM cita") == 4


def test_cli_reloj_valida_argumentos():
    r = CliRunner().invoke(cli, ["reloj"])
    assert r.exit_code == 2
    r = CliRunner().invoke(cli, ["reloj", "--fijar", "2026-12-16T09:30:00"])
    assert r.exit_code == 2  # sin zona horaria


def test_cli_importar_sin_archivos(tmp_path):
    shutil.copy(DATOS / "centros.csv", tmp_path / "centros.csv")
    r = CliRunner().invoke(cli, ["importar", "--dir", str(tmp_path)])
    assert r.exit_code == 1
