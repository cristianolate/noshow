"""Operaciones sobre cupos. `expirar_vencidos` se completa en S2-08 (§8.4, operación 3)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

_SQL_EXPIRAR = text(
    """
WITH vencidos AS (
  UPDATE cupo SET estado = 'expirado', cerrado_en = :ahora
   WHERE estado IN ('disponible', 'ofreciendo', 'sin_candidatos') AND fecha_hora <= :ahora
  RETURNING cupo_id
)
UPDATE oferta SET respuesta = 'expirada', respondida_en = :ahora, respondida_por = NULL
 WHERE respuesta = 'pendiente' AND cupo_id IN (SELECT cupo_id FROM vencidos)
"""
)


def expirar_vencidos(db: Session, ahora: datetime) -> None:
    """Expira cupos con `fecha_hora <= ahora` y sus ofertas pendientes, en una sola sentencia.

    No hace commit: lo hace la ruta o el llamador. Idempotente.
    """
    db.execute(_SQL_EXPIRAR, {"ahora": ahora})
