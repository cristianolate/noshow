"""Ofertas R5: ofrecer, responder (revalida al aceptar) y detalle de cupo (§8.5, §10.8, §10.9)."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auditoria import auditar
from app.errores import ErrorNegocio, traducir_integridad
from app.modelos import Cita, Cupo, HistorialEstadoCita, ListaEspera, Oferta, Usuario
from app.servicios import citas as srv_citas
from app.servicios import cupos as srv_cupos

_SQL_CITA_SOLAPADA = text(
    """SELECT 1 FROM cita
 WHERE paciente_id = :pac AND estado IN ('agendada','confirmada','llego','atendida')
   AND tstzrange(fecha_hora, fecha_hora_fin, '[)') && tstzrange(:ini, :fin, '[)') LIMIT 1"""
)
_SQL_BOX_OCUPADO = text(
    """SELECT 1 FROM cita
 WHERE centro_id = :centro AND box = :box AND estado IN ('agendada','confirmada','llego','atendida')
   AND tstzrange(fecha_hora, fecha_hora_fin, '[)') && tstzrange(:ini, :fin, '[)') LIMIT 1"""
)


def ofertas_a_dicts(db: Session, ofertas: list[Oferta]) -> list[dict[str, Any]]:
    """Formato de «oferta completa» (§10.8); resuelve los nombres de usuario en una consulta."""
    uids = {o.ofrecida_por for o in ofertas} | {
        o.respondida_por for o in ofertas if o.respondida_por is not None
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

    def usuario(uid: int | None) -> dict[str, Any] | None:
        return None if uid is None else {"usuario_id": uid, "nombre": nombres.get(uid)}

    for o in ofertas:
        auditar("Patient", o.paciente_id)
        auditar("Task", o.oferta_id)
    return [
        {
            "oferta_id": o.oferta_id,
            "cupo_id": o.cupo_id,
            "paciente_id": o.paciente_id,
            "lista_espera_id": o.lista_espera_id,
            "orden_en_cupo": o.orden_en_cupo,
            "prioridad": o.prioridad,
            "fecha_ingreso": o.fecha_ingreso.isoformat(),
            "motivo": o.motivo,
            "ofrecida_en": o.ofrecida_en.isoformat(),
            "ofrecida_por": usuario(o.ofrecida_por),
            "respuesta": o.respuesta,
            "respondida_en": o.respondida_en.isoformat() if o.respondida_en else None,
            "respondida_por": usuario(o.respondida_por),
            "observacion": o.observacion,
        }
        for o in ofertas
    ]


def _no_encontrada(oferta_id: int) -> ErrorNegocio:
    return ErrorNegocio("NO_ENCONTRADO", f"No existe la oferta {oferta_id}.", 404)


def obtener_oferta(db: Session, oferta_id: int) -> dict[str, Any]:
    o = db.get(Oferta, oferta_id)
    if o is None:
        raise _no_encontrada(oferta_id)
    return ofertas_a_dicts(db, [o])[0]


def detalle_cupo(db: Session, cupo_id: int, ahora: datetime) -> dict[str, Any]:
    srv_cupos.expirar_vencidos(db, ahora)
    cupo = srv_cupos.obtener_cupo(db, cupo_id)
    ofertas = db.scalars(
        select(Oferta)
        .where(Oferta.cupo_id == cupo_id)
        .order_by(Oferta.orden_en_cupo)
        .execution_options(populate_existing=True)
    ).all()
    lista = ofertas_a_dicts(db, list(ofertas))
    detalle = srv_cupos.resumen_cupo(db, cupo)
    detalle["ofertas"] = lista
    detalle["oferta_pendiente"] = next((x for x in lista if x["respuesta"] == "pendiente"), None)
    detalle["cita_recuperada"] = (
        srv_citas.obtener_cita(db, cupo.cita_recuperada_id, ahora.date())
        if cupo.cita_recuperada_id
        else None
    )
    db.commit()
    return detalle


def _crear_siguiente(
    db: Session, cupo: Cupo, usuario: Usuario, ahora: datetime, observacion: str | None
) -> Oferta | None:
    """Ofrece al primer elegible o deja el cupo en `sin_candidatos`. No hace commit."""
    total, candidatos = srv_cupos.armar_candidatos(db, cupo, 1, ahora.date())
    if not candidatos:
        cupo.estado = "sin_candidatos"
        db.flush()
        return None
    c = candidatos[0]
    orden = (
        db.scalar(
            select(func.coalesce(func.max(Oferta.orden_en_cupo), 0)).where(
                Oferta.cupo_id == cupo.cupo_id
            )
        )
        + 1
    )
    oferta = Oferta(
        cupo_id=cupo.cupo_id,
        lista_espera_id=c["lista_espera_id"],
        paciente_id=c["paciente_id"],
        orden_en_cupo=orden,
        posicion_en_lista=1,
        prioridad=c["prioridad"],
        fecha_ingreso=datetime.fromisoformat(c["fecha_ingreso"]).date(),
        motivo=c["motivo"],
        ofrecida_en=ahora,
        ofrecida_por=usuario.usuario_id,
        respuesta="pendiente",
        observacion=observacion,
    )
    db.add(oferta)
    cupo.estado = "ofreciendo"
    db.flush()
    return oferta


def _flush_traducido(db: Session) -> None:
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        traducido = traducir_integridad(exc)
        if traducido is None:
            raise
        raise traducido from exc


def ofrecer(
    db: Session, cupo_id: int, usuario: Usuario, ahora: datetime, observacion: str | None = None
) -> tuple[int, dict[str, Any]]:
    """Ofrece el cupo al primer elegible. Devuelve `(status_http, cuerpo)`."""
    cupo = srv_cupos.obtener_cupo(db, cupo_id, bloquear=True)
    if cupo.estado in srv_cupos.ESTADOS_CERRADOS:
        raise ErrorNegocio(
            "CUPO_NO_DISPONIBLE",
            f"El cupo está {cupo.estado} y no admite ofertas.",
            409,
            {"estado": cupo.estado},
        )
    if ahora >= cupo.fecha_hora:  # D57: se expira en esta misma llamada y se persiste
        srv_cupos.expirar_vencidos(db, ahora)
        db.commit()
        raise ErrorNegocio(
            "CUPO_VENCIDO", "La hora del cupo ya pasó; el cupo expiró.", 409, {"estado": "expirado"}
        )
    srv_cupos.expirar_vencidos(db, ahora)
    pendiente = db.scalar(
        select(Oferta.oferta_id).where(Oferta.cupo_id == cupo_id, Oferta.respuesta == "pendiente")
    )
    if pendiente is not None:
        raise ErrorNegocio(
            "OFERTA_PENDIENTE_EXISTENTE",
            "El cupo ya tiene una oferta pendiente.",
            409,
            {"oferta_id": pendiente},
        )
    oferta = _crear_siguiente(db, cupo, usuario, ahora, observacion)
    _flush_traducido(db)
    cuerpo = {
        "oferta": None if oferta is None else ofertas_a_dicts(db, [oferta])[0],
        "cupo": srv_cupos.resumen_cupo(db, cupo),
    }
    db.commit()
    return (200 if oferta is None else 201), cuerpo


def _revalidar_aceptacion(db: Session, oferta: Oferta, cupo: Cupo) -> None:
    """R4(1), R4(4) y R6 al aceptar; si falla, 409 y la oferta sigue pendiente."""
    entrada = db.scalar(
        select(ListaEspera)
        .where(ListaEspera.lista_espera_id == oferta.lista_espera_id)
        .with_for_update()
    )
    if entrada is None or entrada.estado != "activa":
        raise ErrorNegocio(
            "LISTA_ESPERA_NO_ACTIVA",
            "La persona ya no está activa en la lista de espera (p. ej., ya aceptó otro cupo).",
            409,
            {"paciente_id": oferta.paciente_id},
        )
    ventana = {"ini": cupo.fecha_hora, "fin": cupo.fecha_hora_fin}
    if db.execute(_SQL_CITA_SOLAPADA, {"pac": oferta.paciente_id, **ventana}).first():
        raise ErrorNegocio(
            "PACIENTE_CON_CITA_A_ESA_HORA",
            "La persona ya tiene una cita en ese horario. Registra «rechaza» con una observación.",
            409,
            {"paciente_id": oferta.paciente_id},
        )
    if db.execute(_SQL_BOX_OCUPADO, {"centro": cupo.centro_id, "box": cupo.box, **ventana}).first():
        raise ErrorNegocio(
            "BOX_OCUPADO",
            "El box ya está ocupado en ese horario. Registra «rechaza» con una observación.",
            409,
            {"box": cupo.box},
        )


def _aceptar(db: Session, oferta: Oferta, cupo: Cupo, usuario: Usuario, ahora: datetime) -> Cita:
    numero = db.scalar(text("SELECT nextval('seq_cita_recuperada')"))
    cita = Cita(
        cita_id=f"REC-{numero:06d}",
        centro_id=cupo.centro_id,
        profesional_id=cupo.profesional_id,
        box=cupo.box,
        especialidad_codigo=cupo.especialidad_codigo,
        tipo_consulta_codigo=cupo.tipo_consulta_codigo,
        paciente_id=oferta.paciente_id,
        fecha_hora=cupo.fecha_hora,
        duracion_min=cupo.duracion_min,
        fecha_hora_fin=cupo.fecha_hora_fin,
        estado="confirmada",
        origen="recuperada",
        cupo_origen_id=cupo.cupo_id,
        actualizada_en=ahora,
    )
    db.add(cita)
    db.flush()
    db.add(
        HistorialEstadoCita(
            cita_id=cita.cita_id,
            estado_origen=None,
            estado_destino="confirmada",
            momento=ahora,
            usuario_id=usuario.usuario_id,
            observacion=f"Cupo recuperado #{cupo.cupo_id}",
        )
    )
    entrada = db.get(ListaEspera, oferta.lista_espera_id)
    entrada.estado = "asignada"
    entrada.asignada_cupo_id = cupo.cupo_id
    cupo.estado = "recuperado"
    cupo.cerrado_en = ahora
    cupo.cita_recuperada_id = cita.cita_id
    return cita


def responder(
    db: Session,
    oferta_id: int,
    respuesta: str,
    usuario: Usuario,
    ahora: datetime,
    observacion: str | None = None,
) -> dict[str, Any]:
    cupo_id = db.scalar(select(Oferta.cupo_id).where(Oferta.oferta_id == oferta_id))
    if cupo_id is None:
        raise _no_encontrada(oferta_id)
    cupo = srv_cupos.obtener_cupo(db, cupo_id, bloquear=True)
    srv_cupos.expirar_vencidos(db, ahora)
    oferta = db.get(Oferta, oferta_id)
    db.refresh(oferta)
    db.refresh(cupo)
    if oferta.respuesta != "pendiente":
        db.commit()  # conserva la expiración si la hubo
        raise ErrorNegocio(
            "OFERTA_YA_RESPONDIDA",
            "La oferta ya tiene respuesta.",
            409,
            {"respuesta": oferta.respuesta},
        )
    cita = None
    siguiente = None
    if respuesta == "acepta":
        _revalidar_aceptacion(db, oferta, cupo)
    oferta.respuesta = respuesta
    oferta.respondida_en = ahora
    oferta.respondida_por = usuario.usuario_id
    oferta.observacion = observacion
    db.flush()
    if respuesta == "acepta":
        cita = _aceptar(db, oferta, cupo, usuario, ahora)
    else:
        siguiente = _crear_siguiente(db, cupo, usuario, ahora, None)
    _flush_traducido(db)
    dicts = ofertas_a_dicts(db, [oferta] + ([siguiente] if siguiente else []))
    cuerpo = {
        "oferta": dicts[0],
        "cupo": srv_cupos.resumen_cupo(db, cupo),
        "siguiente_oferta": dicts[1] if siguiente else None,
        "cita_creada": (
            srv_citas.obtener_cita(db, cita.cita_id, ahora.date()) if cita is not None else None
        ),
    }
    db.commit()
    return cuerpo
