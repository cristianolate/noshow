"""§12: panel de la jefa con valores exactos (D55) y serie diaria."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from app.modelos import Oferta

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}  # secretaria
H3 = {"X-Usuario-Id": "3"}  # jefa
AHORA = datetime(2026, 12, 16, 8, 0, tzinfo=Z)


def _t(dia: int, hora: int, minuto: int = 0) -> datetime:
    return datetime(2026, 12, dia, hora, minuto, tzinfo=Z)


@pytest.fixture
def escenario(db, crear_cita, crear_cupo, crear_entrada_lista, reloj_fijo):
    """Todo el 16-12 salvo una cita el 18-12 (fuera del rango) y una en CEN-02.

    importadas: 3 agendadas, 2 atendidas, 2 no_asistio (30+45 min), 5 canceladas con cupo,
    1 cancelación tardía (40 min, con cancelada_en) y 1 sin registro (60 min, sin cancelada_en).
    cupos: recuperado, sin_candidatos (30), expirado (20), disponible, ofreciendo.
    """
    reloj_fijo(AHORA)
    for k in range(3):
        crear_cita(_t(16, 10 + k), box=f"A{k}", estado="agendada")
    for k in range(2):
        crear_cita(_t(16, 10 + k), box=f"T{k}", estado="atendida")
    crear_cita(_t(16, 14), box="N0", estado="no_asistio", duracion_min=30)
    crear_cita(_t(17, 14), box="N1", estado="no_asistio", duracion_min=45)
    cupo_a = crear_cupo(
        _t(16, 15),
        box="K0",
        estado="recuperado",
        duracion_min=30,
        cancelada_en=_t(16, 7),
        motivo_cancelacion="enfermedad",
    )
    crear_cupo(
        _t(16, 16),
        box="K1",
        estado="sin_candidatos",
        duracion_min=30,
        cancelada_en=_t(16, 7),
        motivo_cancelacion="enfermedad",
    )
    crear_cupo(
        _t(16, 17),
        box="K2",
        estado="expirado",
        duracion_min=20,
        cancelada_en=_t(16, 7),
        motivo_cancelacion="trabajo",
    )
    cupo_d = crear_cupo(
        _t(17, 10), box="K3", estado="disponible", cancelada_en=_t(16, 7), motivo_cancelacion="otro"
    )
    crear_cupo(
        _t(17, 11), box="K4", estado="ofreciendo", cancelada_en=_t(16, 7), motivo_cancelacion="otro"
    )
    crear_cita(
        _t(16, 18),
        box="X0",
        estado="cancelada",
        duracion_min=40,
        cancelada_en=_t(16, 7, 30),
        motivo_cancelacion="transporte",
    )
    crear_cita(_t(17, 18), box="X1", estado="cancelada", duracion_min=60)
    crear_cita(_t(16, 15), box="R0", estado="agendada", origen="recuperada")
    # fuera de rango y de otro centro
    crear_cita(_t(18, 9), box="F0", estado="no_asistio")
    crear_cita(_t(16, 9), box="C2", estado="no_asistio", centro_id="CEN-02")
    # ofertas: cupo recuperado con 2 (rechaza, acepta) y cupo disponible con 1 pendiente
    for n, (cupo, resp) in enumerate(
        ((cupo_a, "rechaza"), (cupo_a, "acepta"), (cupo_d, "pendiente")), start=1
    ):
        le = crear_entrada_lista(f"PAC-O{n}")
        db.add(Oferta(
            cupo_id=cupo.cupo_id, lista_espera_id=le.lista_espera_id, paciente_id=le.paciente_id,
            orden_en_cupo=n, posicion_en_lista=n, prioridad="Media", fecha_ingreso=le.fecha_ingreso,
            motivo="m", ofrecida_en=_t(16, 7), ofrecida_por=1, respuesta=resp,
            respondida_en=None if resp == "pendiente" else _t(16, 7, 30),
            respondida_por=None if resp == "pendiente" else 1,
        ))  # fmt: skip
    db.flush()


Q = "desde=2026-12-16&hasta=2026-12-17&centro_id=CEN-01"


def test_kpis_exactos(cliente, escenario):
    r = cliente.get(f"/api/panel/resumen?{Q}", headers=H3)
    assert r.status_code == 200, r.text
    j = r.json()
    assert j["filtros"] == {
        "desde": "2026-12-16", "hasta": "2026-12-17", "centro_id": "CEN-01",
        "especialidad_codigo": None,
    }  # fmt: skip
    assert j["kpis"] == {
        "citas_programadas": 14, "citas_recuperadas": 1, "atendidas": 2,
        "cancelaciones": 7, "cancelaciones_con_cupo": 5, "cancelaciones_tardias": 1,
        "cancelaciones_sin_registro": 1, "no_asistio": 2,
        "cupos_liberados": 5, "cupos_recuperados": 1, "cupos_perdidos": 2, "cupos_en_curso": 2,
        "tasa_recuperacion": 0.2, "horas_perdidas": 5, "minutos_perdidos": 165,
        "tasa_perdida": 0.357,
    }  # fmt: skip
    causas = {c["causa"]: (c["cantidad"], c["minutos"]) for c in j["causas_perdida"]}
    assert causas == {
        "no_asistio": (2, 75), "cancelacion_tardia": (1, 40),
        "cupo_sin_candidatos": (1, 30), "cupo_expirado": (1, 20),
    }  # fmt: skip
    assert all(c["etiqueta"] for c in j["causas_perdida"])
    assert j["ofertas"] == {
        "total": 3, "acepta": 1, "rechaza": 1, "no_contesta": 0, "expirada": 0, "pendiente": 1,
        "promedio_ofertas_por_cupo_recuperado": 2.0,
    }  # fmt: skip
    motivos = {m["motivo"]: m["cantidad"] for m in j["motivos_cancelacion"]}
    assert motivos == {"enfermedad": 2, "trabajo": 1, "otro": 2, "transporte": 1}
    esp = j["por_especialidad"]
    assert len(esp) == 1 and esp[0]["especialidad"]["codigo"] == "3"
    claves = ("citas_programadas", "no_asistio", "cupos_liberados", "cupos_recuperados")
    assert [esp[0][c] for c in claves] == [14, 2, 5, 1]
    assert esp[0]["tasa_recuperacion"] == 0.2


def test_cancelacion_sin_registro_no_suma_a_perdidas(cliente, escenario):
    k = cliente.get(f"/api/panel/resumen?{Q}", headers=H3).json()["kpis"]
    # D55: la cancelación sin cancelada_en no entra a tardías, horas ni minutos
    assert (
        k["cancelaciones"]
        == k["cancelaciones_con_cupo"]
        + k["cancelaciones_tardias"]
        + k["cancelaciones_sin_registro"]
    )
    assert k["horas_perdidas"] == k["no_asistio"] + k["cancelaciones_tardias"] + k["cupos_perdidos"]


def test_defaults_de_rango_y_filtro_especialidad(cliente, escenario):
    j = cliente.get("/api/panel/resumen?centro_id=CEN-01", headers=H3).json()
    assert j["filtros"]["desde"] == "2026-12-16" and j["filtros"]["hasta"] == "2026-12-18"
    assert j["kpis"]["no_asistio"] == 3
    j = cliente.get(f"/api/panel/resumen?{Q}&especialidad_codigo=999", headers=H3).json()
    k = j["kpis"]
    assert k["citas_programadas"] == 0 and k["tasa_perdida"] is None
    assert k["tasa_recuperacion"] is None and k["horas_perdidas"] == 0
    assert j["ofertas"]["promedio_ofertas_por_cupo_recuperado"] is None
    assert j["por_especialidad"] == []


def test_panel_expira_cupos_vencidos(cliente, escenario, reloj_fijo):
    reloj_fijo(_t(17, 12))  # cupos de 17-12 10:00 y 11:00 ya pasaron
    k = cliente.get(f"/api/panel/resumen?{Q}", headers=H3).json()["kpis"]
    assert k["cupos_en_curso"] == 0 and k["cupos_perdidos"] == 4


def test_serie_diaria_con_ceros(cliente, escenario):
    r = cliente.get("/api/panel/serie-diaria?desde=2026-12-15&hasta=2026-12-18&centro_id=CEN-01",
                    headers=H3)  # fmt: skip
    assert r.status_code == 200, r.text
    assert r.json() == [
        {"fecha": "2026-12-15", "liberados": 0, "recuperados": 0, "perdidos": 0, "no_asistio": 0},
        {"fecha": "2026-12-16", "liberados": 3, "recuperados": 1, "perdidos": 2, "no_asistio": 1},
        {"fecha": "2026-12-17", "liberados": 2, "recuperados": 0, "perdidos": 0, "no_asistio": 1},
        {"fecha": "2026-12-18", "liberados": 0, "recuperados": 0, "perdidos": 0, "no_asistio": 1},
    ]  # fmt: skip


def test_permisos_panel(cliente):
    for ruta in ("resumen", "serie-diaria"):
        assert cliente.get(f"/api/panel/{ruta}", headers=H1).status_code == 403
        assert cliente.get(f"/api/panel/{ruta}").status_code == 401
