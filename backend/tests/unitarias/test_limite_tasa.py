"""D121: límite de tasa por IP en memoria."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.config import Settings
from app.limite_tasa import LimiteTasa


def _cliente(maximo, t):
    app = FastAPI()

    @app.get("/api/x")
    def x():
        return {"ok": True}

    @app.get("/api/salud")
    def salud():
        return {"ok": True}

    app.add_middleware(LimiteTasa, maximo=maximo, reloj=lambda: t[0])
    return TestClient(app)


def test_excede_el_maximo_devuelve_429_con_retry_after():
    t = [0.0]
    c = _cliente(3, t)
    assert [c.get("/api/x").status_code for _ in range(3)] == [200, 200, 200]
    r = c.get("/api/x")
    assert r.status_code == 429 and int(r.headers["Retry-After"]) >= 1
    assert r.json()["error"]["codigo"] == "DEMASIADAS_SOLICITUDES"


def test_la_ventana_se_libera_y_salud_esta_exenta():
    t = [0.0]
    c = _cliente(2, t)
    c.get("/api/x")
    c.get("/api/x")
    assert c.get("/api/salud").status_code == 200
    t[0] = 61.0
    assert c.get("/api/x").status_code == 200


def test_cero_desactiva():
    c = _cliente(0, [0.0])
    assert all(c.get("/api/x").status_code == 200 for _ in range(20))


def test_configuracion_por_defecto_desactivada_en_desarrollo():
    assert Settings().rate_limit_por_min == 0
