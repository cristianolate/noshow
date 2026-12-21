"""R6: la restricción `cita_box_sin_solape` y su traducción a BOX_OCUPADO (§8.6)."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy.exc import IntegrityError

from app.errores import ErrorNegocio, traducir_integridad

T0 = datetime(2026, 12, 17, 10, 0, tzinfo=ZoneInfo("America/Santiago"))


def _min(m: int):
    from datetime import timedelta

    return T0 + timedelta(minutes=m)


def test_solapada_en_mismo_box_es_rechazada(db, crear_cita):
    crear_cita(T0, duracion_min=30)
    with pytest.raises(IntegrityError) as exc:
        with db.begin_nested():
            crear_cita(_min(15), duracion_min=30)
    err = traducir_integridad(exc.value)
    assert isinstance(err, ErrorNegocio)
    assert (err.codigo, err.status) == ("BOX_OCUPADO", 409)


def test_adyacente_se_permite(db, crear_cita):
    crear_cita(T0, duracion_min=30)
    crear_cita(_min(30), duracion_min=30)


def test_mismo_box_en_otro_centro_se_permite(db, crear_cita):
    crear_cita(T0, centro_id="CEN-01")
    crear_cita(T0, centro_id="CEN-02")


def test_solape_con_cita_cancelada_se_permite(db, crear_cita):
    crear_cita(T0, estado="cancelada")
    crear_cita(T0)


def test_otro_box_mismo_horario_se_permite(db, crear_cita):
    crear_cita(T0, box="BOX-1")
    crear_cita(T0, box="BOX-2")


def test_traduccion_ignora_otros_errores():
    assert traducir_integridad(ValueError("otra cosa")) is None
