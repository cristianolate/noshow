"""Fixtures base. Las pruebas de integración usan `noshow_test` (D59, spec §14.1).

Al iniciar la sesión se aplica `alembic upgrade head` y se siembran (con commit) los centros
CEN-01/CEN-02, los usuarios y los catálogos N231. Cada prueba corre en un SAVEPOINT con rollback.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable, Iterator
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from alembic import command
from app.auditoria import EscritorSavepoint, obtener_escritor
from app.config import get_settings
from app.db import get_db
from app.main import app
from app.modelos import (
    Centro,
    Cita,
    Cupo,
    HistorialAsistencia,
    ListaEspera,
    Paciente,
    Profesional,
)
from app.reloj import get_reloj
from app.semillas.cargar import cargar_catalogos, cargar_usuarios

BACKEND = Path(__file__).resolve().parents[1]
ESPECIALIDAD_DEFECTO = "3"  # Cardiología (catálogo N231)


def config_alembic(url: str) -> Config:
    cfg = Config(str(BACKEND / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND / "alembic"))
    cfg.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    return cfg


def _sembrar(engine) -> None:
    with sessionmaker(bind=engine)() as s:
        for n, deis in (("CEN-01", "100001"), ("CEN-02", "100002")):
            s.execute(
                text(
                    "INSERT INTO centro (centro_id, nombre, codigo_deis, region_codigo, "
                    "comuna_codigo) VALUES (:id, :n, :d, '13', '13123') "
                    "ON CONFLICT (centro_id) DO NOTHING"
                ),
                {"id": n, "n": f"Centro ficticio {n}", "d": deis},
            )
        cargar_catalogos(s)
        cargar_usuarios(s)
        s.commit()


@pytest.fixture(scope="session")
def engine_test():
    url = get_settings().database_url_test
    command.upgrade(config_alembic(url), "head")
    eng = create_engine(url, pool_pre_ping=True)
    _sembrar(eng)
    yield eng
    eng.dispose()


@pytest.fixture
def db(engine_test) -> Iterator[Session]:
    """Sesión por prueba dentro de un SAVEPOINT con rollback (D59)."""
    conexion = engine_test.connect()
    trans = conexion.begin()
    sesion = sessionmaker(bind=conexion, join_transaction_mode="create_savepoint")()
    try:
        yield sesion
    finally:
        sesion.close()
        trans.rollback()
        conexion.close()


@pytest.fixture
def cliente(db: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[obtener_escritor] = lambda: EscritorSavepoint(db)
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def reloj_fijo() -> Iterator[Callable[[datetime], datetime]]:
    """`reloj_fijo(ahora)` fija el reloj simulado en `ahora` (con zona) durante la prueba."""
    reloj = get_reloj()
    original = (reloj.modo, reloj.offset)

    def fijar(ahora: datetime) -> datetime:
        reloj.modo = "simulado"
        reloj.offset = ahora - datetime.now(reloj.zona)
        return ahora

    yield fijar
    reloj.modo, reloj.offset = original


# ===== Fábricas (operan sobre la sesión `db`; hacen flush, no commit) =====
_seq = itertools.count(1)


@pytest.fixture
def crear_centro(db: Session) -> Callable[..., Centro]:
    def fabrica(centro_id: str | None = None, **kw) -> Centro:
        n = next(_seq)
        centro = Centro(
            centro_id=centro_id or f"CEN-T{n:03d}",
            nombre=kw.pop("nombre", f"Centro de prueba {n}"),
            codigo_deis=kw.pop("codigo_deis", f"9{n:05d}"),
            region_codigo=kw.pop("region_codigo", "13"),
            comuna_codigo=kw.pop("comuna_codigo", "13123"),
        )
        db.add(centro)
        db.flush()
        return centro

    return fabrica


def _paciente(db: Session, paciente_id: str) -> Paciente:
    p = db.get(Paciente, paciente_id)
    if p is None:
        p = Paciente(paciente_id=paciente_id)
        db.add(p)
        db.flush()
    return p


@pytest.fixture
def crear_cita(db: Session) -> Callable[..., Cita]:
    def fabrica(
        inicio: datetime,
        *,
        centro_id: str = "CEN-01",
        box: str = "BOX-1",
        duracion_min: int = 30,
        estado: str = "agendada",
        paciente_id: str | None = None,
        profesional_id: str | None = None,
        especialidad_codigo: str = ESPECIALIDAD_DEFECTO,
        cita_id: str | None = None,
        **kw,
    ) -> Cita:
        n = next(_seq)
        paciente_id = paciente_id or f"PAC-T{n:04d}"
        profesional_id = profesional_id or f"PRO-{centro_id}"
        _paciente(db, paciente_id)
        if db.get(Profesional, profesional_id) is None:
            db.add(Profesional(profesional_id=profesional_id, centro_id=centro_id))
            db.flush()
        cita = Cita(
            cita_id=cita_id or f"CIT-T{n:05d}",
            centro_id=centro_id,
            profesional_id=profesional_id,
            box=box,
            especialidad_codigo=especialidad_codigo,
            paciente_id=paciente_id,
            fecha_hora=inicio,
            duracion_min=duracion_min,
            fecha_hora_fin=inicio + timedelta(minutes=duracion_min),
            estado=estado,
            **kw,
        )
        db.add(cita)
        db.flush()
        return cita

    return fabrica


@pytest.fixture
def crear_entrada_lista(db: Session) -> Callable[..., ListaEspera]:
    def fabrica(
        paciente_id: str,
        *,
        centro_id: str = "CEN-01",
        especialidad_codigo: str = ESPECIALIDAD_DEFECTO,
        prioridad: str = "Media",
        fecha_ingreso: date = date(2026, 11, 1),
        estado: str = "activa",
    ) -> ListaEspera:
        _paciente(db, paciente_id)
        e = ListaEspera(
            paciente_id=paciente_id,
            especialidad_codigo=especialidad_codigo,
            centro_id=centro_id,
            prioridad=prioridad,
            fecha_ingreso=fecha_ingreso,
            estado=estado,
        )
        db.add(e)
        db.flush()
        return e

    return fabrica


@pytest.fixture
def crear_historial(db: Session) -> Callable[..., HistorialAsistencia]:
    def fabrica(
        paciente_id: str, fecha: date, estado_final: str = "no_asistio"
    ) -> HistorialAsistencia:
        _paciente(db, paciente_id)
        h = HistorialAsistencia(paciente_id=paciente_id, fecha=fecha, estado_final=estado_final)
        db.add(h)
        db.flush()
        return h

    return fabrica


@pytest.fixture
def crear_cupo(db: Session, crear_cita: Callable[..., Cita]) -> Callable[..., Cupo]:
    """Crea una cita `cancelada` y su cupo (estado `disponible` por defecto)."""

    def fabrica(inicio: datetime, *, estado: str = "disponible", **kw) -> Cupo:
        cita = crear_cita(inicio, estado="cancelada", **kw)
        cupo = Cupo(
            cita_origen_id=cita.cita_id,
            centro_id=cita.centro_id,
            profesional_id=cita.profesional_id,
            box=cita.box,
            especialidad_codigo=cita.especialidad_codigo,
            tipo_consulta_codigo=cita.tipo_consulta_codigo,
            fecha_hora=cita.fecha_hora,
            fecha_hora_fin=cita.fecha_hora_fin,
            duracion_min=cita.duracion_min,
            estado=estado,
            liberado_en=inicio - timedelta(hours=3),
        )
        db.add(cupo)
        db.flush()
        return cupo

    return fabrica


@pytest.fixture
def reiniciar_secuencia_rec(db: Session) -> None:
    """La secuencia REC no se revierte con el rollback: se reinicia dentro de la transacción."""
    db.execute(text("ALTER SEQUENCE seq_cita_recuperada RESTART WITH 1"))
