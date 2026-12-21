from datetime import datetime, timedelta

import pytest

from app.dominio.liberacion import libera_cupo

CITA = datetime.fromisoformat("2026-12-16T10:00:00-03:00")


@pytest.mark.parametrize(
    ("antes", "esperado"),
    [
        (timedelta(minutes=60), (True, None)),
        (timedelta(minutes=59, seconds=59), (False, "MENOS_DE_60_MIN")),
        (timedelta(minutes=30), (False, "MENOS_DE_60_MIN")),
        (timedelta(minutes=-5), (False, "MENOS_DE_60_MIN")),
        (timedelta(days=2), (True, None)),
    ],
)
def test_cancelada(antes, esperado):
    assert libera_cupo("cancelada", CITA, CITA - antes) == esperado


def test_no_asistio():
    assert libera_cupo("no_asistio", CITA, CITA - timedelta(days=1)) == (
        False,
        "NO_ASISTIO_NO_LIBERA",
    )


@pytest.mark.parametrize("destino", ["confirmada", "llego", "atendida", "agendada"])
def test_otros_destinos(destino):
    assert libera_cupo(destino, CITA, CITA - timedelta(days=1)) == (False, None)
