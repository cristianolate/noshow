"""Rutas de panel, recordatorios y riesgo (§10.11, §12, §13)."""

from __future__ import annotations

from datetime import date
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import get_db
from app.errores import ErrorNegocio
from app.modelos import Usuario
from app.reloj import Reloj, get_reloj
from app.seguridad import permiso
from app.servicios import panel as srv_panel
from app.servicios import recordatorios as srv_rec
from app.servicios.panel import MAX_DIAS_RANGO

router = APIRouter(prefix="/api", tags=["panel"])

Filtro = Annotated[str | None, Query(max_length=64)]  # D111: filtros acotados


def _validar_rango(desde: date | None, hasta: date | None) -> None:
    if desde and hasta and (hasta - desde).days + 1 > MAX_DIAS_RANGO:
        raise ErrorNegocio(
            "VALIDACION",
            f"El rango del panel no puede superar {MAX_DIAS_RANGO} días.",
            422,
            {"errores": [{"campo": "query.hasta", "mensaje": "Rango superior a 366 días."}]},
        )


class NuevoRecordatorio(BaseModel):
    cita_id: str
    resultado: Literal["confirma", "no_contesta", "mensaje_dejado"]
    observacion: str | None = Field(default=None, max_length=500)  # D111


@router.get("/panel/resumen", dependencies=[Depends(permiso("panel"))])
def resumen(
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    desde: date | None = None,
    hasta: date | None = None,
    centro_id: Filtro = None,
    especialidad_codigo: Filtro = None,
) -> dict[str, Any]:
    _validar_rango(desde, hasta)
    return srv_panel.resumen(db, reloj.ahora(), desde, hasta, centro_id, especialidad_codigo)


@router.get("/panel/serie-diaria", dependencies=[Depends(permiso("panel"))])
def serie_diaria(
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    desde: date | None = None,
    hasta: date | None = None,
    centro_id: Filtro = None,
    especialidad_codigo: Filtro = None,
) -> list[dict[str, Any]]:
    _validar_rango(desde, hasta)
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
    centro_id: Filtro = None,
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
