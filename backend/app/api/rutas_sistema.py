"""Rutas de sistema: salud, usuarios, catálogos y reloj (§9, §10.3)."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.db import get_db
from app.errores import ErrorNegocio
from app.modelos import CatalogoN231, Centro, Especialidad, Usuario
from app.reloj import Reloj, get_reloj, guardar_offset
from app.seguridad import permiso

router = APIRouter(prefix="/api", tags=["sistema"])

ESTADOS_CITA = [
    ("agendada", "Agendada"),
    ("confirmada", "Confirmada"),
    ("llego", "Llegó"),
    ("atendida", "Atendida"),
    ("cancelada", "Cancelada"),
    ("no_asistio", "No asistió"),
]
MOTIVOS_CANCELACION = [
    ("paciente_avisa", "Paciente avisa"),
    ("enfermedad", "Enfermedad"),
    ("trabajo", "Trabajo"),
    ("transporte", "Transporte"),
    ("otro", "Otro"),
    ("sin_informacion", "Sin información"),
]


@router.get("/salud")
def salud(db: Annotated[Session, Depends(get_db)]) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
        bd = "ok"
    except Exception:
        bd = "error"
    return {"estado": "ok", "bd": bd}


@router.get("/usuarios")
def usuarios(db: Annotated[Session, Depends(get_db)]) -> list[dict[str, Any]]:
    filas = db.scalars(select(Usuario).where(Usuario.activo).order_by(Usuario.usuario_id))
    return [
        {"usuario_id": u.usuario_id, "nombre": u.nombre, "rol": u.rol, "centro_id": u.centro_id}
        for u in filas
    ]


@router.get("/catalogos", dependencies=[Depends(permiso("lectura"))])
def catalogos(db: Annotated[Session, Depends(get_db)]) -> dict[str, Any]:
    glosas = {
        (c.tipo, c.codigo): c.glosa
        for c in db.scalars(select(CatalogoN231).where(CatalogoN231.tipo.in_(["region", "comuna"])))
    }

    def ref(tipo: str, codigo: str) -> dict[str, str]:
        return {"codigo": codigo, "glosa": glosas.get((tipo, codigo), codigo)}

    centros = [
        {
            "centro_id": c.centro_id,
            "nombre": c.nombre,
            "codigo_deis": c.codigo_deis,
            "region": ref("region", c.region_codigo),
            "comuna": ref("comuna", c.comuna_codigo),
        }
        for c in db.scalars(select(Centro).order_by(Centro.centro_id))
    ]
    especialidades = [
        {"codigo": e.codigo, "glosa": e.glosa}
        for e in db.scalars(select(Especialidad).order_by(Especialidad.codigo))
    ]
    fechas = db.execute(
        text(
            "SELECT DISTINCT (fecha_hora AT TIME ZONE 'America/Santiago')::date AS f "
            "FROM cita ORDER BY f"
        )
    ).scalars()
    return {
        "centros": centros,
        "especialidades": especialidades,
        "estados_cita": [{"valor": v, "etiqueta": e} for v, e in ESTADOS_CITA],
        "motivos_cancelacion": [{"valor": v, "etiqueta": e} for v, e in MOTIVOS_CANCELACION],
        "fechas_con_agenda": [f.isoformat() for f in fechas],
    }


class CambioReloj(BaseModel):
    ahora: datetime


def _estado_reloj(reloj: Reloj) -> dict[str, Any]:
    ahora = reloj.ahora()
    return {
        "ahora": ahora.isoformat(),
        "fecha_referencia": ahora.date().isoformat(),
        "modo": reloj.modo,
        "editable": reloj.editable,
    }


def _exigir_editable(reloj: Reloj) -> None:
    if not reloj.editable:
        raise ErrorNegocio(
            "RELOJ_NO_EDITABLE", "El reloj no se puede modificar en modo «real».", 409
        )


@router.get("/sistema/reloj", dependencies=[Depends(permiso("reloj"))])
def leer_reloj(reloj: Annotated[Reloj, Depends(get_reloj)]) -> dict[str, Any]:
    return _estado_reloj(reloj)


@router.put("/sistema/reloj", dependencies=[Depends(permiso("reloj"))])
def fijar_reloj(
    cambio: CambioReloj,
    reloj: Annotated[Reloj, Depends(get_reloj)],
    db: Annotated[Session, Depends(get_db)],
) -> dict[str, Any]:
    _exigir_editable(reloj)
    if cambio.ahora.tzinfo is None:
        raise ErrorNegocio("VALIDACION", "«ahora» debe incluir zona horaria.", 422)
    reloj.fijar(cambio.ahora)
    guardar_offset(db, cambio.ahora)
    db.commit()
    return _estado_reloj(reloj)


@router.post("/sistema/reloj/reiniciar", dependencies=[Depends(permiso("reloj"))])
def reiniciar_reloj(
    reloj: Annotated[Reloj, Depends(get_reloj)], db: Annotated[Session, Depends(get_db)]
) -> dict[str, Any]:
    _exigir_editable(reloj)
    inicial = reloj.reiniciar()
    guardar_offset(db, inicial)
    db.commit()
    return _estado_reloj(reloj)
