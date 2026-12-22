"""Rutas de cupos, candidatos y ofertas (§10.6–10.9). Sin DELETE ni PUT de ofertas (R5)."""

from __future__ import annotations

from datetime import date
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import get_db
from app.modelos import Usuario
from app.reloj import Reloj, get_reloj
from app.seguridad import permiso
from app.servicios import cupos as srv_cupos
from app.servicios import historial_ofertas as srv_historial
from app.servicios import ofertas as srv_ofertas

router = APIRouter(prefix="/api", tags=["cupos"])


class NuevaOferta(BaseModel):
    observacion: str | None = Field(default=None, max_length=500)  # D111


class RespuestaOferta(BaseModel):
    respuesta: Literal["acepta", "rechaza", "no_contesta"]
    observacion: str | None = Field(default=None, max_length=500)  # D111


@router.get("/cupos", dependencies=[Depends(permiso("lectura"))])
def listar_cupos(
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    fecha: date | None = None,
    centro_id: str | None = None,
    estado: str | None = None,
) -> list[dict[str, Any]]:
    return srv_cupos.listar_cupos(db, reloj.ahora(), fecha, centro_id, estado)


@router.get("/cupos/{cupo_id}", dependencies=[Depends(permiso("lectura"))])
def detalle_cupo(
    cupo_id: int,
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
) -> dict[str, Any]:
    return srv_ofertas.detalle_cupo(db, cupo_id, reloj.ahora())


@router.get("/cupos/{cupo_id}/candidatos", dependencies=[Depends(permiso("lectura"))])
def candidatos(
    cupo_id: int,
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    limite: Annotated[int, Query(ge=1, le=200)] = 20,
    incluir_excluidos: bool = False,
) -> dict[str, Any]:
    return srv_cupos.candidatos(db, cupo_id, reloj.ahora(), limite, incluir_excluidos)


@router.post("/cupos/{cupo_id}/ofertas")
def ofrecer(
    cupo_id: int,
    usuario: Annotated[Usuario, Depends(permiso("escritura"))],
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    cuerpo: NuevaOferta | None = None,
) -> JSONResponse:
    observacion = cuerpo.observacion if cuerpo else None
    status, resultado = srv_ofertas.ofrecer(db, cupo_id, usuario, reloj.ahora(), observacion)
    return JSONResponse(status_code=status, content=resultado)


@router.get("/ofertas", dependencies=[Depends(permiso("lectura"))])
def historial(
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    desde: date | None = None,
    hasta: date | None = None,
    centro_id: str | None = None,
    especialidad_codigo: str | None = None,
    respuesta: str | None = None,
    paciente_id: str | None = None,
    pagina: Annotated[int, Query(ge=1)] = 1,
    tamano: Annotated[int, Query(ge=1, le=200)] = 50,
) -> dict[str, Any]:
    return srv_historial.listar(
        db, reloj.ahora(), pagina, tamano,
        desde=desde, hasta=hasta, centro_id=centro_id,
        especialidad_codigo=especialidad_codigo, respuesta=respuesta, paciente_id=paciente_id,
    )  # fmt: skip


@router.get("/ofertas/export.csv", dependencies=[Depends(permiso("lectura"))])
def exportar_historial(
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
    desde: date | None = None,
    hasta: date | None = None,
    centro_id: str | None = None,
    especialidad_codigo: str | None = None,
    respuesta: str | None = None,
    paciente_id: str | None = None,
) -> Response:
    texto = srv_historial.exportar_csv(
        db, reloj.ahora(),
        desde=desde, hasta=hasta, centro_id=centro_id,
        especialidad_codigo=especialidad_codigo, respuesta=respuesta, paciente_id=paciente_id,
    )  # fmt: skip
    return Response(
        content=("\ufeff" + texto).encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="historial_ofertas.csv"'},
    )


@router.get("/ofertas/{oferta_id:int}", dependencies=[Depends(permiso("lectura"))])
def obtener_oferta(oferta_id: int, db: Annotated[Session, Depends(get_db)]) -> dict[str, Any]:
    return srv_ofertas.obtener_oferta(db, oferta_id)


@router.post("/ofertas/{oferta_id:int}/respuesta")
def responder(
    oferta_id: int,
    cuerpo: RespuestaOferta,
    usuario: Annotated[Usuario, Depends(permiso("escritura"))],
    db: Annotated[Session, Depends(get_db)],
    reloj: Annotated[Reloj, Depends(get_reloj)],
) -> dict[str, Any]:
    return srv_ofertas.responder(
        db, oferta_id, cuerpo.respuesta, usuario, reloj.ahora(), cuerpo.observacion
    )
