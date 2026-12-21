"""Agenda diaria agrupada por profesional o box, con riesgo en lote (§10.4)."""

from __future__ import annotations

from collections import Counter
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.modelos import Centro, Cita, Usuario
from app.reloj import Reloj
from app.servicios.citas import cita_a_dict, consulta_citas
from app.servicios.cupos import expirar_vencidos
from app.servicios.riesgo import riesgo_en_lote

ESTADOS = ("agendada", "confirmada", "llego", "atendida", "cancelada", "no_asistio")
CUPOS_ABIERTOS = frozenset({"disponible", "ofreciendo"})


def _limites_dia(fecha: date) -> tuple[datetime, datetime]:
    zona = ZoneInfo(get_settings().zona_horaria)
    ini = datetime.combine(fecha, time.min, tzinfo=zona)
    return ini, datetime.combine(fecha + timedelta(days=1), time.min, tzinfo=zona)


def construir_agenda(
    db: Session,
    usuario: Usuario,
    reloj: Reloj,
    fecha: date | None,
    centro_id: str | None,
    agrupar_por: str,
) -> dict[str, Any]:
    ahora = reloj.ahora()
    ref = ahora.date()
    expirar_vencidos(db, ahora)
    fecha = fecha or ref
    centro_id = centro_id or usuario.centro_id
    if centro_id is None:
        centro_id = db.scalar(select(func.min(Centro.centro_id)))
    ini, fin = _limites_dia(fecha)
    filas = db.execute(
        consulta_citas()
        .where(Cita.centro_id == centro_id, Cita.fecha_hora >= ini, Cita.fecha_hora < fin)
        .order_by(Cita.fecha_hora, Cita.cita_id)
    ).all()
    riesgos = riesgo_en_lote(db, (f.Cita.paciente_id for f in filas), ref)

    por_estado = Counter(f.Cita.estado for f in filas)
    grupos: dict[str, dict[str, Any]] = {}
    for f in filas:
        clave = f.Cita.profesional_id if agrupar_por == "profesional" else f.Cita.box
        if clave not in grupos:
            etiqueta = clave
            if agrupar_por == "profesional":
                etiqueta = f"{clave} · {f.especialidad_glosa}"
            grupos[clave] = {"clave": clave, "etiqueta": etiqueta, "citas": []}
        grupos[clave]["citas"].append(cita_a_dict(f, riesgos[f.Cita.paciente_id]))

    en_riesgo = {p for p, r in riesgos.items() if r["en_riesgo"]}
    resultado = {
        "fecha": fecha.isoformat(),
        "centro_id": centro_id,
        "agrupado_por": agrupar_por,
        "ahora": ahora.isoformat(),
        "fecha_referencia": ref.isoformat(),
        "resumen": {
            "total": len(filas),
            "por_estado": {e: por_estado.get(e, 0) for e in ESTADOS},
            "cupos_abiertos": sum(1 for f in filas if f.cupo_estado in CUPOS_ABIERTOS),
            "pacientes_en_riesgo": len(en_riesgo),
        },
        "grupos": [grupos[k] for k in sorted(grupos)],
    }
    db.commit()  # persiste la expiración de cupos vencidos (tras armar la respuesta)
    return resultado
