"""Cita y su historial de estados (append-only)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, String, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class Cita(Base):
    """La restricción `cita_box_sin_solape` (R6) y los CHECK viven en la migración 0001."""

    __tablename__ = "cita"

    cita_id: Mapped[str] = mapped_column(String(30), primary_key=True)
    centro_id: Mapped[str] = mapped_column(ForeignKey("centro.centro_id"))
    profesional_id: Mapped[str] = mapped_column(ForeignKey("profesional.profesional_id"))
    box: Mapped[str] = mapped_column(String(30))
    especialidad_codigo: Mapped[str] = mapped_column(ForeignKey("especialidad.codigo"))
    tipo_consulta_codigo: Mapped[str | None] = mapped_column(String(20))
    paciente_id: Mapped[str] = mapped_column(ForeignKey("paciente.paciente_id"))
    fecha_hora: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    duracion_min: Mapped[int] = mapped_column(Integer)
    fecha_hora_fin: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    estado: Mapped[str] = mapped_column(String(20))
    origen: Mapped[str] = mapped_column(String(20), server_default=text("'importada'"))
    cupo_origen_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("cupo.cupo_id"))
    motivo_cancelacion: Mapped[str | None] = mapped_column(String(30))
    cancelada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    actualizada_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class HistorialEstadoCita(Base):
    __tablename__ = "historial_estado_cita"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    cita_id: Mapped[str] = mapped_column(ForeignKey("cita.cita_id"))
    estado_origen: Mapped[str | None] = mapped_column(String(20))
    estado_destino: Mapped[str] = mapped_column(String(20))
    momento: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuario.usuario_id"))
    observacion: Mapped[str | None] = mapped_column(Text)
