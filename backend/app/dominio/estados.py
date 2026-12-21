"""R1 — Máquina de estados de la cita (§8.1)."""

from __future__ import annotations

from app.errores import ErrorNegocio

TRANSICIONES: dict[str, frozenset[str]] = {
    "agendada": frozenset({"confirmada", "cancelada", "no_asistio"}),
    "confirmada": frozenset({"llego", "cancelada", "no_asistio"}),
    "llego": frozenset({"atendida"}),
    "atendida": frozenset(),
    "cancelada": frozenset(),
    "no_asistio": frozenset(),
}
ESTADOS_OCUPANTES = frozenset({"agendada", "confirmada", "llego", "atendida"})


def acciones_permitidas(estado: str) -> list[str]:
    """Destinos válidos ordenados; la UI dibuja botones solo con esto."""
    return sorted(TRANSICIONES.get(estado, frozenset()))


def validar_transicion(origen: str, destino: str) -> None:
    if destino not in TRANSICIONES.get(origen, frozenset()):
        raise ErrorNegocio(
            "TRANSICION_INVALIDA",
            f"No se puede pasar de «{origen}» a «{destino}».",
            409,
            {
                "estado_actual": origen,
                "estado_solicitado": destino,
                "permitidos": acciones_permitidas(origen),
            },
        )
