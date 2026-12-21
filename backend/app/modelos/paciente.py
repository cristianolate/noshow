"""Paciente (solo identificador; sin datos clínicos)."""

from __future__ import annotations

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class Paciente(Base):
    __tablename__ = "paciente"

    paciente_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    tipo_identificador_codigo: Mapped[str | None] = mapped_column(String(20))
