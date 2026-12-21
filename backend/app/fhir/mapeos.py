"""Tablas de mapeo del modelo interno a FHIR (§22.4.2). Todo concepto tiene exactamente un mapeo."""

from __future__ import annotations

# Estado interno de la cita -> (Appointment.status, participant[Patient].status)
ESTADO_CITA: dict[str, tuple[str, str]] = {
    "agendada": ("pending", "needs-action"),
    "confirmada": ("booked", "accepted"),
    "llego": ("arrived", "accepted"),
    "atendida": ("fulfilled", "accepted"),
    "cancelada": ("cancelled", "declined"),
    "no_asistio": ("noshow", "accepted"),
}

ESTADO_CITA_DISPLAY: dict[str, str] = {
    "agendada": "Agendada",
    "confirmada": "Confirmada",
    "llego": "Llegó",
    "atendida": "Atendida",
    "cancelada": "Cancelada",
    "no_asistio": "No asistió",
}

# Estado del cupo -> Slot.status
CUPO_SLOT: dict[str, str] = {
    "disponible": "free",
    "ofreciendo": "busy-tentative",
    "sin_candidatos": "free",
    "recuperado": "busy",
    "expirado": "busy-unavailable",
}

# Respuesta de la oferta -> (Task.status, businessStatus.coding.code)
OFERTA_TASK: dict[str, tuple[str, str]] = {
    "pendiente": ("requested", "pendiente"),
    "acepta": ("completed", "acepta"),
    "rechaza": ("rejected", "rechaza"),
    "no_contesta": ("failed", "no_contesta"),
    "expirada": ("cancelled", "expirada"),
}

OFERTA_DISPLAY: dict[str, str] = {
    "pendiente": "Pendiente",
    "acepta": "Acepta",
    "rechaza": "Rechaza",
    "no_contesta": "No contesta",
    "expirada": "Expirada",
}

# Estado de la entrada de lista de espera -> ServiceRequest.status
LISTA_ESPERA_SERVICEREQUEST: dict[str, str] = {"activa": "active", "asignada": "completed"}

# Prioridad clínica -> ServiceRequest.priority (el valor exacto va en EXT_PRIORIDAD_CLINICA)
PRIORIDAD_FHIR: dict[str, str] = {"Alta": "urgent", "Media": "routine", "Baja": "routine"}

MOTIVO_CANCELACION_DISPLAY: dict[str, str] = {
    "paciente_avisa": "El paciente avisa",
    "enfermedad": "Enfermedad",
    "trabajo": "Trabajo",
    "transporte": "Transporte",
    "otro": "Otro",
    "sin_informacion": "Sin información",
}

# Acción de auditoría interna -> (AuditEvent.action, código de restful-interaction)
ACCION_AUDITORIA: dict[str, str] = {"C": "C", "R": "R", "U": "U", "D": "D", "E": "E"}
INTERACCION_DISPLAY: dict[str, str] = {
    "read": "read",
    "search-type": "search-type",
    "create": "create",
    "update": "update",
    "operation": "operation",
}


def _invertir(tabla: dict[str, tuple[str, str]]) -> dict[str, str]:
    inv: dict[str, str] = {}
    for interno, (fhir, _) in tabla.items():
        if fhir in inv:
            raise ValueError(f"Mapeo no inyectivo para {fhir}")
        inv[fhir] = interno
    return inv


CITA_DESDE_FHIR: dict[str, str] = _invertir(ESTADO_CITA)
OFERTA_DESDE_FHIR: dict[str, str] = _invertir(OFERTA_TASK)
