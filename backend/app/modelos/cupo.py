"""Cupo liberado por una cancelación (R2)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class Cupo(Base):
    __tablename__ = "cupo"

    cupo_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    cita_origen_id: Mapped[str] = mapped_column(ForeignKey("cita.cita_id"), unique=True)
    centro_id: Mapped[str] = mapped_column(ForeignKey("centro.centro_id"))
    profesional_id: Mapped[str] = mapped_column(ForeignKey("profesional.profesional_id"))
    box: Mapped[str] = mapped_column(String(30))
    especialidad_codigo: Mapped[str] = mapped_column(ForeignKey("especialidad.codigo"))
    tipo_consulta_codigo: Mapped[str | None] = mapped_column(String(20))
    fecha_hora: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    fecha_hora_fin: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    duracion_min: Mapped[int] = mapped_column(Integer)
    estado: Mapped[str] = mapped_column(String(20))
    liberado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    cerrado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cita_recuperada_id: Mapped[str | None] = mapped_column(ForeignKey("cita.cita_id"))
