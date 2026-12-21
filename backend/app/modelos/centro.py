"""Centro (maestro)."""

from __future__ import annotations

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class Centro(Base):
    __tablename__ = "centro"

    centro_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    nombre: Mapped[str] = mapped_column(Text)
    codigo_deis: Mapped[str] = mapped_column(String(20), unique=True)
    region_codigo: Mapped[str] = mapped_column(String(20))
    comuna_codigo: Mapped[str] = mapped_column(String(20))
