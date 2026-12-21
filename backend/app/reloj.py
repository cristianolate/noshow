"""Reloj del sistema (§9). Base: en este issue solo `ahora()` con offset en memoria."""

from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import get_settings

CLAVE_OFFSET = "reloj_offset_segundos"


class Reloj:
    def __init__(self, offset: timedelta | None = None, modo: str | None = None) -> None:
        s = get_settings()
        self.zona = ZoneInfo(s.zona_horaria)
        self.modo = modo or s.clock_mode
        if offset is None:
            offset = s.reloj_inicial - datetime.now(self.zona)
        self.offset = offset

    def ahora(self) -> datetime:
        real = datetime.now(self.zona)
        if self.modo == "real":
            return real
        return (real + self.offset).astimezone(self.zona)

    @property
    def editable(self) -> bool:
        return self.modo == "simulado"

    def fijar(self, ahora: datetime) -> None:
        """Hace que `ahora()` valga `ahora` en este instante y luego avance en tiempo real."""
        self.offset = ahora - datetime.now(self.zona)

    def reiniciar(self) -> datetime:
        inicial = get_settings().reloj_inicial
        self.fijar(inicial)
        return inicial


def guardar_offset(db: Session, ahora: datetime) -> float:
    """Persiste el offset para que `ahora` sea el instante dado (§9). No hace commit."""
    segundos = (ahora - datetime.now(ahora.tzinfo)).total_seconds()
    db.execute(
        text(
            "INSERT INTO configuracion (clave, valor) VALUES (:k, :v) "
            "ON CONFLICT (clave) DO UPDATE SET valor = EXCLUDED.valor"
        ),
        {"k": CLAVE_OFFSET, "v": repr(segundos)},
    )
    return segundos


def leer_offset(db: Session) -> timedelta | None:
    valor = db.execute(
        text("SELECT valor FROM configuracion WHERE clave = :k"), {"k": CLAVE_OFFSET}
    ).scalar()
    return None if valor is None else timedelta(seconds=float(valor))


_reloj = Reloj()


def get_reloj() -> Reloj:
    return _reloj
