"""Criterios de aceptación de la spec §14.4 (escenarios explícitos, año 2026)."""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import func, select

from app.modelos import Cupo

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}


def test_ca3(cliente, db, crear_cita, reloj_fijo):
    """Cita 10:00, reloj 09:30, cancelar: no libera ni crea cupo."""
    reloj_fijo(datetime(2026, 12, 16, 9, 30, tzinfo=Z))
    crear_cita(datetime(2026, 12, 16, 10, tzinfo=Z), cita_id="CIT-CA3")
    r = cliente.post(
        "/api/citas/CIT-CA3/transiciones", json={"estado_destino": "cancelada"}, headers=H1
    )
    j = r.json()
    assert j["cupo_liberado"] is False and j["cupo"] is None
    assert (
        db.scalar(select(func.count()).select_from(Cupo).where(Cupo.cita_origen_id == "CIT-CA3"))
        == 0
    )


def test_ca4(cliente, crear_cita, reloj_fijo):
    """Cita atendida -> no_asistio: 409, estado intacto, sin fila nueva en el historial."""
    reloj_fijo(datetime(2026, 12, 16, 11, tzinfo=Z))
    crear_cita(datetime(2026, 12, 16, 10, tzinfo=Z), cita_id="CIT-CA4", estado="atendida")
    r = cliente.post(
        "/api/citas/CIT-CA4/transiciones", json={"estado_destino": "no_asistio"}, headers=H1
    )
    assert r.status_code == 409 and r.json()["error"]["codigo"] == "TRANSICION_INVALIDA"
    assert cliente.get("/api/citas/CIT-CA4", headers=H1).json()["estado"] == "atendida"
    assert cliente.get("/api/citas/CIT-CA4/historial", headers=H1).json() == []


def test_ca5(cliente, crear_cita, crear_historial, reloj_fijo):
    """PAC-052 con dos inasistencias en la ventana aparece en riesgo en la agenda del 16-12."""
    reloj_fijo(datetime(2026, 12, 16, 8, tzinfo=Z))
    crear_historial("PAC-052", date(2026, 10, 5))
    crear_historial("PAC-052", date(2026, 11, 20))
    crear_cita(datetime(2026, 12, 16, 10, tzinfo=Z), paciente_id="PAC-052", cita_id="CIT-CA5")
    j = cliente.get("/api/agenda?fecha=2026-12-16", headers=H1).json()
    cita = j["grupos"][0]["citas"][0]
    assert cita["paciente"]["paciente_id"] == "PAC-052"
    assert cita["riesgo_inasistencia"]["en_riesgo"] is True
    assert cita["riesgo_inasistencia"]["fechas"] == ["2026-10-05", "2026-11-20"]
    assert j["resumen"]["pacientes_en_riesgo"] == 1
