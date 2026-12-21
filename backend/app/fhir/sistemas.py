"""URIs de sistemas, CodeSystems y extensiones FHIR (§22.4.1). El dominio es ficticio."""

from __future__ import annotations

_BASE = "https://noshow.example.cl/fhir"

SID_CITA = f"{_BASE}/sid/cita"
SID_PACIENTE = f"{_BASE}/sid/paciente"
SID_PROFESIONAL = f"{_BASE}/sid/profesional"
SID_BOX = f"{_BASE}/sid/box"
SID_CENTRO = f"{_BASE}/sid/centro"
SID_DEIS = f"{_BASE}/sid/deis"
SID_LISTA_ESPERA = f"{_BASE}/sid/lista-espera"
SID_OFERTA = f"{_BASE}/sid/oferta"

CS_NT231_ESPECIALIDAD = f"{_BASE}/CodeSystem/nt231-especialidad"
CS_NT231_TIPO_CONSULTA = f"{_BASE}/CodeSystem/nt231-tipo-consulta"
CS_NT231_TIPO_IDENTIFICADOR = f"{_BASE}/CodeSystem/nt231-tipo-identificador"
CS_NT231_REGION = f"{_BASE}/CodeSystem/nt231-region"
CS_NT231_COMUNA = f"{_BASE}/CodeSystem/nt231-comuna"
CS_ESTADO_CITA = f"{_BASE}/CodeSystem/estado-cita"
CS_ESTADO_OFERTA = f"{_BASE}/CodeSystem/estado-oferta"
CS_MOTIVO_CANCELACION = f"{_BASE}/CodeSystem/motivo-cancelacion"
CS_PRIORIDAD_CLINICA = f"{_BASE}/CodeSystem/prioridad-clinica"  # D85 (no está en la tabla 22.4.1)

EXT_PRIORIDAD_CLINICA = f"{_BASE}/StructureDefinition/prioridad-clinica-lista-espera"
EXT_ESTADO_CITA = f"{_BASE}/StructureDefinition/estado-cita-interno"
EXT_RIESGO = f"{_BASE}/StructureDefinition/riesgo-inasistencia"

# Sistemas HL7 estándar
CS_ORGANIZATION_TYPE = "http://terminology.hl7.org/CodeSystem/organization-type"
CS_LOCATION_PHYSICAL_TYPE = "http://terminology.hl7.org/CodeSystem/location-physical-type"
CS_AUDIT_EVENT_TYPE = "http://terminology.hl7.org/CodeSystem/audit-event-type"
CS_RESTFUL_INTERACTION = "http://hl7.org/fhir/restful-interaction"
