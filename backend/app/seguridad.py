"""Usuario actual por cabecera `X-Usuario-Id` y matriz de permisos por rol (§10.2, §10.12, P2)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from app.db import get_db
from app.errores import ErrorNegocio
from app.modelos import Usuario

SECRETARIA = "secretaria"
JEFA = "jefa"
AMBOS = frozenset({SECRETARIA, JEFA})

# Matriz declarativa recurso -> roles permitidos. Los routers piden `permiso("<recurso>")`.
MATRIZ: dict[str, frozenset[str]] = {
    "lectura": AMBOS,  # agenda, citas, cupos, candidatos, ofertas, catálogos, FHIR (lectura)
    "escritura": frozenset({SECRETARIA}),  # transiciones, ofrecer, responder, recordatorios
    "panel": frozenset({JEFA}),  # /api/panel/*
    "auditoria": frozenset({JEFA}),  # /api/auditoria y /api/fhir/AuditEvent
    "reloj": AMBOS,
}


def usuario_actual(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    x_usuario_id: Annotated[str | None, Header()] = None,
) -> Usuario:
    if x_usuario_id is None or not x_usuario_id.strip():
        raise ErrorNegocio("USUARIO_REQUERIDO", "Falta la cabecera X-Usuario-Id.", 401)
    try:
        uid = int(x_usuario_id)
    except ValueError:
        uid = None
    usuario = db.get(Usuario, uid) if uid is not None else None
    if usuario is None or not usuario.activo:
        raise ErrorNegocio("USUARIO_INVALIDO", "El usuario no existe o está inactivo.", 401)
    request.state.usuario_id = usuario.usuario_id  # lo lee el middleware de auditoría
    return usuario


def permiso(recurso: str) -> Callable[..., Usuario]:
    """Dependencia que exige que el rol del usuario esté permitido para `recurso`."""
    roles = MATRIZ[recurso]

    def dependencia(usuario: Annotated[Usuario, Depends(usuario_actual)]) -> Usuario:
        if usuario.rol not in roles:
            raise ErrorNegocio(
                "ROL_NO_AUTORIZADO",
                "Tu rol no tiene permiso para esta operación.",
                403,
                {"rol": usuario.rol, "roles_permitidos": sorted(roles)},
            )
        return usuario

    return dependencia
