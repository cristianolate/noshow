"""Ruta de auditoría, solo jefa (§10.12)."""

from __future__ import annotations

from datetime import date
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.seguridad import permiso
from app.servicios import auditoria as srv_auditoria

router = APIRouter(prefix="/api", tags=["auditoria"])


@router.get("/auditoria", dependencies=[Depends(permiso("auditoria"))])
def listar_auditoria(
    db: Annotated[Session, Depends(get_db)],
    desde: date | None = None,
    hasta: date | None = None,
    usuario_id: int | None = None,
    paciente_id: str | None = None,
    accion: Annotated[str | None, Query(pattern="^[CRUDE]$")] = None,
    pagina: Annotated[int, Query(ge=1)] = 1,
    tamano: Annotated[int, Query(ge=1, le=200)] = 50,
) -> dict[str, Any]:
    return srv_auditoria.listar(db, pagina, tamano, desde, hasta, usuario_id, paciente_id, accion)
