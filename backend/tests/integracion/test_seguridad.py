"""Seguridad por cabecera y matriz de permisos (§10.2, §10.12)."""

from typing import Annotated

import pytest
from fastapi import APIRouter, Depends, FastAPI
from fastapi.testclient import TestClient

from app.db import get_db
from app.errores import registrar_manejadores
from app.modelos import Usuario
from app.seguridad import MATRIZ, permiso

SECRETARIA, SECRETARIA2, JEFA = 1, 2, 3


@pytest.fixture
def cliente_matriz(db):
    """App mínima con una ruta por recurso de la matriz (los routers reales la usan igual)."""
    app = FastAPI()
    registrar_manejadores(app)
    r = APIRouter()
    for recurso in MATRIZ:

        def ruta(u: Annotated[Usuario, Depends(permiso(recurso))]):
            return {"rol": u.rol}

        r.add_api_route(f"/{recurso}", ruta, methods=["GET"])
    app.include_router(r)
    app.dependency_overrides[get_db] = lambda: db
    return TestClient(app)


def test_sin_cabecera_401(cliente):
    r = cliente.get("/api/catalogos")
    assert r.status_code == 401
    assert r.json()["error"]["codigo"] == "USUARIO_REQUERIDO"


@pytest.mark.parametrize("valor", ["9999", "abc", "0"])
def test_usuario_inexistente_401(cliente, valor):
    r = cliente.get("/api/catalogos", headers={"X-Usuario-Id": valor})
    assert r.status_code == 401
    assert r.json()["error"]["codigo"] == "USUARIO_INVALIDO"


def test_usuario_inactivo_401(cliente, db):
    db.get(Usuario, SECRETARIA).activo = False
    db.flush()
    r = cliente.get("/api/catalogos", headers={"X-Usuario-Id": "1"})
    assert r.status_code == 401
    assert r.json()["error"]["codigo"] == "USUARIO_INVALIDO"


def test_rutas_publicas_sin_cabecera(cliente):
    assert cliente.get("/api/salud").status_code == 200
    r = cliente.get("/api/usuarios")
    assert r.status_code == 200
    assert [u["usuario_id"] for u in r.json()] == [1, 2, 3]
    assert set(r.json()[0]) == {"usuario_id", "nombre", "rol", "centro_id"}


@pytest.mark.parametrize(
    ("recurso", "usuario", "esperado"),
    [
        (recurso, uid, 200 if rol in roles else 403)
        for recurso, roles in MATRIZ.items()
        for uid, rol in ((SECRETARIA, "secretaria"), (SECRETARIA2, "secretaria"), (JEFA, "jefa"))
    ],
)
def test_matriz_de_permisos(cliente_matriz, recurso, usuario, esperado):
    r = cliente_matriz.get(f"/{recurso}", headers={"X-Usuario-Id": str(usuario)})
    assert r.status_code == esperado
    if esperado == 403:
        assert r.json()["error"]["codigo"] == "ROL_NO_AUTORIZADO"


def test_matriz_coincide_con_spec():
    assert MATRIZ["escritura"] == {"secretaria"}
    assert MATRIZ["panel"] == {"jefa"}
    assert MATRIZ["auditoria"] == {"jefa"}
    assert MATRIZ["lectura"] == {"secretaria", "jefa"}
    assert MATRIZ["reloj"] == {"secretaria", "jefa"}


def test_formato_unico_en_404_405_422(cliente):
    h = {"X-Usuario-Id": "1"}
    for r in (
        cliente.get("/api/no-existe"),
        cliente.post("/api/salud"),
        cliente.put("/api/sistema/reloj", json={"ahora": "no-es-fecha"}, headers=h),
    ):
        err = r.json()["error"]
        assert set(err) == {"codigo", "mensaje", "detalle"}
    assert cliente.get("/api/no-existe").status_code == 404
    assert cliente.post("/api/salud").status_code == 405
    r = cliente.put("/api/sistema/reloj", json={"ahora": "no-es-fecha"}, headers=h)
    assert r.status_code == 422
    assert r.json()["error"]["codigo"] == "VALIDACION"
