from datetime import datetime
from zoneinfo import ZoneInfo

H = {"X-Usuario-Id": "1"}
SCL = ZoneInfo("America/Santiago")


def test_catalogos_forma(cliente):
    r = cliente.get("/api/catalogos", headers=H)
    assert r.status_code == 200
    j = r.json()
    assert set(j) == {
        "centros",
        "especialidades",
        "estados_cita",
        "motivos_cancelacion",
        "fechas_con_agenda",
    }
    c = next(c for c in j["centros"] if c["centro_id"] == "CEN-01")
    assert set(c) == {"centro_id", "nombre", "codigo_deis", "region", "comuna"}
    assert c["region"]["codigo"] == "13" and c["region"]["glosa"] != "13"
    assert c["comuna"]["codigo"] == "13123" and c["comuna"]["glosa"] != "13123"
    assert any(e["codigo"] == "3" for e in j["especialidades"])
    assert [e["valor"] for e in j["estados_cita"]] == [
        "agendada",
        "confirmada",
        "llego",
        "atendida",
        "cancelada",
        "no_asistio",
    ]
    assert "paciente_avisa" in [m["valor"] for m in j["motivos_cancelacion"]]


def test_fechas_con_agenda_desde_la_bd(cliente, crear_cita):
    for n, dia in enumerate((18, 16, 17, 16)):
        crear_cita(datetime(2026, 12, dia, 10, 0, tzinfo=SCL), box=f"BOX-{n}")
    # una cita cerca de medianoche local cuenta en su fecha de Santiago
    crear_cita(datetime(2026, 12, 18, 23, 30, tzinfo=SCL), box="BOX-NOCHE")
    j = cliente.get("/api/catalogos", headers=H).json()
    assert j["fechas_con_agenda"] == ["2026-12-16", "2026-12-17", "2026-12-18"]
