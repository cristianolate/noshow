"""Rutas `/api/fhir/*` de solo lectura (§22.3, §22.5)."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.db import get_db
from app.fhir import capability
from app.fhir.consultas import (
    TIPOS,
    Ctx,
    TipoFhir,
    bundle,
    paginacion,
    validar_parametros,
)
from app.fhir.outcome import ErrorFhir, RespuestaFhir
from app.reloj import Reloj, get_reloj
from app.seguridad import permiso

_ACEPTADOS = {"*/*", "application/*", "application/json", "application/fhir+json"}
_FORMATOS = {"json", "application/json", "application/fhir+json"}


def negociar(request: Request) -> None:
    """Solo JSON: `_format` o `Accept` distintos → 406 (§22.3)."""
    fmt = request.query_params.get("_format")
    if fmt is not None and fmt not in _FORMATOS:
        raise ErrorFhir(406, "not-supported", f"Formato «{fmt}» no soportado: solo JSON.")
    accept = request.headers.get("accept")
    if accept:
        tipos = {x.split(";")[0].strip().lower() for x in accept.split(",")}
        if not tipos & _ACEPTADOS:
            raise ErrorFhir(
                406, "not-supported", "Solo se sirve application/fhir+json (o application/json)."
            )


router = APIRouter(prefix="/api/fhir", tags=["fhir"], dependencies=[Depends(negociar)])


def _base(request: Request) -> str:
    return str(request.base_url).rstrip("/") + "/api/fhir"


@router.get("/metadata", response_class=RespuestaFhir, dependencies=[Depends(permiso("lectura"))])
def metadata(request: Request, reloj: Annotated[Reloj, Depends(get_reloj)]) -> RespuestaFhir:
    validar_parametros("metadata", request.query_params, set())
    return RespuestaFhir(capability.capability_statement(_base(request), reloj.ahora().date()))


def _registrar(t: TipoFhir) -> None:
    rol = "auditoria" if t.solo_jefa else "lectura"
    permitidos = set(t.params) | set(t.extra)

    def buscar(
        request: Request,
        db: Annotated[Session, Depends(get_db)],
        reloj: Annotated[Reloj, Depends(get_reloj)],
    ) -> RespuestaFhir:
        validar_parametros(t.nombre, request.query_params, permitidos)
        count, offset = paginacion(request.query_params)
        ctx = Ctx(db, reloj.ahora(), request.query_params)
        res = t.buscar(ctx, count, offset)
        url_next = None
        if offset + count < res.total:
            url_next = str(request.url.include_query_params(_count=count, _offset=offset + count))
        return RespuestaFhir(bundle(t.nombre, res, str(request.url), url_next, _base(request)))

    def leer(
        id: str,
        request: Request,
        db: Annotated[Session, Depends(get_db)],
        reloj: Annotated[Reloj, Depends(get_reloj)],
    ) -> RespuestaFhir:
        validar_parametros(t.nombre, request.query_params, set(), leer=True)
        return RespuestaFhir(t.leer(Ctx(db, reloj.ahora(), request.query_params), id))

    dep = [Depends(permiso(rol))]
    router.add_api_route(
        f"/{t.nombre}",
        buscar,
        methods=["GET"],
        response_class=RespuestaFhir,
        dependencies=dep,
        name=f"buscar_{t.nombre}",
    )
    router.add_api_route(
        f"/{t.nombre}/{{id}}",
        leer,
        methods=["GET"],
        response_class=RespuestaFhir,
        dependencies=dep,
        name=f"leer_{t.nombre}",
    )


for _t in TIPOS.values():
    _registrar(_t)
