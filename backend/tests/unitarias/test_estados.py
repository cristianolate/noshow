import itertools

import pytest

from app.dominio.estados import TRANSICIONES, acciones_permitidas, validar_transicion
from app.errores import ErrorNegocio

ESTADOS = list(TRANSICIONES)
COMBOS = list(itertools.product(ESTADOS, ESTADOS))


def test_hay_36_combinaciones_y_7_validas():
    assert len(COMBOS) == 36
    assert sum(len(v) for v in TRANSICIONES.values()) == 7


@pytest.mark.parametrize(("origen", "destino"), COMBOS)
def test_transicion(origen, destino):
    if destino in TRANSICIONES[origen]:
        validar_transicion(origen, destino)
    else:
        with pytest.raises(ErrorNegocio) as ei:
            validar_transicion(origen, destino)
        assert ei.value.codigo == "TRANSICION_INVALIDA"
        assert ei.value.status == 409
        assert ei.value.detalle == {
            "estado_actual": origen,
            "estado_solicitado": destino,
            "permitidos": acciones_permitidas(origen),
        }


def test_agendada_no_pasa_a_llego():
    with pytest.raises(ErrorNegocio):
        validar_transicion("agendada", "llego")


@pytest.mark.parametrize(
    ("estado", "esperado"),
    [
        ("agendada", ["cancelada", "confirmada", "no_asistio"]),
        ("confirmada", ["cancelada", "llego", "no_asistio"]),
        ("llego", ["atendida"]),
        ("atendida", []),
        ("cancelada", []),
        ("no_asistio", []),
    ],
)
def test_acciones_permitidas(estado, esperado):
    assert acciones_permitidas(estado) == esperado
