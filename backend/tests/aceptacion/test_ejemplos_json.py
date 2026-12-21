"""Ejecuta cada caso de `data/ejemplos_aceptacion.json` contra la API (spec §14.4, D27).

Ningún caso se omite ni se marca skip: si falta el archivo o aparece una clave sin adaptador,
la prueba falla con un mensaje explícito. Los ejemplos adicionales usan `data/` real importado
en `noshow_test_importacion` (cada prueba corre en un SAVEPOINT con rollback).
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.db import get_db
from app.importador.importar import importar_datos
from app.main import app
from app.modelos import Cupo

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}
DATA = Path(__file__).resolve().parents[3] / "data"
RUTA = DATA / "ejemplos_aceptacion.json"
CLAVES_META = {"fecha_referencia", "nota"}
CASOS = ["CA1", "CA2", "CA3", "CA4", "CA5", "ejemplos_adicionales_con_los_archivos"]


def _cargar() -> dict:
    assert RUTA.exists(), f"Falta {RUTA}: el archivo de ejemplos de aceptación es obligatorio"
    return json.loads(RUTA.read_text(encoding="utf-8"))


def _dt(texto: str) -> datetime:
    return datetime.strptime(texto, "%Y-%m-%d %H:%M").replace(tzinfo=Z)


def test_todas_las_claves_tienen_adaptador():
    claves = set(_cargar()) - CLAVES_META
    assert claves == set(CASOS), (
        f"Claves sin adaptador: {sorted(claves - set(CASOS))}; "
        f"adaptadores sin clave en el JSON: {sorted(set(CASOS) - claves)}"
    )


# ---------- CA1..CA5 con escenarios construidos con fábricas ----------
def _escenario(caso, crear_cupo, crear_entrada_lista, reloj_fijo):
    cupo_j = caso["cupo"]
    inicio = _dt(cupo_j["inicio"])
    reloj_fijo(datetime(2026, 12, 16, 8, tzinfo=Z))
    cupo = crear_cupo(inicio, centro_id=cupo_j["centro_id"])
    for e in caso["lista_espera"]:
        crear_entrada_lista(
            e["paciente_id"],
            centro_id=cupo_j["centro_id"],
            prioridad=e["prioridad"],
            fecha_ingreso=date.fromisoformat(e["fecha_ingreso"]),
        )
    return cupo


def test_ca1(cliente, crear_cupo, crear_entrada_lista, reloj_fijo):
    caso = _cargar()["CA1"]
    cupo = _escenario(caso, crear_cupo, crear_entrada_lista, reloj_fijo)
    j = cliente.get(f"/api/cupos/{cupo.cupo_id}/candidatos", headers=H1).json()
    assert [c["paciente_id"] for c in j["candidatos"]] == caso["esperado_orden"]


def test_ca2(cliente, crear_cupo, crear_entrada_lista, reloj_fijo):
    datos = _cargar()
    caso = datos["CA1"]
    ca2 = datos["CA2"]
    cupo = _escenario(caso, crear_cupo, crear_entrada_lista, reloj_fijo)
    siguiente = None
    for of in ca2["ofertas"]:
        o = cliente.post(f"/api/cupos/{cupo.cupo_id}/ofertas", headers=H1).json()["oferta"]
        assert o["paciente_id"] == of["paciente_id"]
        r = cliente.post(
            f"/api/ofertas/{o['oferta_id']}/respuesta",
            json={"respuesta": of["respuesta"]},
            headers=H1,
        ).json()
        siguiente = r["siguiente_oferta"]["paciente_id"]
    assert siguiente == ca2["esperado_siguiente"]
    d = cliente.get(f"/api/cupos/{cupo.cupo_id}", headers=H1).json()
    assert len(d["ofertas"]) == ca2["esperado_ofertas_registradas"]


def test_ca3(cliente, db, crear_cita, reloj_fijo):
    caso = _cargar()["CA3"]
    reloj_fijo(_dt(caso["cancelada_en"]))
    crear_cita(_dt(caso["cita_inicio"]), cita_id="CIT-EJ3")
    r = cliente.post(
        "/api/citas/CIT-EJ3/transiciones", json={"estado_destino": "cancelada"}, headers=H1
    )
    assert r.status_code == 200, r.text
    assert r.json()["cupo_liberado"] is caso["esperado_cupo_liberado"]
    n = db.scalar(select(func.count()).select_from(Cupo).where(Cupo.cita_origen_id == "CIT-EJ3"))
    assert (n > 0) is caso["esperado_cupo_liberado"]


def test_ca4(cliente, crear_cita, reloj_fijo):
    caso = _cargar()["CA4"]
    reloj_fijo(datetime(2026, 12, 16, 11, tzinfo=Z))
    crear_cita(
        datetime(2026, 12, 16, 10, tzinfo=Z), cita_id="CIT-EJ4", estado=caso["estado_actual"]
    )
    r = cliente.post(
        "/api/citas/CIT-EJ4/transiciones",
        json={"estado_destino": caso["intento"]},
        headers=H1,
    )
    assert caso["esperado"] == "rechazado"
    assert r.status_code == 409 and r.json()["error"]["codigo"] == "TRANSICION_INVALIDA"
    assert cliente.get("/api/citas/CIT-EJ4", headers=H1).json()["estado"] == caso["estado_actual"]


def test_ca5(cliente, crear_cita, crear_historial, reloj_fijo):
    caso = _cargar()["CA5"]
    fecha = date.fromisoformat(caso["fecha_referencia"])
    reloj_fijo(datetime(fecha.year, fecha.month, fecha.day, 8, tzinfo=Z))
    for f in caso["inasistencias_en_historial"]:
        crear_historial(caso["paciente_id"], date.fromisoformat(f))
    crear_cita(
        datetime(fecha.year, fecha.month, fecha.day, 10, tzinfo=Z),
        paciente_id=caso["paciente_id"],
        cita_id="CIT-EJ5",
    )
    j = cliente.get(f"/api/agenda?fecha={fecha.isoformat()}", headers=H1).json()
    citas = [c for g in j["grupos"] for c in g["citas"] if c["cita_id"] == "CIT-EJ5"]
    assert len(citas) == 1
    assert citas[0]["riesgo_inasistencia"]["en_riesgo"] is caso["esperado_riesgo_inasistencia"]


# ---------- Ejemplos adicionales sobre data/ real ----------
@pytest.fixture(scope="module")
def sesion_real(tmp_path_factory) -> Iterator[sessionmaker]:
    assert (DATA / "agenda.csv").exists(), (
        "Falta data/agenda.csv: los ejemplos reales no pueden omitirse"
    )
    url = get_settings().database_url_test.rsplit("_test", 1)[0] + "_test_importacion"
    importar_datos(
        DATA, url=url, reset=True, ruta_reporte=tmp_path_factory.mktemp("rep") / "reporte.json"
    )
    eng = create_engine(url)
    yield sessionmaker(bind=eng.connect(), join_transaction_mode="create_savepoint")
    eng.dispose()


@pytest.fixture
def cliente_real(sesion_real, reloj_fijo) -> Iterator[TestClient]:
    conexion = sesion_real.kw["bind"]
    trans = conexion.begin()
    sesion = sesion_real()
    app.dependency_overrides[get_db] = lambda: sesion
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    sesion.close()
    trans.rollback()


def _candidatos_tras_cancelar(cliente, fijar, cita_id: str, antes_de: str) -> list[str]:
    # reloj una hora antes del límite indicado por el caso (cancelación con antelación suficiente)
    fijar(_dt(antes_de) - timedelta(hours=1))
    r = cliente.post(
        f"/api/citas/{cita_id}/transiciones", json={"estado_destino": "cancelada"}, headers=H1
    )
    assert r.status_code == 200, r.text
    assert r.json()["cupo_liberado"] is True, r.text
    cupo_id = r.json()["cupo"]["cupo_id"]
    c = cliente.get(f"/api/cupos/{cupo_id}/candidatos", headers=H1)
    assert c.status_code == 200, c.text
    return [x["paciente_id"] for x in c.json()["candidatos"]]


def test_ejemplos_adicionales_cardiologia(cliente_real, reloj_fijo):
    caso = _cargar()["ejemplos_adicionales_con_los_archivos"]["cupo_cardiologia"]
    ids = _candidatos_tras_cancelar(
        cliente_real, reloj_fijo, caso["cita_id"], caso["si_se_cancela_antes_de"]
    )
    assert ids[:2] == [caso["esperado_primero"], caso["esperado_segundo"]]
    assert "PAC-070" not in ids, caso["nota"]


def test_ejemplos_adicionales_dermatologia(cliente_real, reloj_fijo):
    caso = _cargar()["ejemplos_adicionales_con_los_archivos"]["cupo_dermatologia"]
    ids = _candidatos_tras_cancelar(
        cliente_real, reloj_fijo, caso["cita_id"], caso["si_se_cancela_antes_de"]
    )
    assert ids[0] == caso["esperado_primero"]
    assert "PAC-060" not in ids, caso["nota"]
