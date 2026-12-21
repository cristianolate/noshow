"""Historial de asistencia importado (insumo de R7)."""

from __future__ import annotations

from datetime import date

from sqlalchemy import BigInteger, Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class HistorialAsistencia(Base):
    __tablename__ = "historial_asistencia"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    paciente_id: Mapped[str] = mapped_column(ForeignKey("paciente.paciente_id"))
    fecha: Mapped[date] = mapped_column(Date)
    estado_final: Mapped[str] = mapped_column(String(20))
