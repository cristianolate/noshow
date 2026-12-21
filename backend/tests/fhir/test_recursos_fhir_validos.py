"""Cada tipo de recurso generado valida con `fhir.resources.R4B` (§22, Pydantic v2)."""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest
from fhir.resources.R4B import get_fhir_model_class

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}
HJEFA = {"X-Usuario-Id": "3"}
AHORA = datetime(2026, 12, 16, 8, tzinfo=Z)


def validar(recurso: dict):
    modelo = get_fhir_model_class(recurso["resourceType"])
    return modelo.model_validate(recurso)


@pytest.fixture
def datos(crear_cita, crear_cupo, crear_entrada_lista, reloj_fijo, db):
    reloj_fijo(AHORA)
    crear_cita(
        datetime(2026, 12, 16, 9, tzinfo=Z),
        cita_id="CIT-V1",
        paciente_id="PAC-V1",
        estado="confirmada",
        tipo_consulta_codigo="1",
    )
    cupo = crear_cupo(datetime(2026, 12, 16, 10, tzinfo=Z), paciente_id="PAC-V2")
    crear_entrada_lista("PAC-V3", prioridad="Alta")
    return cupo


def _flujo(cliente, cupo_id):
    o = cliente.post(f"/api/cupos/{cupo_id}/ofertas", headers=H1).json()["oferta"]
    cliente.post(
        f"/api/ofertas/{o['oferta_id']}/respuesta", json={"respuesta": "acepta"}, headers=H1
    )
    return o


def test_todos_los_tipos_validan(cliente, datos):
    _flujo(cliente, datos.cupo_id)
    cliente.post(  # al menos un evento de auditoría
        "/api/citas/CIT-V1/transiciones", json={"estado_destino": "llego"}, headers=H1
    )
    vistos: set[str] = set()
    for tipo in (
        "Appointment",
        "Slot",
        "Schedule",
        "Practitioner",
        "PractitionerRole",
        "Organization",
        "Location",
        "ServiceRequest",
        "Task",
        "AuditEvent",
    ):
        r = cliente.get(f"/api/fhir/{tipo}", headers=HJEFA)
        assert r.status_code == 200, (tipo, r.text)
        validar(r.json())  # el Bundle completo
        for e in r.json()["entry"]:
            validar(e["resource"])
            vistos.add(e["resource"]["resourceType"])
    r = cliente.get("/api/fhir/Patient/PAC-V1", headers=H1)
    validar(r.json())
    vistos.add("Patient")
    r = cliente.get("/api/fhir/metadata", headers=H1)
    validar(r.json())
    assert vistos >= {
        "Appointment", "Slot", "Schedule", "Practitioner", "PractitionerRole", "Organization",
        "Location", "ServiceRequest", "Task", "AuditEvent", "Patient",
    }  # fmt: skip


def test_invariantes_de_appointment(cliente, datos, crear_cita, db):
    crear_cita(
        datetime(2026, 12, 17, 9, tzinfo=Z),
        cita_id="CIT-V9",
        estado="cancelada",
        motivo_cancelacion="enfermedad",
    )
    items = cliente.get("/api/fhir/Appointment", headers=H1).json()["entry"]
    assert items
    for e in items:
        a = e["resource"]
        assert a["status"] in {"pending", "booked", "arrived", "fulfilled", "cancelled", "noshow"}
        assert "start" in a and "end" in a and a["minutesDuration"] > 0
        if a["status"] != "cancelled":
            assert "cancelationReason" not in a  # solo con motivo y solo si está cancelada
        assert {p["actor"]["reference"].split("/")[0] for p in a["participant"]} == {
            "Patient",
            "Practitioner",
            "Location",
        }
        assert a["identifier"][0]["value"] == a["id"]
    cancelada = cliente.get("/api/fhir/Appointment/CIT-V9", headers=H1).json()
    assert cancelada["cancelationReason"]["text"] == "Enfermedad"
    assert cancelada["start"].endswith("-03:00")
    validar(cancelada)


def test_codeableconcept_con_coding_y_text(cliente, datos):
    a = cliente.get("/api/fhir/Appointment/CIT-V1", headers=H1).json()
    esp = a["specialty"][0]
    assert esp["coding"][0]["system"].endswith("nt231-especialidad")
    assert esp["coding"][0]["code"] == "3" and esp["text"] and esp["coding"][0]["display"]
    assert a["serviceType"][0]["coding"][0]["system"].endswith("nt231-tipo-consulta")
    ext = {x["url"].rsplit("/", 1)[1]: x for x in a["extension"]}
    assert ext["estado-cita-interno"]["valueCoding"]["code"] == "confirmada"
    assert ext["riesgo-inasistencia"]["extension"][0]["valueBoolean"] is False


def test_servicerequest_con_prioridad_exacta(cliente, datos, crear_entrada_lista):
    crear_entrada_lista("PAC-V4", prioridad="Baja")
    todos = cliente.get("/api/fhir/ServiceRequest", headers=H1).json()["entry"]
    por_pac = {e["resource"]["subject"]["reference"]: e["resource"] for e in todos}
    alta, baja = por_pac["Patient/PAC-V3"], por_pac["Patient/PAC-V4"]
    assert alta["priority"] == "urgent" and baja["priority"] == "routine"
    assert alta["extension"][0]["valueCoding"]["code"] == "Alta"
    assert baja["extension"][0]["valueCoding"]["code"] == "Baja"
    assert alta["authoredOn"] == date(2026, 11, 1).isoformat()
    validar(alta)
