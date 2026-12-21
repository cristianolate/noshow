"""Reloj del sistema (§9). Base: en este issue solo `ahora()` con offset en memoria."""

from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.config import get_settings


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


_reloj = Reloj()


def get_reloj() -> Reloj:
    return _reloj
