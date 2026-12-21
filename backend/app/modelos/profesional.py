"""Profesional (maestro)."""

from __future__ import annotations

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class Profesional(Base):
    __tablename__ = "profesional"

    profesional_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    centro_id: Mapped[str | None] = mapped_column(ForeignKey("centro.centro_id"))
