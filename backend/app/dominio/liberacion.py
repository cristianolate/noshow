"""R2 — Liberación de cupo (§8.2)."""

from __future__ import annotations

from datetime import datetime, timedelta

ANTICIPACION_MINIMA = timedelta(minutes=60)


def libera_cupo(
    estado_destino: str, fecha_hora: datetime, ahora: datetime
) -> tuple[bool, str | None]:
    if estado_destino == "no_asistio":
        return False, "NO_ASISTIO_NO_LIBERA"
    if estado_destino != "cancelada":
        return False, None
    if fecha_hora - ahora >= ANTICIPACION_MINIMA:
        return True, None
    return False, "MENOS_DE_60_MIN"
