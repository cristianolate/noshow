"""Convertidores de filas internas a recursos FHIR R4 (dict JSON). Sin acceso a la BD (§22.4.2).

Reglas (§22.2): todo `CodeableConcept` lleva `coding` y `text` en español; si un elemento no
tiene origen en los datos se omite. Fechas ISO 8601 con offset de la zona configurada.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from app.auditoria import auditar
from app.config import get_settings
from app.fhir import mapeos as m
from app.fhir import sistemas as s
from app.modelos import (
    Centro,
    Cita,
    Cupo,
    EventoAuditoria,
    ListaEspera,
    Oferta,
    Paciente,
    Profesional,
)


class Glosas:
    """Resuelve glosas NT N°231 desde diccionarios ya cargados (sin consultas por fila)."""

    def __init__(self, tablas: dict[str, dict[str, str]] | None = None) -> None:
        self._t = tablas or {}

    def __call__(self, tipo: str, codigo: str | None) -> str | None:
        if codigo is None:
            return None
        return self._t.get(tipo, {}).get(codigo, codigo)


def iso(momento: datetime) -> str:
    return momento.astimezone(ZoneInfo(get_settings().zona_horaria)).isoformat()


def concepto(sistema: str, codigo: str, display: str, texto: str | None = None) -> dict[str, Any]:
    return {
        "coding": [{"system": sistema, "code": codigo, "display": display}],
        "text": texto or display,
    }


def ref(tipo: str, id_: object, display: str | None = None) -> dict[str, Any]:
    r: dict[str, Any] = {"reference": f"{tipo}/{id_}"}
    if display:
        r["display"] = display
    return r


def id_location_box(centro_id: str, box: str) -> str:
    return f"{centro_id}-{box}"


def id_schedule(centro_id: str, profesional_id: str) -> str:
    return f"{centro_id}-{profesional_id}"


def _especialidad(codigo: str, glosas: Glosas) -> dict[str, Any]:
    return concepto(s.CS_NT231_ESPECIALIDAD, codigo, glosas("especialidad", codigo) or codigo)


def organizacion(c: Centro, glosas: Glosas) -> dict[str, Any]:
    region = glosas("region", c.region_codigo)
    comuna = glosas("comuna", c.comuna_codigo)
    return {
        "resourceType": "Organization",
        "id": c.centro_id,
        "identifier": [
            {"system": s.SID_CENTRO, "value": c.centro_id},
            {"system": s.SID_DEIS, "value": c.codigo_deis},
        ],
        "active": True,
        "type": [
            concepto(s.CS_ORGANIZATION_TYPE, "prov", "Healthcare Provider", "Prestador de salud")
        ],
        "name": c.nombre,
        "address": [
            {
                "use": "work",
                "text": f"{comuna}, {region} (NT N°231: región {c.region_codigo}, "
                f"comuna {c.comuna_codigo})",
                "district": comuna,
                "state": region,
                "country": "CL",
            }
        ],
    }


def ubicacion_centro(c: Centro) -> dict[str, Any]:
    return {
        "resourceType": "Location",
        "id": c.centro_id,
        "identifier": [{"system": s.SID_CENTRO, "value": c.centro_id}],
        "status": "active",
        "name": c.nombre,
        "mode": "instance",
        "physicalType": concepto(s.CS_LOCATION_PHYSICAL_TYPE, "bu", "Building", "Edificio"),
        "managingOrganization": ref("Organization", c.centro_id),
    }


def ubicacion_box(centro_id: str, box: str) -> dict[str, Any]:
    return {
        "resourceType": "Location",
        "id": id_location_box(centro_id, box),
        "identifier": [{"system": s.SID_BOX, "value": f"{centro_id}/{box}"}],
        "status": "active",
        "name": box,
        "mode": "instance",
        "physicalType": concepto(s.CS_LOCATION_PHYSICAL_TYPE, "ro", "Room", "Sala o box"),
        "managingOrganization": ref("Organization", centro_id),
        "partOf": ref("Location", centro_id),
    }


def profesional(p: Profesional) -> dict[str, Any]:
    return {
        "resourceType": "Practitioner",
        "id": p.profesional_id,
        "identifier": [{"system": s.SID_PROFESIONAL, "value": p.profesional_id}],
        "active": True,
    }


def rol_profesional(p: Profesional, especialidades: Iterable[str], glosas: Glosas) -> dict:
    r: dict[str, Any] = {
        "resourceType": "PractitionerRole",
        "id": p.profesional_id,
        "identifier": [{"system": s.SID_PROFESIONAL, "value": p.profesional_id}],
        "active": True,
        "practitioner": ref("Practitioner", p.profesional_id),
    }
    if p.centro_id:
        r["organization"] = ref("Organization", p.centro_id)
    esp = [_especialidad(e, glosas) for e in sorted(especialidades)]
    if esp:
        r["specialty"] = esp
    return r


def agenda_profesional(
    centro_id: str, profesional_id: str, especialidades: Iterable[str], glosas: Glosas
) -> dict[str, Any]:
    r: dict[str, Any] = {
        "resourceType": "Schedule",
        "id": id_schedule(centro_id, profesional_id),
        "active": True,
        "actor": [ref("Practitioner", profesional_id), ref("Location", centro_id)],
    }
    esp = [_especialidad(e, glosas) for e in sorted(especialidades)]
    if esp:
        r["specialty"] = esp
    return r


def paciente(p: Paciente, glosas: Glosas) -> dict[str, Any]:
    auditar("Patient", p.paciente_id)
    ident: dict[str, Any] = {"system": s.SID_PACIENTE, "value": p.paciente_id}
    if p.tipo_identificador_codigo:
        glosa = glosas("tipo_identificador", p.tipo_identificador_codigo)
        ident["type"] = concepto(
            s.CS_NT231_TIPO_IDENTIFICADOR, p.tipo_identificador_codigo, glosa or ""
        )
    return {"resourceType": "Patient", "id": p.paciente_id, "identifier": [ident], "active": True}


def cita(
    c: Cita,
    glosas: Glosas,
    riesgo: dict[str, Any] | None = None,
    lista_espera_id: int | None = None,
) -> dict[str, Any]:
    auditar("Patient", c.paciente_id)
    estado_fhir, estado_paciente = m.ESTADO_CITA[c.estado]
    r: dict[str, Any] = {
        "resourceType": "Appointment",
        "id": c.cita_id,
        "identifier": [{"system": s.SID_CITA, "value": c.cita_id}],
        "status": estado_fhir,
        "specialty": [_especialidad(c.especialidad_codigo, glosas)],
        "start": iso(c.fecha_hora),
        "end": iso(c.fecha_hora_fin),
        "minutesDuration": c.duracion_min,
        "participant": [
            {
                "actor": ref("Patient", c.paciente_id),
                "required": "required",
                "status": estado_paciente,
            },
            {
                "actor": ref("Practitioner", c.profesional_id),
                "required": "required",
                "status": "accepted",
            },
            {
                "actor": ref("Location", id_location_box(c.centro_id, c.box)),
                "required": "required",
                "status": "accepted",
            },
        ],
    }
    if c.tipo_consulta_codigo:
        glosa = glosas("tipo_consulta", c.tipo_consulta_codigo) or c.tipo_consulta_codigo
        r["appointmentType"] = {"text": glosa}
        r["serviceType"] = [concepto(s.CS_NT231_TIPO_CONSULTA, c.tipo_consulta_codigo, glosa)]
    if estado_fhir == "cancelled" and c.motivo_cancelacion:
        display = m.MOTIVO_CANCELACION_DISPLAY.get(c.motivo_cancelacion, c.motivo_cancelacion)
        r["cancelationReason"] = concepto(s.CS_MOTIVO_CANCELACION, c.motivo_cancelacion, display)
    if c.cupo_origen_id is not None:
        r["slot"] = [ref("Slot", c.cupo_origen_id)]
        if lista_espera_id is not None:
            r["basedOn"] = [ref("ServiceRequest", lista_espera_id)]
    ext: list[dict[str, Any]] = [
        {
            "url": s.EXT_ESTADO_CITA,
            "valueCoding": {
                "system": s.CS_ESTADO_CITA,
                "code": c.estado,
                "display": m.ESTADO_CITA_DISPLAY[c.estado],
            },
        }
    ]
    if riesgo is not None:
        ext.append(
            {
                "url": s.EXT_RIESGO,
                "extension": [
                    {"url": "en-riesgo", "valueBoolean": bool(riesgo["en_riesgo"])},
                    {"url": "inasistencias", "valueInteger": int(riesgo["inasistencias_90d"])},
                ],
            }
        )
    r["extension"] = ext
    return r


def cupo(c: Cupo, glosas: Glosas) -> dict[str, Any]:
    return {
        "resourceType": "Slot",
        "id": str(c.cupo_id),
        "schedule": ref("Schedule", id_schedule(c.centro_id, c.profesional_id)),
        "status": m.CUPO_SLOT[c.estado],
        "start": iso(c.fecha_hora),
        "end": iso(c.fecha_hora_fin),
        "specialty": [_especialidad(c.especialidad_codigo, glosas)],
        "comment": f"Liberado por cancelación de {c.cita_origen_id}",
    }


def lista_espera(e: ListaEspera, glosas: Glosas) -> dict[str, Any]:
    auditar("Patient", e.paciente_id)
    return {
        "resourceType": "ServiceRequest",
        "id": str(e.lista_espera_id),
        "identifier": [{"system": s.SID_LISTA_ESPERA, "value": str(e.lista_espera_id)}],
        "extension": [
            {
                "url": s.EXT_PRIORIDAD_CLINICA,
                "valueCoding": {
                    "system": s.CS_PRIORIDAD_CLINICA,
                    "code": e.prioridad,
                    "display": e.prioridad,
                },
            }
        ],
        "status": m.LISTA_ESPERA_SERVICEREQUEST[e.estado],
        "intent": "order",
        "priority": m.PRIORIDAD_FHIR[e.prioridad],
        "performerType": _especialidad(e.especialidad_codigo, glosas),
        "subject": ref("Patient", e.paciente_id),
        "authoredOn": e.fecha_ingreso.isoformat(),
        "locationReference": [ref("Location", e.centro_id)],
    }


def oferta(o: Oferta, solicitante: str | None) -> dict[str, Any]:
    auditar("Patient", o.paciente_id)
    estado, codigo = m.OFERTA_TASK[o.respuesta]
    r: dict[str, Any] = {
        "resourceType": "Task",
        "id": str(o.oferta_id),
        "identifier": [{"system": s.SID_OFERTA, "value": str(o.oferta_id)}],
        "basedOn": [ref("ServiceRequest", o.lista_espera_id)],
        "status": estado,
        "businessStatus": concepto(s.CS_ESTADO_OFERTA, codigo, m.OFERTA_DISPLAY[o.respuesta]),
        "intent": "proposal",
        "code": {"text": "Oferta de cupo liberado"},
        "description": o.motivo,
        "focus": ref("Slot", o.cupo_id),
        "for": ref("Patient", o.paciente_id),
        "authoredOn": iso(o.ofrecida_en),
    }
    if o.respondida_en:
        r["lastModified"] = iso(o.respondida_en)
    if solicitante:
        r["requester"] = {"display": solicitante}
    if o.observacion:
        r["note"] = [{"text": o.observacion}]
    return r


def evento_auditoria(e: EventoAuditoria, nombre_usuario: str | None) -> dict[str, Any]:
    agente: dict[str, Any] = {"requestor": True}
    if e.usuario_id is not None:
        agente["who"] = {"identifier": {"value": str(e.usuario_id)}}
        if nombre_usuario:
            agente["who"]["display"] = nombre_usuario
    if e.ip_origen:
        agente["network"] = {"address": str(e.ip_origen), "type": "2"}
    r: dict[str, Any] = {
        "resourceType": "AuditEvent",
        "id": str(e.id),
        "type": {
            "system": s.CS_AUDIT_EVENT_TYPE,
            "code": "rest",
            "display": "RESTful Operation",
        },
        "subtype": [
            {"system": s.CS_RESTFUL_INTERACTION, "code": e.interaccion, "display": e.interaccion}
        ],
        "action": m.ACCION_AUDITORIA[e.accion],
        "recorded": iso(e.registrado_en),
        "outcome": str(e.resultado),
        "agent": [agente],
        "source": {"observer": {"display": "noshow-api"}},
    }
    entidades = [{"what": ref(x["tipo"], x["id"])} for x in (e.entidades or [])]
    if entidades:
        r["entity"] = entidades
    return r
