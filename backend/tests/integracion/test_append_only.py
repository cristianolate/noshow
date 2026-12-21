"""historial_estado_cita y evento_auditoria son append-only (UPDATE, DELETE y TRUNCATE fallan)."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

AHORA = datetime(2026, 12, 16, 12, 0, tzinfo=ZoneInfo("America/Santiago"))


@pytest.fixture
def filas(db, crear_cita):
    cita = crear_cita(AHORA.replace(day=17))
    db.execute(
        text(
            "INSERT INTO historial_estado_cita (cita_id, estado_origen, estado_destino, momento, "
            "usuario_id) VALUES (:c, NULL, 'agendada', :t, 1)"
        ),
        {"c": cita.cita_id, "t": AHORA},
    )
    db.execute(
        text(
            "INSERT INTO evento_auditoria (momento_sistema, usuario_id, accion, interaccion, "
            "metodo_http, ruta, http_status, resultado) "
            "VALUES (:t, 1, 'R', 'read', 'GET', '/api/agenda', 200, 0)"
        ),
        {"t": AHORA},
    )


@pytest.mark.parametrize(
    "sql",
    [
        "UPDATE historial_estado_cita SET observacion = 'x'",
        "DELETE FROM historial_estado_cita",
        "TRUNCATE historial_estado_cita CASCADE",
        "UPDATE evento_auditoria SET ruta = '/otra'",
        "DELETE FROM evento_auditoria",
        "TRUNCATE evento_auditoria",
    ],
)
def test_modificar_falla(db, filas, sql):
    with pytest.raises(DBAPIError) as exc:
        with db.begin_nested():
            db.execute(text(sql))
    assert "APPEND_ONLY" in str(exc.value)


def test_insertar_funciona(db, filas):
    n = db.execute(text("SELECT count(*) FROM evento_auditoria")).scalar_one()
    assert n >= 1
