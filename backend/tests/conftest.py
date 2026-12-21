"""Fixtures base. Las pruebas de integración usan `noshow_test` (D59)."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import get_settings
from app.db import get_db
from app.main import app


@pytest.fixture(scope="session")
def engine_test():
    eng = create_engine(get_settings().database_url_test, pool_pre_ping=True)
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
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
