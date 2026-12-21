"""Recordatorio telefónico registrado por la secretaria."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class Recordatorio(Base):
    __tablename__ = "recordatorio"

    recordatorio_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    cita_id: Mapped[str] = mapped_column(ForeignKey("cita.cita_id"))
    registrado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.usuario_id"))
    resultado: Mapped[str] = mapped_column(String(20))
    observacion: Mapped[str | None] = mapped_column(Text)
