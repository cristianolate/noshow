"""Catálogos NT N°231."""

from __future__ import annotations

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class Especialidad(Base):
    __tablename__ = "especialidad"

    codigo: Mapped[str] = mapped_column(String(20), primary_key=True)
    glosa: Mapped[str] = mapped_column(Text)


class CatalogoN231(Base):
    __tablename__ = "catalogo_n231"

    tipo: Mapped[str] = mapped_column(String(30), primary_key=True)
    codigo: Mapped[str] = mapped_column(String(20), primary_key=True)
    glosa: Mapped[str] = mapped_column(Text)
    codigo_padre: Mapped[str | None] = mapped_column(String(20))
