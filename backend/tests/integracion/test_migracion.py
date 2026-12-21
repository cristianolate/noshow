"""Migración 0001: upgrade, downgrade base limpio, re-upgrade; objetos clave de §7.

Usa la BD `noshow_test_importacion` (D59) para no tocar `noshow_test`, que comparte la sesión.
"""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine, inspect, text

from alembic import command
from app.config import get_settings
from tests.conftest import config_alembic

TABLAS = {
    "especialidad", "catalogo_n231", "centro", "usuario", "paciente", "profesional", "cita",
    "historial_estado_cita", "lista_espera", "cupo", "oferta", "historial_asistencia",
    "recordatorio", "evento_auditoria", "configuracion",
}  # fmt: skip


@pytest.fixture(scope="module")
def url() -> str:
    return get_settings().database_url_test.rsplit("_test", 1)[0] + "_test_importacion"


def _tablas(eng) -> set[str]:
    return set(inspect(eng).get_table_names()) - {"alembic_version"}


def test_upgrade_downgrade_upgrade(url):
    cfg = config_alembic(url)
    eng = create_engine(url)
    try:
        command.downgrade(cfg, "base")
        assert _tablas(eng) == set()
        with eng.connect() as c:
            assert c.execute(text("SELECT to_regclass('seq_cita_recuperada')")).scalar() is None
        command.upgrade(cfg, "head")
        assert TABLAS <= _tablas(eng)
        with eng.connect() as c:
            assert c.execute(text("SELECT nextval('seq_cita_recuperada')")).scalar() == 1
            c.rollback()
        command.downgrade(cfg, "base")
        assert _tablas(eng) == set()
        command.upgrade(cfg, "head")
    finally:
        eng.dispose()


def test_indices_y_restricciones(db):
    idx = {
        r[0]
        for r in db.execute(text("SELECT indexname FROM pg_indexes WHERE schemaname = 'public'"))
    }
    assert {
        "idx_cita_fecha_centro", "idx_cita_paciente_fecha", "uq_lista_espera_activa",
        "idx_lista_espera_orden", "idx_cupo_fecha_estado", "uq_oferta_pendiente_por_cupo",
        "idx_oferta_paciente_pendiente", "idx_oferta_fecha", "idx_hist_asist_paciente",
        "idx_auditoria_fecha", "idx_auditoria_entidades",
    } <= idx  # fmt: skip
    restr = {r[0] for r in db.execute(text("SELECT conname FROM pg_constraint"))}
    assert {"cita_box_sin_solape", "fk_cita_cupo_origen", "fk_le_cupo"} <= restr


def test_prioridad_orden_generada(db, crear_entrada_lista):
    e = crear_entrada_lista("PAC-T9100", prioridad="Baja")
    db.refresh(e)
    assert e.prioridad_orden == 3
