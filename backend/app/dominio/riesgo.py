"""R7 — Riesgo de inasistencia (§8.7). Ventana inclusiva, dedup por día, umbral >= 2."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from datetime import date, timedelta

VENTANA_DIAS = 90
UMBRAL = 2


def ventana(fecha_referencia: date) -> tuple[date, date]:
    return fecha_referencia - timedelta(days=VENTANA_DIAS), fecha_referencia


def evaluar_riesgo(fechas: Iterable[date], fecha_referencia: date) -> dict:
    """Cuenta fechas distintas dentro de la ventana inclusiva."""
    ini, fin = ventana(fecha_referencia)
    dias = sorted({f for f in fechas if ini <= f <= fin})
    return {
        "en_riesgo": len(dias) >= UMBRAL,
        "inasistencias_90d": len(dias),
        "fechas": [d.isoformat() for d in dias],
        "fecha_referencia": fecha_referencia.isoformat(),
    }


def riesgo_por_paciente(
    eventos: Iterable[tuple[str, date]], fecha_referencia: date
) -> dict[str, dict]:
    """Eventos (paciente_id, fecha) de cualquier origen; unión sin duplicados."""
    por_pac: dict[str, list[date]] = defaultdict(list)
    for pid, f in eventos:
        por_pac[pid].append(f)
    return {pid: evaluar_riesgo(fs, fecha_referencia) for pid, fs in por_pac.items()}
