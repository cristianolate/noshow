"""POST /api/citas/{id}/transiciones y consultas de cita (§10.5, R1)."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}
H3 = {"X-Usuario-Id": "3"}


def ahora():
    return datetime(2026, 12, 16, 9, 12, tzinfo=Z)


def ir(cliente, cid, destino, headers=H1, **kw):
    return cliente.post(
        f"/api/citas/{cid}/transiciones", json={"estado_destino": destino, **kw}, headers=headers
    )


def test_flujo_completo_con_historial(cliente, crear_cita, reloj_fijo):
    reloj_fijo(ahora())
    crear_cita(datetime(2026, 12, 16, 10, tzinfo=Z), cita_id="CIT-F")
    for dest in ("confirmada", "llego", "atendida"):
        r = ir(cliente, "CIT-F", dest, observacion=f"a {dest}")
        assert r.status_code == 200, r.text
        assert r.json()["cita"]["estado"] == dest
        assert r.json()["cupo_liberado"] is False and r.json()["motivo_no_liberado"] is None
    h = cliente.get("/api/citas/CIT-F/historial", headers=H1).json()
    # D65: 3 filas (las citas importadas no tienen fila de creación; §14.3 dice 4)
    assert [(x["estado_origen"], x["estado_destino"]) for x in h] == [
        ("agendada", "confirmada"),
        ("confirmada", "llego"),
        ("llego", "atendida"),
    ]
    assert h[0]["usuario"] == {"usuario_id": 1, "nombre": "Carolina Muñoz"}
    assert h[0]["observacion"] == "a confirmada"
    assert cliente.get("/api/citas/CIT-F", headers=H3).json()["acciones_permitidas"] == []


@pytest.mark.parametrize(
    ("estado", "destino"),
    [
        ("agendada", "llego"),
        ("agendada", "atendida"),
        ("agendada", "agendada"),
        ("confirmada", "agendada"),
        ("llego", "cancelada"),
        ("atendida", "no_asistio"),
        ("cancelada", "confirmada"),
        ("no_asistio", "atendida"),
    ],
)
def test_transicion_invalida_409_sin_historial(cliente, crear_cita, reloj_fijo, estado, destino):
    reloj_fijo(ahora())
    crear_cita(datetime(2026, 12, 16, 10, tzinfo=Z), cita_id="CIT-I", estado=estado)
    r = ir(cliente, "CIT-I", destino)
    assert r.status_code == 409
    e = r.json()["error"]
    assert e["codigo"] == "TRANSICION_INVALIDA"
    assert e["detalle"]["estado_actual"] == estado
    assert e["detalle"]["estado_solicitado"] == destino
    assert "permitidos" in e["detalle"]
    assert cliente.get("/api/citas/CIT-I/historial", headers=H1).json() == []
    assert cliente.get("/api/citas/CIT-I", headers=H1).json()["estado"] == estado


def test_jefa_403_y_cita_inexistente_404(cliente, crear_cita, reloj_fijo):
    reloj_fijo(ahora())
    crear_cita(datetime(2026, 12, 16, 10, tzinfo=Z), cita_id="CIT-J")
    r = ir(cliente, "CIT-J", "confirmada", headers=H3)
    assert r.status_code == 403 and r.json()["error"]["codigo"] == "ROL_NO_AUTORIZADO"
    assert cliente.get("/api/citas/CIT-J", headers=H3).status_code == 200
    assert ir(cliente, "NO-EXISTE", "confirmada").status_code == 404
    assert cliente.get("/api/citas/NO-EXISTE/historial", headers=H1).status_code == 404
    assert ir(cliente, "CIT-J", "xyz").status_code == 409
