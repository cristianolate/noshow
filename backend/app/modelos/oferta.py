"""Oferta de un cupo a una persona de la lista (R5: inmutable salvo la respuesta)."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class Oferta(Base):
    __tablename__ = "oferta"

    oferta_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    cupo_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("cupo.cupo_id"))
    lista_espera_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("lista_espera.lista_espera_id")
    )
    paciente_id: Mapped[str] = mapped_column(ForeignKey("paciente.paciente_id"))
    orden_en_cupo: Mapped[int] = mapped_column(Integer)
    posicion_en_lista: Mapped[int] = mapped_column(Integer)
    prioridad: Mapped[str] = mapped_column(String(5))
    fecha_ingreso: Mapped[date] = mapped_column(Date)
    motivo: Mapped[str] = mapped_column(Text)
    ofrecida_en: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    ofrecida_por: Mapped[int] = mapped_column(ForeignKey("usuario.usuario_id"))
    respuesta: Mapped[str] = mapped_column(String(15), server_default=text("'pendiente'"))
    respondida_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    respondida_por: Mapped[int | None] = mapped_column(ForeignKey("usuario.usuario_id"))
    observacion: Mapped[str | None] = mapped_column(Text)
