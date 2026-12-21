from datetime import datetime, timedelta

from app.config import get_settings
from app.reloj import get_reloj, leer_offset

H = {"X-Usuario-Id": "1"}


def test_get_reloj_forma(cliente, reloj_fijo):
    reloj_fijo(datetime.fromisoformat("2026-12-16T09:30:00-03:00"))
    r = cliente.get("/api/sistema/reloj", headers=H)
    assert r.status_code == 200
    j = r.json()
    assert set(j) == {"ahora", "fecha_referencia", "modo", "editable"}
    assert j["fecha_referencia"] == "2026-12-16"
    assert j["modo"] == "simulado"
    assert j["editable"] is True


def test_put_fija_y_avanza(cliente, reloj_fijo, db):
    reloj_fijo(datetime.fromisoformat("2026-12-16T12:00:00-03:00"))
    objetivo = "2026-12-17T09:30:00-03:00"
    r = cliente.put("/api/sistema/reloj", json={"ahora": objetivo}, headers={"X-Usuario-Id": "3"})
    assert r.status_code == 200
    ahora = datetime.fromisoformat(r.json()["ahora"])
    assert abs(ahora - datetime.fromisoformat(objetivo)) < timedelta(seconds=5)
    assert r.json()["fecha_referencia"] == "2026-12-17"
    # persistido y avanza en tiempo real
    assert leer_offset(db) is not None
    assert get_reloj().ahora() >= ahora


def test_reiniciar_vuelve_a_reloj_inicial(cliente, reloj_fijo):
    reloj_fijo(datetime.fromisoformat("2026-12-18T10:00:00-03:00"))
    r = cliente.post("/api/sistema/reloj/reiniciar", headers=H)
    assert r.status_code == 200
    ahora = datetime.fromisoformat(r.json()["ahora"])
    assert abs(ahora - get_settings().reloj_inicial) < timedelta(seconds=5)
    assert r.json()["fecha_referencia"] == "2026-12-16"


def test_modo_real_no_editable(cliente, reloj_fijo):
    reloj_fijo(datetime.fromisoformat("2026-12-16T12:00:00-03:00"))
    get_reloj().modo = "real"
    g = cliente.get("/api/sistema/reloj", headers=H).json()
    assert g["modo"] == "real" and g["editable"] is False
    for r in (
        cliente.put("/api/sistema/reloj", json={"ahora": "2026-12-17T09:30:00-03:00"}, headers=H),
        cliente.post("/api/sistema/reloj/reiniciar", headers=H),
    ):
        assert r.status_code == 409
        assert r.json()["error"]["codigo"] == "RELOJ_NO_EDITABLE"


def test_put_sin_zona_422(cliente, reloj_fijo):
    reloj_fijo(datetime.fromisoformat("2026-12-16T12:00:00-03:00"))
    r = cliente.put("/api/sistema/reloj", json={"ahora": "2026-12-17T09:30:00"}, headers=H)
    assert r.status_code == 422
