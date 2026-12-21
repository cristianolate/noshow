"""Lista de espera (R3: `prioridad_orden` es columna generada por la BD)."""

from __future__ import annotations

from datetime import date

from sqlalchemy import BigInteger, Computed, Date, ForeignKey, SmallInteger, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class ListaEspera(Base):
    __tablename__ = "lista_espera"

    lista_espera_id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    paciente_id: Mapped[str] = mapped_column(ForeignKey("paciente.paciente_id"))
    especialidad_codigo: Mapped[str] = mapped_column(ForeignKey("especialidad.codigo"))
    centro_id: Mapped[str] = mapped_column(ForeignKey("centro.centro_id"))
    prioridad: Mapped[str] = mapped_column(String(5))
    prioridad_orden: Mapped[int] = mapped_column(
        SmallInteger,
        Computed(
            "CASE prioridad WHEN 'Alta' THEN 1 WHEN 'Media' THEN 2 ELSE 3 END", persisted=True
        ),
    )
    fecha_ingreso: Mapped[date] = mapped_column(Date)
    estado: Mapped[str] = mapped_column(String(10), server_default=text("'activa'"))
    asignada_cupo_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("cupo.cupo_id"))
