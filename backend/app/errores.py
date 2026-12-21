"""ErrorNegocio y manejadores con el formato único de error (§10.1)."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class ErrorNegocio(Exception):
    def __init__(
        self,
        codigo: str,
        mensaje: str,
        status: int = 409,
        detalle: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.status = status
        self.detalle = detalle or {}


def cuerpo_error(codigo: str, mensaje: str, detalle: Any = None) -> dict[str, Any]:
    return {"error": {"codigo": codigo, "mensaje": mensaje, "detalle": detalle or {}}}


async def _negocio(_: Request, exc: ErrorNegocio) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status, content=cuerpo_error(exc.codigo, exc.mensaje, exc.detalle)
    )


async def _validacion(_: Request, exc: RequestValidationError) -> JSONResponse:
    errores = [
        {"campo": ".".join(str(x) for x in e["loc"]), "mensaje": e["msg"]} for e in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content=cuerpo_error("VALIDACION", "La solicitud no es válida.", {"errores": errores}),
    )


async def _http(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    codigo = {404: "NO_ENCONTRADO", 405: "METODO_NO_PERMITIDO"}.get(exc.status_code, "ERROR_HTTP")
    return JSONResponse(status_code=exc.status_code, content=cuerpo_error(codigo, str(exc.detail)))


def registrar_manejadores(app: FastAPI) -> None:
    app.add_exception_handler(ErrorNegocio, _negocio)
    app.add_exception_handler(RequestValidationError, _validacion)
    app.add_exception_handler(StarletteHTTPException, _http)


def traducir_integridad(exc: Exception) -> ErrorNegocio | None:
    """Traduce violaciones de restricciones/triggers de la BD a `ErrorNegocio` (R5, R6).

    Devuelve None si el error no corresponde a una regla conocida (el llamador lo relanza).
    """
    orig = getattr(exc, "orig", exc)
    nombre = getattr(getattr(orig, "diag", None), "constraint_name", None)
    if nombre == "cita_box_sin_solape":
        return ErrorNegocio("BOX_OCUPADO", "El box ya está ocupado en ese horario.", 409)
    if str(orig).startswith("OFERTA_INMUTABLE"):
        return ErrorNegocio("OFERTA_INMUTABLE", "Las ofertas no se pueden borrar ni editar.", 409)
    return None
