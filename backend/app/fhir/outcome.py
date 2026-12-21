"""OperationOutcome y respuestas `application/fhir+json` (§22.3, §22.5)."""

from __future__ import annotations

from typing import Any

from fastapi.responses import JSONResponse

MEDIA_FHIR = "application/fhir+json; charset=utf-8"


class RespuestaFhir(JSONResponse):
    media_type = MEDIA_FHIR


class ErrorFhir(Exception):
    """Error de la fachada FHIR; se serializa siempre como OperationOutcome."""

    def __init__(self, status: int, codigo: str, diagnostico: str) -> None:
        super().__init__(diagnostico)
        self.status = status
        self.codigo = codigo
        self.diagnostico = diagnostico


def operation_outcome(codigo: str, diagnostico: str, severidad: str = "error") -> dict[str, Any]:
    return {
        "resourceType": "OperationOutcome",
        "issue": [{"severity": severidad, "code": codigo, "diagnostics": diagnostico}],
    }


def respuesta_error(status: int, codigo: str, diagnostico: str) -> RespuestaFhir:
    return RespuestaFhir(status_code=status, content=operation_outcome(codigo, diagnostico))


_POR_STATUS = {
    400: ("invalid", "La solicitud no es válida."),
    401: ("security", "Falta identificar al usuario."),
    403: ("forbidden", "Tu rol no tiene permiso para este recurso."),
    404: ("not-found", "El recurso no existe."),
    405: ("not-supported", "Método no permitido: la fachada FHIR es de solo lectura."),
    406: ("not-supported", "Formato no soportado: solo JSON (application/fhir+json)."),
}


def desde_http(status: int, detalle: str | None = None) -> RespuestaFhir:
    codigo, diag = _POR_STATUS.get(status, ("exception", "Error al procesar la solicitud."))
    if status == 404 and detalle and detalle != "Not Found":
        diag = detalle
    return respuesta_error(status, codigo, diag)


def desde_negocio(status: int, codigo_interno: str, mensaje: str) -> RespuestaFhir:
    if codigo_interno in {"USUARIO_REQUERIDO", "USUARIO_INVALIDO"}:
        return respuesta_error(401, "security", mensaje)
    if codigo_interno == "ROL_NO_AUTORIZADO":
        return respuesta_error(403, "forbidden", mensaje)
    return respuesta_error(status, "processing", mensaje)
