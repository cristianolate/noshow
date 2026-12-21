"""Historial de ofertas (§10.10): listado paginado y exportación CSV (D63)."""

from __future__ import annotations

import csv
import io
from datetime import date, datetime
from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.auditoria import auditar
from app.config import get_settings
from app.modelos import Cupo, Especialidad, Oferta, Usuario
from app.servicios import cupos as srv_cupos
from app.servicios import ofertas as srv_ofertas

COLUMNAS = (
    "oferta_id", "cupo_id", "fecha_cupo", "hora_cupo", "especialidad_codigo", "especialidad",
    "profesional_id", "box", "paciente_id", "prioridad", "fecha_ingreso", "orden_en_cupo",
    "ofrecida_en", "ofrecida_por", "respuesta", "respondida_en", "respondida_por", "observacion",
)  # fmt: skip
_PELIGROSOS = ("=", "+", "-", "@")


def _consulta(
    desde: date | None,
    hasta: date | None,
    centro_id: str | None,
    especialidad_codigo: str | None,
    respuesta: str | None,
    paciente_id: str | None,
) -> Select[Any]:
    zona = get_settings().zona_horaria
    fecha_local = func.date(func.timezone(zona, Oferta.ofrecida_en))
    q = select(Oferta, Cupo).join(Cupo, Cupo.cupo_id == Oferta.cupo_id)
    if desde:
        q = q.where(fecha_local >= desde)
    if hasta:
        q = q.where(fecha_local <= hasta)
    if centro_id:
        q = q.where(Cupo.centro_id == centro_id)
    if especialidad_codigo:
        q = q.where(Cupo.especialidad_codigo == especialidad_codigo)
    if respuesta:
        q = q.where(Oferta.respuesta == respuesta)
    if paciente_id:
        q = q.where(Oferta.paciente_id == paciente_id)
    return q.order_by(Oferta.ofrecida_en.desc(), Oferta.oferta_id.desc())


def _glosas(db: Session, cupos: list[Cupo]) -> dict[str, str]:
    codigos = {c.especialidad_codigo for c in cupos}
    if not codigos:
        return {}
    return dict(
        db.execute(
            select(Especialidad.codigo, Especialidad.glosa).where(Especialidad.codigo.in_(codigos))
        ).all()
    )


def listar(
    db: Session, ahora: datetime, pagina: int, tamano: int, **filtros: Any
) -> dict[str, Any]:
    srv_cupos.expirar_vencidos(db, ahora)
    q = _consulta(**filtros)
    total = db.scalar(select(func.count()).select_from(q.order_by(None).subquery())) or 0
    filas = db.execute(
        q.limit(tamano).offset((pagina - 1) * tamano).execution_options(populate_existing=True)
    ).all()
    ofertas = [o for o, _ in filas]
    cupos = [c for _, c in filas]
    glosas = _glosas(db, cupos)
    items = srv_ofertas.ofertas_a_dicts(db, ofertas)
    for item, c in zip(items, cupos, strict=True):
        item["cupo"] = {
            "fecha_hora": c.fecha_hora.isoformat(),
            "profesional_id": c.profesional_id,
            "box": c.box,
            "especialidad": {
                "codigo": c.especialidad_codigo,
                "glosa": glosas.get(c.especialidad_codigo),
            },
        }
    db.commit()  # persiste la expiración
    return {"total": total, "pagina": pagina, "tamano": tamano, "items": items}


def _celda(valor: Any) -> str:
    texto = "" if valor is None else str(valor)
    return "'" + texto if texto.startswith(_PELIGROSOS) else texto


def exportar_csv(db: Session, ahora: datetime, **filtros: Any) -> str:
    srv_cupos.expirar_vencidos(db, ahora)
    filas = db.execute(_consulta(**filtros).execution_options(populate_existing=True)).all()
    db.commit()
    cupos = [c for _, c in filas]
    glosas = _glosas(db, cupos)
    uids = {o.ofrecida_por for o, _ in filas} | {
        o.respondida_por for o, _ in filas if o.respondida_por is not None
    }
    nombres = (
        dict(
            db.execute(
                select(Usuario.usuario_id, Usuario.nombre).where(Usuario.usuario_id.in_(uids))
            ).all()
        )
        if uids
        else {}
    )
    zona = get_settings().zona_horaria
    from zoneinfo import ZoneInfo

    z = ZoneInfo(zona)

    def local(dt: datetime | None) -> str:
        return dt.astimezone(z).isoformat() if dt else ""

    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\r\n")
    w.writerow(COLUMNAS)
    for o, c in filas:
        auditar("Patient", o.paciente_id)
        fh = c.fecha_hora.astimezone(z)
        w.writerow(
            _celda(v)
            for v in (
                o.oferta_id, o.cupo_id, fh.date().isoformat(), fh.strftime("%H:%M"),
                c.especialidad_codigo, glosas.get(c.especialidad_codigo), c.profesional_id,
                c.box, o.paciente_id, o.prioridad, o.fecha_ingreso.isoformat(), o.orden_en_cupo,
                local(o.ofrecida_en), nombres.get(o.ofrecida_por), o.respuesta,
                local(o.respondida_en),
                nombres.get(o.respondida_por) if o.respondida_por is not None else None,
                o.observacion,
            )
        )  # fmt: skip
    return buf.getvalue()
