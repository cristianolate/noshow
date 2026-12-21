"""Consulta de eventos de auditoría (§10.12)."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.modelos import EventoAuditoria, Usuario


def _inicio(d: date) -> datetime:
    return datetime.combine(d, time.min, tzinfo=ZoneInfo(get_settings().zona_horaria))


def listar(
    db: Session,
    pagina: int,
    tamano: int,
    desde: date | None = None,
    hasta: date | None = None,
    usuario_id: int | None = None,
    paciente_id: str | None = None,
    accion: str | None = None,
) -> dict[str, Any]:
    q = select(EventoAuditoria)
    if desde:
        q = q.where(EventoAuditoria.registrado_en >= _inicio(desde))
    if hasta:
        q = q.where(EventoAuditoria.registrado_en < _inicio(hasta + timedelta(days=1)))
    if usuario_id is not None:
        q = q.where(EventoAuditoria.usuario_id == usuario_id)
    if accion:
        q = q.where(EventoAuditoria.accion == accion)
    if paciente_id:
        q = q.where(EventoAuditoria.entidades.contains([{"tipo": "Patient", "id": paciente_id}]))
    total = db.scalar(select(func.count()).select_from(q.subquery())) or 0
    filas = db.scalars(
        q.order_by(EventoAuditoria.registrado_en.desc(), EventoAuditoria.id.desc())
        .limit(tamano)
        .offset((pagina - 1) * tamano)
    ).all()
    uids = {e.usuario_id for e in filas if e.usuario_id is not None}
    nombres = (
        dict(
            db.execute(
                select(Usuario.usuario_id, Usuario.nombre).where(Usuario.usuario_id.in_(uids))
            ).all()
        )
        if uids
        else {}
    )
    items = [
        {
            "id": e.id,
            "registrado_en": e.registrado_en.isoformat(),
            "momento_sistema": e.momento_sistema.isoformat(),
            "usuario": None
            if e.usuario_id is None
            else {"usuario_id": e.usuario_id, "nombre": nombres.get(e.usuario_id)},
            "accion": e.accion,
            "interaccion": e.interaccion,
            "metodo_http": e.metodo_http,
            "ruta": e.ruta,
            "http_status": e.http_status,
            "resultado": e.resultado,
            "entidades": e.entidades,
            "entidades_truncadas": e.entidades_truncadas,
            "ip_origen": e.ip_origen,
        }
        for e in filas
    ]
    return {"total": total, "pagina": pagina, "tamano": tamano, "items": items}
