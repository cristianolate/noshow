"""Citas: consulta, historial y transiciones R1 con liberación de cupo R2 (§8.1, §8.2, §10.5)."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from sqlalchemy import Select, select
from sqlalchemy.orm import Session, aliased

from app.auditoria import auditar
from app.dominio.estados import acciones_permitidas, validar_transicion
from app.dominio.liberacion import libera_cupo
from app.errores import ErrorNegocio, traducir_integridad
from app.modelos import (
    CatalogoN231,
    Cita,
    Cupo,
    Especialidad,
    HistorialEstadoCita,
    Paciente,
    Usuario,
)
from app.servicios.riesgo import riesgo_en_lote

MOTIVOS_VALIDOS = frozenset(
    {"paciente_avisa", "enfermedad", "trabajo", "transporte", "otro", "sin_informacion"}
)


def consulta_citas() -> Select:
    """Cita + glosas + cupo generado (una sola consulta, sin N+1)."""
    tc = aliased(CatalogoN231)
    ti = aliased(CatalogoN231)
    return (
        select(
            Cita,
            Especialidad.glosa.label("especialidad_glosa"),
            tc.glosa.label("tipo_consulta_glosa"),
            Paciente.tipo_identificador_codigo.label("tipo_identificador_codigo"),
            ti.glosa.label("tipo_identificador_glosa"),
            Cupo.cupo_id.label("cupo_id"),
            Cupo.estado.label("cupo_estado"),
        )
        .join(Especialidad, Especialidad.codigo == Cita.especialidad_codigo)
        .join(Paciente, Paciente.paciente_id == Cita.paciente_id)
        .outerjoin(tc, (tc.tipo == "tipo_consulta") & (tc.codigo == Cita.tipo_consulta_codigo))
        .outerjoin(
            ti,
            (ti.tipo == "tipo_identificador") & (ti.codigo == Paciente.tipo_identificador_codigo),
        )
        .outerjoin(Cupo, Cupo.cita_origen_id == Cita.cita_id)
    )


def _ref(codigo: str | None, glosa: str | None) -> dict[str, str] | None:
    if codigo is None:
        return None
    return {"codigo": codigo, "glosa": glosa or codigo}


def cita_a_dict(fila: Any, riesgo: dict) -> dict[str, Any]:
    c: Cita = fila.Cita
    auditar("Patient", c.paciente_id)
    return {
        "cita_id": c.cita_id,
        "fecha_hora": c.fecha_hora.isoformat(),
        "fecha_hora_fin": c.fecha_hora_fin.isoformat(),
        "duracion_min": c.duracion_min,
        "profesional_id": c.profesional_id,
        "box": c.box,
        "centro_id": c.centro_id,
        "especialidad": _ref(c.especialidad_codigo, fila.especialidad_glosa),
        "tipo_consulta": _ref(c.tipo_consulta_codigo, fila.tipo_consulta_glosa),
        "paciente": {
            "paciente_id": c.paciente_id,
            "tipo_identificador": _ref(
                fila.tipo_identificador_codigo, fila.tipo_identificador_glosa
            ),
        },
        "estado": c.estado,
        "origen": c.origen,
        "riesgo_inasistencia": riesgo,
        "acciones_permitidas": acciones_permitidas(c.estado),
        "cupo": (
            None if fila.cupo_id is None else {"cupo_id": fila.cupo_id, "estado": fila.cupo_estado}
        ),
    }


def _no_encontrada(cita_id: str) -> ErrorNegocio:
    return ErrorNegocio("NO_ENCONTRADO", f"No existe la cita {cita_id}.", 404)


def obtener_cita(db: Session, cita_id: str, fecha_referencia: date) -> dict[str, Any]:
    fila = db.execute(consulta_citas().where(Cita.cita_id == cita_id)).first()
    if fila is None:
        raise _no_encontrada(cita_id)
    riesgo = riesgo_en_lote(db, [fila.Cita.paciente_id], fecha_referencia)
    return cita_a_dict(fila, riesgo[fila.Cita.paciente_id])


def historial_cita(db: Session, cita_id: str) -> list[dict[str, Any]]:
    if db.get(Cita, cita_id) is None:
        raise _no_encontrada(cita_id)
    filas = db.execute(
        select(HistorialEstadoCita, Usuario.nombre)
        .join(Usuario, Usuario.usuario_id == HistorialEstadoCita.usuario_id)
        .where(HistorialEstadoCita.cita_id == cita_id)
        .order_by(HistorialEstadoCita.momento, HistorialEstadoCita.id)
    )
    return [
        {
            "estado_origen": h.estado_origen,
            "estado_destino": h.estado_destino,
            "momento": h.momento.isoformat(),
            "usuario": {"usuario_id": h.usuario_id, "nombre": nombre},
            "observacion": h.observacion,
        }
        for h, nombre in filas
    ]


def transicionar(
    db: Session,
    cita_id: str,
    estado_destino: str,
    usuario: Usuario,
    ahora: datetime,
    motivo_cancelacion: str | None = None,
    observacion: str | None = None,
) -> dict[str, Any]:
    """Aplica R1 y R2 en una sola transacción, con la cita bloqueada (`FOR UPDATE`)."""
    cita = db.scalars(select(Cita).where(Cita.cita_id == cita_id).with_for_update()).first()
    if cita is None:
        raise _no_encontrada(cita_id)
    auditar("Appointment", cita.cita_id)
    origen = cita.estado
    validar_transicion(origen, estado_destino)  # 409 TRANSICION_INVALIDA; nada se escribe
    if estado_destino == "cancelada":
        motivo = motivo_cancelacion or "sin_informacion"
        if motivo not in MOTIVOS_VALIDOS:
            raise ErrorNegocio(
                "VALIDACION",
                "Motivo de cancelación no válido.",
                422,
                {"motivos_validos": sorted(MOTIVOS_VALIDOS)},
            )
        cita.motivo_cancelacion = motivo
        cita.cancelada_en = ahora
    cita.estado = estado_destino
    cita.actualizada_en = ahora
    db.add(
        HistorialEstadoCita(
            cita_id=cita.cita_id,
            estado_origen=origen,
            estado_destino=estado_destino,
            momento=ahora,
            usuario_id=usuario.usuario_id,
            observacion=observacion,
        )
    )
    libera, motivo_no = libera_cupo(estado_destino, cita.fecha_hora, ahora)
    if libera:
        db.add(
            Cupo(
                cita_origen_id=cita.cita_id,
                centro_id=cita.centro_id,
                profesional_id=cita.profesional_id,
                box=cita.box,
                especialidad_codigo=cita.especialidad_codigo,
                tipo_consulta_codigo=cita.tipo_consulta_codigo,
                fecha_hora=cita.fecha_hora,
                fecha_hora_fin=cita.fecha_hora_fin,
                duracion_min=cita.duracion_min,
                estado="disponible",
                liberado_en=ahora,
            )
        )
    try:
        db.flush()
    except Exception as exc:  # restricciones de BD (R5/R6)
        db.rollback()
        traducido = traducir_integridad(exc)
        if traducido is None:
            raise
        raise traducido from exc
    resultado = obtener_cita(db, cita.cita_id, ahora.date())
    db.commit()
    cupo = resultado["cupo"]
    return {
        "cita": resultado,
        "cupo_liberado": libera,
        "cupo": cupo if libera else None,
        "motivo_no_liberado": motivo_no,
    }
