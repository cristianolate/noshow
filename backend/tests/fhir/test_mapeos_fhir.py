"""Cada estado interno tiene exactamente un mapeo FHIR (§22.4.2, §22.2 punto 2)."""

from __future__ import annotations

from app.dominio.estados import TRANSICIONES
from app.fhir import mapeos as m
from app.servicios.agenda import ESTADOS


def test_estados_de_cita_completos_y_unicos():
    assert set(m.ESTADO_CITA) == set(TRANSICIONES) == set(ESTADOS)
    assert set(m.ESTADO_CITA_DISPLAY) == set(TRANSICIONES)
    assert len({v[0] for v in m.ESTADO_CITA.values()}) == len(m.ESTADO_CITA)
    assert m.ESTADO_CITA["agendada"] == ("pending", "needs-action")
    assert m.ESTADO_CITA["no_asistio"] == ("noshow", "accepted")
    assert m.ESTADO_CITA["cancelada"] == ("cancelled", "declined")


def test_cadena_r1_es_el_ciclo_fhir():
    cadena = ["agendada", "confirmada", "llego", "atendida"]
    assert [m.ESTADO_CITA[e][0] for e in cadena] == ["pending", "booked", "arrived", "fulfilled"]


def test_estados_de_cupo_y_oferta_completos(db):
    assert set(m.CUPO_SLOT) == {
        "disponible",
        "ofreciendo",
        "sin_candidatos",
        "recuperado",
        "expirado",
    }
    assert m.CUPO_SLOT["ofreciendo"] == "busy-tentative"
    assert m.CUPO_SLOT["expirado"] == "busy-unavailable"
    assert set(m.OFERTA_TASK) == {"pendiente", "acepta", "rechaza", "no_contesta", "expirada"}
    assert m.OFERTA_TASK["rechaza"] == ("rejected", "rechaza")
    assert m.OFERTA_TASK["acepta"] == ("completed", "acepta")


def test_estados_coinciden_con_los_check_de_la_bd(db):
    """Si la BD admite un estado nuevo y falta su mapeo, esta prueba falla."""
    from sqlalchemy import text

    def check(tabla: str, col: str) -> set[str]:
        defn = db.execute(
            text(
                "SELECT pg_get_constraintdef(c.oid) FROM pg_constraint c "
                "JOIN pg_class t ON t.oid = c.conrelid "
                "WHERE t.relname = :t AND c.contype = 'c' "
                "AND pg_get_constraintdef(c.oid) ILIKE :p"
            ),
            {"t": tabla, "p": f"%{col}%IN%"},
        ).scalar()
        import re

        return set(re.findall(r"'([a-z_]+)'", defn))

    assert check("cita", "estado") == set(m.ESTADO_CITA)
    assert check("cupo", "estado") == set(m.CUPO_SLOT)
    assert check("oferta", "respuesta") == set(m.OFERTA_TASK)
    assert check("lista_espera", "estado") == set(m.LISTA_ESPERA_SERVICEREQUEST)


def test_prioridad():
    assert m.PRIORIDAD_FHIR == {"Alta": "urgent", "Media": "routine", "Baja": "routine"}
