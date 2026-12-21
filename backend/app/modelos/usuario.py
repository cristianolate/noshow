"""Usuario del sistema (secretaria o jefa)."""

from __future__ import annotations

from sqlalchemy import Boolean, ForeignKey, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from app.modelos.base import Base


class Usuario(Base):
    __tablename__ = "usuario"

    usuario_id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(Text)
    rol: Mapped[str] = mapped_column(String(20))
    centro_id: Mapped[str | None] = mapped_column(ForeignKey("centro.centro_id"))
    activo: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
