"""Middleware de auditoría: un evento por request a `/api/*` (§22.7)."""

from __future__ import annotations

from datetime import UTC, datetime
from ipaddress import ip_address

from fastapi import Request, Response
from starlette.concurrency import run_in_threadpool
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.auditoria import MAX_ENTIDADES, iniciar_entidades, obtener_escritor
from app.reloj import get_reloj

EXCLUIDAS = {
    ("GET", "/api/salud"),
    ("GET", "/api/sistema/reloj"),
    ("GET", "/api/usuarios"),
    ("GET", "/api/catalogos"),
}
_TRANSICIONES = ("/transiciones", "/respuesta")


def _plantilla(request: Request) -> str:
    ruta = request.scope.get("route")
    return getattr(ruta, "path", None) or "/api/{ruta_no_encontrada}"


def _accion(metodo: str, plantilla: str) -> tuple[str, str]:
    if metodo == "GET":
        return "R", ("read" if "{" in plantilla else "search-type")
    if metodo == "POST":
        if plantilla.endswith(_TRANSICIONES):
            return "U", "update"
        return "C", "create"
    if metodo in ("PUT", "PATCH"):
        return "U", "update"
    return "E", "operation"


def _ip(request: Request) -> str | None:
    host = request.client.host if request.client else None
    try:
        return str(ip_address(host)) if host else None
    except ValueError:
        return None


class MiddlewareAuditoria(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        ruta = request.url.path
        if not ruta.startswith("/api/") or (request.method, ruta) in EXCLUIDAS:
            return await call_next(request)
        entidades = iniciar_entidades()
        request.state.entidades_auditoria = entidades
        status = 500
        try:
            respuesta = await call_next(request)
            status = respuesta.status_code
            return respuesta
        finally:
            await run_in_threadpool(self._registrar, request, status, entidades)

    @staticmethod
    def _registrar(request: Request, status: int, entidades: list[dict[str, str]]) -> None:
        plantilla = _plantilla(request)
        accion, interaccion = _accion(request.method, plantilla)
        resultado = 0 if status < 400 else (4 if status < 500 else 8)
        override = request.app.dependency_overrides
        escritor = override.get(obtener_escritor, obtener_escritor)()
        try:
            uid = getattr(request.state, "usuario_id", None)
            escritor.escribir(
                {
                    "registrado_en": datetime.now(UTC),
                    "momento_sistema": get_reloj().ahora(),
                    "usuario_id": uid,
                    "accion": accion,
                    "interaccion": interaccion,
                    "metodo_http": request.method,
                    "ruta": plantilla,
                    "http_status": status,
                    "resultado": resultado,
                    "entidades": entidades[:MAX_ENTIDADES],
                    "entidades_truncadas": len(entidades) > MAX_ENTIDADES,
                    "ip_origen": _ip(request),
                }
            )
        except Exception:  # la auditoría nunca debe tumbar la respuesta; sin datos en el log
            import logging

            logging.getLogger("noshow.auditoria").exception("No se pudo registrar el evento")
