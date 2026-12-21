"""Evento de auditoría (append-only, §22.7)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    CHAR,
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    SmallInteger,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import INET, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class EventoAuditoria(Base):
    __tablename__ = "evento_auditoria"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    registrado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    momento_sistema: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuario.usuario_id"))
    accion: Mapped[str] = mapped_column(CHAR(1))
    interaccion: Mapped[str] = mapped_column(String(30))
    metodo_http: Mapped[str] = mapped_column(String(10))
    ruta: Mapped[str] = mapped_column(Text)
    http_status: Mapped[int] = mapped_column(SmallInteger)
    resultado: Mapped[int] = mapped_column(SmallInteger)
    entidades: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, server_default=text("'[]'::jsonb")
    )
    entidades_truncadas: Mapped[bool] = mapped_column(Boolean, server_default=text("false"))
    ip_origen: Mapped[str | None] = mapped_column(INET)
