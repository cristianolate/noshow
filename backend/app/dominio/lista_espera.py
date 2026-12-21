"""R3 — Orden de la lista de espera y texto «motivo» determinista (§8.3–8.4)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any

PRIORIDAD_ORDEN = {"Alta": 1, "Media": 2, "Baja": 3}


def clave_orden(e: Any) -> tuple:
    return (PRIORIDAD_ORDEN[e.prioridad], e.fecha_ingreso, e.paciente_id, e.lista_espera_id)


@dataclass(frozen=True)
class EntradaMotivo:
    paciente_id: str
    prioridad: str
    fecha_ingreso: date


def _f(d: date) -> str:
    return d.strftime("%d-%m-%Y")


def texto_motivo(
    candidato: EntradaMotivo,
    posicion: int,
    total_elegibles: int,
    vecino: EntradaMotivo | None,
    fecha_referencia: date,
    inasistencias_90d: int = 0,
    en_riesgo: bool = False,
) -> str:
    """`vecino` es el candidato 2 si posicion = 1, o el p-1 si posicion > 1."""
    dias = (fecha_referencia - candidato.fecha_ingreso).days
    partes = [
        f"Prioridad {candidato.prioridad}; en lista de espera desde "
        f"{_f(candidato.fecha_ingreso)} ({dias} días)."
    ]
    if posicion == 1 and total_elegibles == 1:
        partes.append("Única persona elegible.")
    elif vecino is not None:
        v = vecino
        p = candidato
        mismo_prio = p.prioridad == v.prioridad
        mismo_fecha = p.fecha_ingreso == v.fecha_ingreso
        if posicion == 1:
            if not mismo_prio:
                partes.append(
                    f"Va antes que {v.paciente_id} por prioridad clínica "
                    f"({p.prioridad} sobre {v.prioridad})."
                )
            elif not mismo_fecha:
                partes.append(
                    f"Misma prioridad que {v.paciente_id}; ingresó antes "
                    f"({_f(p.fecha_ingreso)} vs {_f(v.fecha_ingreso)})."
                )
            else:
                partes.append(
                    f"Empata con {v.paciente_id} en prioridad y fecha; desempate por identificador."
                )
        else:
            if not mismo_prio:
                partes.append(
                    f"Después de {v.paciente_id} por prioridad clínica "
                    f"({p.prioridad} después de {v.prioridad})."
                )
            elif not mismo_fecha:
                partes.append(
                    f"Misma prioridad que {v.paciente_id}, pero ingresó después "
                    f"({_f(p.fecha_ingreso)} vs {_f(v.fecha_ingreso)})."
                )
            else:
                partes.append(
                    f"Empata con {v.paciente_id} en prioridad y fecha; desempate por identificador."
                )
    if en_riesgo:
        partes.append(
            f"Atención: riesgo de inasistencia ({inasistencias_90d} inasistencias en 90 días)."
        )
    return " ".join(partes)
