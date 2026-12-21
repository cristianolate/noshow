"""Acumulador de entidades auditadas por request y escritores de eventos (§22.7, D60).

Los servicios llaman `auditar("Patient", id)`; el middleware lee la lista al terminar el request.
"""

from __future__ import annotations

from contextvars import ContextVar
from typing import Any, Protocol

from sqlalchemy.orm import Session, sessionmaker

from app.db import SessionLocal
from app.modelos import EventoAuditoria

MAX_ENTIDADES = 500

_entidades: ContextVar[list[dict[str, str]] | None] = ContextVar(
    "entidades_auditoria", default=None
)


def iniciar_entidades() -> list[dict[str, str]]:
    lista: list[dict[str, str]] = []
    _entidades.set(lista)
    return lista


def auditar(tipo: str, id_: object) -> None:
    """Registra un recurso tocado o expuesto en el request actual (sin duplicados)."""
    lista = _entidades.get()
    if lista is None:
        return
    ent = {"tipo": tipo, "id": str(id_)}
    if len(lista) <= MAX_ENTIDADES and ent not in lista:
        lista.append(ent)


class EscritorAuditoria(Protocol):
    def escribir(self, datos: dict[str, Any]) -> None: ...


class EscritorSesionPropia:
    """Producción: sesión y transacción propias, independientes del caso de uso."""

    def escribir(self, datos: dict[str, Any]) -> None:
        with SessionLocal() as s:
            s.add(EventoAuditoria(**datos))
            s.commit()


class EscritorSavepoint:
    """Pruebas: sesión propia sobre la conexión de la prueba, con su propio SAVEPOINT."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def escribir(self, datos: dict[str, Any]) -> None:
        fabrica = sessionmaker(bind=self._db.connection(), join_transaction_mode="create_savepoint")
        with fabrica() as s:
            s.add(EventoAuditoria(**datos))
            s.commit()


def obtener_escritor() -> EscritorAuditoria:
    return EscritorSesionPropia()
