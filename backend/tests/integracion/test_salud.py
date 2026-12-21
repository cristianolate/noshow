from sqlalchemy.exc import OperationalError


def test_salud_ok(cliente):
    r = cliente.get("/api/salud")
    assert r.status_code == 200
    assert r.json() == {"estado": "ok", "bd": "ok"}


def test_salud_bd_caida(cliente, db, monkeypatch):
    def falla(*a, **k):
        raise OperationalError("SELECT 1", {}, Exception("sin conexión"))

    monkeypatch.setattr(db, "execute", falla)
    r = cliente.get("/api/salud")
    assert r.status_code == 200
    assert r.json() == {"estado": "ok", "bd": "error"}


def test_error_formato_unico(cliente):
    r = cliente.get("/api/no-existe")
    assert r.status_code == 404
    assert r.json()["error"]["codigo"] == "NO_ENCONTRADO"
