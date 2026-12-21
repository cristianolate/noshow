"""Recordatorios priorizados (§13, D46): listado por riesgo y registro con transición R1."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auditoria import auditar
from app.config import get_settings
from app.errores import ErrorNegocio
from app.modelos import Cita, Paciente, Recordatorio, Usuario
from app.servicios import citas as srv_citas
from app.servicios.riesgo import riesgo_en_lote


def motivo(riesgo: dict[str, Any]) -> str:
    n = riesgo["inasistencias_90d"]
    if riesgo["en_riesgo"]:
        return f"Riesgo de inasistencia: {n} inasistencias en 90 días"
    if n == 1:
        return "1 inasistencia en 90 días"
    return "Sin inasistencias recientes"


def _a_dict(r: Recordatorio, nombre: str) -> dict[str, Any]:
    return {
        "recordatorio_id": r.recordatorio_id,
        "cita_id": r.cita_id,
        "resultado": r.resultado,
        "observacion": r.observacion,
        "registrado_en": r.registrado_en.isoformat(),
        "usuario": {"usuario_id": r.usuario_id, "nombre": nombre},
    }


def listar(
    db: Session, ahora: datetime, fecha: date | None, centro_id: str | None
) -> list[dict[str, Any]]:
    fecha = fecha or ahora.date() + timedelta(days=1)
    consulta = srv_citas.consulta_citas().where(
        Cita.estado == "agendada",
        func.date(func.timezone(get_settings().zona_horaria, Cita.fecha_hora)) == fecha,
    )
    if centro_id:
        consulta = consulta.where(Cita.centro_id == centro_id)
    filas = db.execute(consulta).all()
    riesgos = riesgo_en_lote(db, [f.Cita.paciente_id for f in filas], ahora.date())
    ids = [f.Cita.cita_id for f in filas]
    ultimos: dict[str, dict[str, Any]] = {}
    if ids:  # último recordatorio de cada cita en una sola consulta
        q = (
            select(Recordatorio, Usuario.nombre)
            .join(Usuario, Usuario.usuario_id == Recordatorio.usuario_id)
            .where(Recordatorio.cita_id.in_(ids))
            .order_by(Recordatorio.cita_id, Recordatorio.registrado_en.desc(),
                      Recordatorio.recordatorio_id.desc())
            .distinct(Recordatorio.cita_id)
        )  # fmt: skip
        for r, nombre in db.execute(q):
            d = _a_dict(r, nombre)
            ultimos[r.cita_id] = {
                "resultado": d["resultado"],
                "registrado_en": d["registrado_en"],
                "usuario": d["usuario"],
            }
    items = []
    for f in filas:
        riesgo = riesgos[f.Cita.paciente_id]
        item = srv_citas.cita_a_dict(f, riesgo)
        item["motivo"] = motivo(riesgo)
        item["ultimo_recordatorio"] = ultimos.get(f.Cita.cita_id)
        items.append(item)
    items.sort(
        key=lambda i: (
            not i["riesgo_inasistencia"]["en_riesgo"],
            -i["riesgo_inasistencia"]["inasistencias_90d"],
            i["fecha_hora"],
            i["cita_id"],
        )
    )
    for n, item in enumerate(items, start=1):
        item["prioridad_recordatorio"] = n
    return items


def registrar(
    db: Session,
    cita_id: str,
    resultado: str,
    observacion: str | None,
    usuario: Usuario,
    ahora: datetime,
) -> dict[str, Any]:
    cita = db.get(Cita, cita_id)
    if cita is None:
        raise ErrorNegocio("NO_ENCONTRADO", f"No existe la cita {cita_id}.", 404)
    rec = Recordatorio(
        cita_id=cita_id,
        registrado_en=ahora,
        usuario_id=usuario.usuario_id,
        resultado=resultado,
        observacion=observacion,
    )
    db.add(rec)
    db.flush()
    if resultado == "confirma" and cita.estado == "agendada":
        cita_dict = srv_citas.transicionar(
            db, cita_id, "confirmada", usuario, ahora, observacion="Confirmada por recordatorio"
        )["cita"]  # hace commit de todo, incluido el recordatorio
    else:
        cita_dict = srv_citas.obtener_cita(db, cita_id, ahora.date())
        db.commit()
    return {"recordatorio": _a_dict(rec, usuario.nombre), "cita": cita_dict}


def riesgo_paciente(db: Session, paciente_id: str, fecha_referencia: date) -> dict[str, Any]:
    if db.get(Paciente, paciente_id) is None:
        raise ErrorNegocio("NO_ENCONTRADO", f"No existe el paciente {paciente_id}.", 404)
    auditar("Patient", paciente_id)
    return riesgo_en_lote(db, [paciente_id], fecha_referencia)[paciente_id]
