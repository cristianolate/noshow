"""R5: las ofertas son inmutables salvo registrar la respuesta una vez (§7, §8.5 punto 4).

La parte «DELETE /api/ofertas/{id} → 405» se completa en S2-08 (cuando existan las rutas).
"""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.errores import traducir_integridad
from app.modelos import Cupo, Oferta

T0 = datetime(2026, 12, 17, 10, 0, tzinfo=ZoneInfo("America/Santiago"))
AHORA = datetime(2026, 12, 16, 12, 0, tzinfo=ZoneInfo("America/Santiago"))


@pytest.fixture
def oferta(db, crear_cita, crear_entrada_lista) -> Oferta:
    cita = crear_cita(T0, estado="cancelada")
    cupo = Cupo(
        cita_origen_id=cita.cita_id,
        centro_id=cita.centro_id,
        profesional_id=cita.profesional_id,
        box=cita.box,
        especialidad_codigo=cita.especialidad_codigo,
        fecha_hora=cita.fecha_hora,
        fecha_hora_fin=cita.fecha_hora_fin,
        duracion_min=cita.duracion_min,
        estado="ofreciendo",
        liberado_en=AHORA,
    )
    db.add(cupo)
    entrada = crear_entrada_lista("PAC-T9001", prioridad="Alta")
    db.flush()
    o = Oferta(
        cupo_id=cupo.cupo_id,
        lista_espera_id=entrada.lista_espera_id,
        paciente_id="PAC-T9001",
        orden_en_cupo=1,
        posicion_en_lista=1,
        prioridad="Alta",
        fecha_ingreso=date(2026, 11, 1),
        motivo="Primera de la lista",
        ofrecida_en=AHORA,
        ofrecida_por=1,
    )
    db.add(o)
    db.flush()
    return o


def _falla(db, sql: str, **params) -> DBAPIError:
    with pytest.raises(DBAPIError) as exc:
        with db.begin_nested():
            db.execute(text(sql), params)
    assert "OFERTA_INMUTABLE" in str(exc.value)
    return exc.value


def test_delete_falla(db, oferta):
    e = _falla(db, "DELETE FROM oferta WHERE oferta_id = :i", i=oferta.oferta_id)
    assert traducir_integridad(e).codigo == "OFERTA_INMUTABLE"


def test_truncate_falla(db, oferta):
    _falla(db, "TRUNCATE oferta CASCADE")


def test_update_de_campo_inmutable_falla(db, oferta):
    _falla(db, "UPDATE oferta SET motivo = 'otro' WHERE oferta_id = :i", i=oferta.oferta_id)


def test_pendiente_a_respuesta_final_funciona(db, oferta):
    db.execute(
        text(
            "UPDATE oferta SET respuesta = 'acepta', respondida_en = :t, respondida_por = 1 "
            "WHERE oferta_id = :i"
        ),
        {"t": AHORA, "i": oferta.oferta_id},
    )
    fila = db.execute(
        text("SELECT respuesta FROM oferta WHERE oferta_id = :i"), {"i": oferta.oferta_id}
    ).scalar_one()
    assert fila == "acepta"


def test_respuesta_ya_registrada_no_se_cambia(db, oferta):
    db.execute(
        text("UPDATE oferta SET respuesta = 'rechaza' WHERE oferta_id = :i"),
        {"i": oferta.oferta_id},
    )
    _falla(db, "UPDATE oferta SET respuesta = 'acepta' WHERE oferta_id = :i", i=oferta.oferta_id)


def test_volver_a_pendiente_falla(db, oferta):
    _falla(db, "UPDATE oferta SET respuesta = 'pendiente' WHERE oferta_id = :i", i=oferta.oferta_id)


def test_no_existen_rutas_de_borrado_ni_edicion(cliente, oferta):
    h = {"X-Usuario-Id": "1"}
    for metodo in ("delete", "put", "patch"):
        r = getattr(cliente, metodo)(f"/api/ofertas/{oferta.oferta_id}", headers=h)
        assert r.status_code == 405, metodo
