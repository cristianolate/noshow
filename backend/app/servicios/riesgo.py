"""Riesgo de inasistencia en lote (R7, §8.7): una sola consulta para todos los pacientes."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.dominio.riesgo import evaluar_riesgo, ventana

_SQL = text(
    """
WITH eventos AS (
  SELECT paciente_id, fecha FROM historial_asistencia
   WHERE estado_final = 'no_asistio' AND fecha BETWEEN :ini AND :ref
     AND paciente_id = ANY(:ids)
  UNION
  SELECT paciente_id, (fecha_hora AT TIME ZONE 'America/Santiago')::date FROM cita
   WHERE estado = 'no_asistio' AND paciente_id = ANY(:ids)
     AND (fecha_hora AT TIME ZONE 'America/Santiago')::date BETWEEN :ini AND :ref
)
SELECT paciente_id, ARRAY_AGG(fecha ORDER BY fecha) AS fechas
FROM eventos GROUP BY paciente_id
"""
)


def riesgo_en_lote(
    db: Session, paciente_ids: Iterable[str], fecha_referencia: date
) -> dict[str, dict]:
    """Devuelve el objeto de riesgo de cada paciente (también los sin eventos)."""
    ids = sorted(set(paciente_ids))
    por_pac: dict[str, list[date]] = {}
    if ids:
        ini, ref = ventana(fecha_referencia)
        filas = db.execute(_SQL, {"ini": ini, "ref": ref, "ids": ids})
        por_pac = {pid: list(fechas) for pid, fechas in filas}
    return {pid: evaluar_riesgo(por_pac.get(pid, []), fecha_referencia) for pid in ids}
