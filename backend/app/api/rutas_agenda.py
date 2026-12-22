"""Rutas de agenda y citas (§10.4, §10.5)."""

from __future__ import annotations

from datetime import date
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import get_db
from app.modelos import Usuario
from app.reloj import Reloj, get_reloj
from app.seguridad import permiso
from app.servicios import agenda as srv_agenda
from app.servicios import citas as srv_citas

router = APIRouter(prefix="/api", tags=["agenda"])


class Transicion(BaseModel):
    estado_destino: str
    motivo_cancelacion: str | None = None
    observacion: str | None = Field(default=None, max_length=500)  # D111


@router.get("/agenda")
def agenda(
    usuario: Annotated[Usuario, Depends(permiso("lectura"))],
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    fecha: date | None = None,
    centro_id: str | None = None,
    agrupar_por: Literal["profesional", "box"] = "profesional",
) -> dict[str, Any]:
    return srv_agenda.construir_agenda(db, usuario, reloj, fecha, centro_id, agrupar_por)


@router.get("/citas/{cita_id}", dependencies=[Depends(permiso("lectura"))])
def obtener_cita(
    cita_id: str,
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
) -> dict[str, Any]:
    return srv_citas.obtener_cita(db, cita_id, reloj.ahora().date())


@router.get("/citas/{cita_id}/historial", dependencies=[Depends(permiso("lectura"))])
def historial(cita_id: str, db: Annotated[Session, Depends(get_db)]) -> list[dict[str, Any]]:
    return srv_citas.historial_cita(db, cita_id)


@router.post("/citas/{cita_id}/transiciones")
def transicion(
    cita_id: str,
    cuerpo: Transicion,
    usuario: Annotated[Usuario, Depends(permiso("escritura"))],
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
) -> dict[str, Any]:
    return srv_citas.transicionar(
        db,
        cita_id,
        cuerpo.estado_destino,
        usuario,
        reloj.ahora(),
        cuerpo.motivo_cancelacion,
        cuerpo.observacion,
    )
