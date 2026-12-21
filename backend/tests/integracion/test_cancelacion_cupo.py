"""Cancelación con liberación de cupo R2 (§8.2, §10.5)."""

from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import func, select

from app.modelos import Cita, Cupo

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}
AHORA = datetime(2026, 12, 16, 9, 0, tzinfo=Z)


def cancelar(cliente, cid, **kw):
    return cliente.post(
        f"/api/citas/{cid}/transiciones", json={"estado_destino": "cancelada", **kw}, headers=H1
    )


def test_cancelar_61_min_crea_cupo_con_datos_copiados(cliente, db, crear_cita, reloj_fijo):
    reloj_fijo(AHORA)
    c = crear_cita(AHORA + timedelta(minutes=61), cita_id="CIT-C60", box="B7")
    r = cancelar(cliente, "CIT-C60", motivo_cancelacion="enfermedad")
    assert r.status_code == 200
    j = r.json()
    assert j["cupo_liberado"] is True and j["motivo_no_liberado"] is None
    assert j["cupo"]["estado"] == "disponible"
    assert j["cita"]["cupo"] == j["cupo"]
    cupo = db.get(Cupo, j["cupo"]["cupo_id"])
    assert (cupo.cita_origen_id, cupo.box, cupo.profesional_id) == (
        "CIT-C60",
        "B7",
        c.profesional_id,
    )
    assert (cupo.centro_id, cupo.especialidad_codigo) == (c.centro_id, c.especialidad_codigo)
    assert cupo.fecha_hora == c.fecha_hora and cupo.fecha_hora_fin == c.fecha_hora_fin
    assert cupo.duracion_min == 30
    assert timedelta(0) <= cupo.liberado_en - AHORA < timedelta(seconds=5)
    db.refresh(c)
    assert c.motivo_cancelacion == "enfermedad" and c.cancelada_en >= AHORA


def test_cancelar_30_min_no_libera(cliente, db, crear_cita, reloj_fijo):
    reloj_fijo(AHORA)
    crear_cita(AHORA + timedelta(minutes=30), cita_id="CIT-C30")
    j = cancelar(cliente, "CIT-C30").json()
    assert j["cupo_liberado"] is False and j["cupo"] is None
    assert j["motivo_no_liberado"] == "MENOS_DE_60_MIN"
    assert j["cita"]["estado"] == "cancelada"
    assert db.scalar(select(func.count()).select_from(Cupo)) == 0
    assert db.get(Cita, "CIT-C30").motivo_cancelacion == "sin_informacion"


def test_cancelar_59m59s_no_libera_y_tras_hora_no_libera(cliente, crear_cita, reloj_fijo):
    reloj_fijo(AHORA)
    crear_cita(AHORA + timedelta(minutes=59, seconds=59), cita_id="CIT-59")
    crear_cita(AHORA - timedelta(minutes=5), cita_id="CIT-PAS")
    assert cancelar(cliente, "CIT-59").json()["cupo_liberado"] is False
    assert cancelar(cliente, "CIT-PAS").json()["motivo_no_liberado"] == "MENOS_DE_60_MIN"


def test_no_asistio_no_libera(cliente, db, crear_cita, reloj_fijo):
    reloj_fijo(AHORA)
    crear_cita(AHORA + timedelta(hours=3), cita_id="CIT-NA")
    r = cliente.post(
        "/api/citas/CIT-NA/transiciones", json={"estado_destino": "no_asistio"}, headers=H1
    )
    j = r.json()
    assert j["cupo_liberado"] is False and j["cupo"] is None
    assert j["motivo_no_liberado"] == "NO_ASISTIO_NO_LIBERA"
    assert db.scalar(select(func.count()).select_from(Cupo)) == 0


def test_motivo_invalido_422_sin_cambios(cliente, crear_cita, reloj_fijo):
    reloj_fijo(AHORA)
    crear_cita(AHORA + timedelta(hours=3), cita_id="CIT-M")
    r = cancelar(cliente, "CIT-M", motivo_cancelacion="porque_si")
    assert r.status_code == 422
    assert cliente.get("/api/citas/CIT-M", headers=H1).json()["estado"] == "agendada"
    assert cliente.get("/api/citas/CIT-M/historial", headers=H1).json() == []
