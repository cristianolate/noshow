"""Normalización de valores de entrada (§6.4) y decisiones D52."""

from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime
from zoneinfo import ZoneInfo

ZONA = ZoneInfo("America/Santiago")

ESTADOS_CITA = {"agendada", "confirmada", "llego", "atendida", "cancelada", "no_asistio"}
# D52: `asistio` solo es válido como estado final del historial.
ESTADOS_HISTORIAL = {"asistio", "no_asistio", "cancelada"}
PRIORIDADES = {"alta": "Alta", "media": "Media", "baja": "Baja"}


def _sin_tildes(texto: str) -> str:
    d = unicodedata.normalize("NFD", texto)
    return "".join(c for c in d if unicodedata.category(c) != "Mn")


def _clave(texto: str) -> str:
    t = _sin_tildes(texto.strip().lower())
    return re.sub(r"[\s\-]+", "_", t)


def normalizar_id(valor: str) -> str:
    return str(valor).strip()


def normalizar_fecha_hora(valor: str) -> datetime:
    """ISO (con `T` o espacio) o `dd-mm-aaaa HH:MM`; sin offset se localiza en America/Santiago."""
    t = str(valor).strip()
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})[ T](\d{1,2}:\d{2}(?::\d{2})?)", t)
    if m:
        t = f"{m[3]}-{m[2]}-{m[1]}T{m[4]}"
    try:
        dt = datetime.fromisoformat(t)
    except ValueError as e:
        raise ValueError(f"fecha-hora no reconocida: {valor!r}") from e
    if dt.tzinfo is None:
        return dt.replace(tzinfo=ZONA)
    return dt.astimezone(ZONA)


def normalizar_fecha(valor: str) -> date:
    """`YYYY-MM-DD` o `dd-mm-aaaa`."""
    t = str(valor).strip()
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", t)
    if m:
        t = f"{m[3]}-{m[2]}-{m[1]}"
    try:
        return date.fromisoformat(t)
    except ValueError as e:
        raise ValueError(f"fecha no reconocida: {valor!r}") from e


def normalizar_estado_cita(valor: str) -> str:
    e = _clave(str(valor))
    if e not in ESTADOS_CITA:
        raise ValueError(f"estado de cita no válido: {valor!r}")
    return e


def normalizar_estado_historial(valor: str) -> str:
    e = _clave(str(valor))
    if e not in ESTADOS_HISTORIAL:
        raise ValueError(f"estado final no válido: {valor!r}")
    return e


def normalizar_prioridad(valor: str) -> str:
    p = _sin_tildes(str(valor).strip().lower())
    if p not in PRIORIDADES:
        raise ValueError(f"prioridad no válida: {valor!r}")
    return PRIORIDADES[p]
