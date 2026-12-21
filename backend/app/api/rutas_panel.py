"""Rutas de panel, recordatorios y riesgo (§10.11, §12, §13)."""

from __future__ import annotations

from datetime import date
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.modelos import Usuario
from app.reloj import Reloj, get_reloj
from app.seguridad import permiso
from app.servicios import panel as srv_panel
from app.servicios import recordatorios as srv_rec

router = APIRouter(prefix="/api", tags=["panel"])


class NuevoRecordatorio(BaseModel):
    cita_id: str
    resultado: Literal["confirma", "no_contesta", "mensaje_dejado"]
    observacion: str | None = None


@router.get("/panel/resumen", dependencies=[Depends(permiso("panel"))])
def resumen(
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    desde: date | None = None,
    hasta: date | None = None,
    centro_id: str | None = None,
    especialidad_codigo: str | None = None,
) -> dict[str, Any]:
    return srv_panel.resumen(db, reloj.ahora(), desde, hasta, centro_id, especialidad_codigo)


@router.get("/panel/serie-diaria", dependencies=[Depends(permiso("panel"))])
def serie_diaria(
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    desde: date | None = None,
    hasta: date | None = None,
    centro_id: str | None = None,
    especialidad_codigo: str | None = None,
) -> list[dict[str, Any]]:
    return srv_panel.serie_diaria(db, reloj.ahora(), desde, hasta, centro_id, especialidad_codigo)


@router.get("/pacientes/{paciente_id}/riesgo", dependencies=[Depends(permiso("lectura"))])
def riesgo(
    paciente_id: str,
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    fecha_referencia: date | None = None,
) -> dict[str, Any]:
    return srv_rec.riesgo_paciente(db, paciente_id, fecha_referencia or reloj.ahora().date())


@router.get("/recordatorios", dependencies=[Depends(permiso("lectura"))])
def listar_recordatorios(
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    fecha: date | None = None,
    centro_id: str | None = None,
) -> list[dict[str, Any]]:
    return srv_rec.listar(db, reloj.ahora(), fecha, centro_id)


@router.post("/recordatorios")
def registrar_recordatorio(
    cuerpo: NuevoRecordatorio,
    usuario: Annotated[Usuario, Depends(permiso("escritura"))],
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
) -> JSONResponse:
    resultado = srv_rec.registrar(
        db, cuerpo.cita_id, cuerpo.resultado, cuerpo.observacion, usuario, reloj.ahora()
    )
    return JSONResponse(status_code=201, content=resultado)
