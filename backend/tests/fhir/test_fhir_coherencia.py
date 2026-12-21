"""Coherencia entre la API propia y la fachada FHIR tras CA2 + aceptación (D56, §14.4)."""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

H1 = {"X-Usuario-Id": "1"}
HJEFA = {"X-Usuario-Id": "3"}
Z = ZoneInfo("America/Santiago")


def _fhir(cliente, ruta, headers=H1):
    r = cliente.get(f"/api/fhir{ruta}", headers=headers)
    assert r.status_code == 200, r.text
    return r.json()


def test_slot_busy_dos_task_y_appointment_con_slot_y_basedon(
    cliente, crear_cupo, crear_entrada_lista, crear_historial, crear_cita, reloj_fijo
):
    reloj_fijo(datetime(2026, 12, 16, 8, tzinfo=Z))
    cupo = crear_cupo(datetime(2026, 12, 16, 10, tzinfo=Z))
    crear_entrada_lista("PAC-014", prioridad="Alta", fecha_ingreso=date(2026, 12, 1))
    crear_entrada_lista("PAC-022", prioridad="Alta", fecha_ingreso=date(2026, 11, 28))
    crear_entrada_lista("PAC-031", prioridad="Media", fecha_ingreso=date(2026, 11, 20))
    o1 = cliente.post(f"/api/cupos/{cupo.cupo_id}/ofertas", headers=H1).json()["oferta"]
    assert o1["paciente_id"] == "PAC-022"
    r = cliente.post(
        f"/api/ofertas/{o1['oferta_id']}/respuesta", json={"respuesta": "rechaza"}, headers=H1
    ).json()
    o2 = r["siguiente_oferta"]
    acept = cliente.post(
        f"/api/ofertas/{o2['oferta_id']}/respuesta", json={"respuesta": "acepta"}, headers=H1
    ).json()
    cita_id = acept["cita_creada"]["cita_id"]

    slot = _fhir(cliente, f"/Slot/{cupo.cupo_id}")
    assert slot["status"] == "busy"

    tareas = _fhir(cliente, f"/Task?focus=Slot/{cupo.cupo_id}")
    assert tareas["total"] == 2
    estados = {t["resource"]["for"]["reference"]: t["resource"] for t in tareas["entry"]}
    assert estados["Patient/PAC-022"]["status"] == "rejected"
    assert estados["Patient/PAC-014"]["status"] == "completed"
    for t in estados.values():
        assert t["focus"] == {"reference": f"Slot/{cupo.cupo_id}"}
        assert t["intent"] == "proposal" and t["requester"]["display"]
    assert estados["Patient/PAC-014"]["businessStatus"]["coding"][0]["code"] == "acepta"
    assert _fhir(cliente, "/Task?status=rejected")["total"] == 1

    cita = _fhir(cliente, f"/Appointment/{cita_id}")
    assert cita["slot"] == [{"reference": f"Slot/{cupo.cupo_id}"}]
    sr = cita["basedOn"][0]["reference"]
    assert sr.startswith("ServiceRequest/")
    solicitud = _fhir(cliente, f"/{sr}")
    assert solicitud["status"] == "completed"
    assert solicitud["subject"] == {"reference": "Patient/PAC-014"}
    assert cita["status"] == "booked"


def test_appointment_de_pac052_coincide_con_agenda(
    cliente, crear_cita, crear_historial, reloj_fijo
):
    reloj_fijo(datetime(2026, 12, 16, 8, tzinfo=Z))
    crear_historial("PAC-052", date(2026, 10, 5))
    crear_historial("PAC-052", date(2026, 11, 20))
    crear_cita(datetime(2026, 12, 16, 10, tzinfo=Z), paciente_id="PAC-052", cita_id="CIT-C52")

    agenda = cliente.get("/api/agenda?fecha=2026-12-16&centro_id=CEN-01", headers=H1).json()
    propia = next(c for g in agenda["grupos"] for c in g["citas"] if c["cita_id"] == "CIT-C52")
    fhir = _fhir(cliente, "/Appointment?patient=PAC-052&date=2026-12-16")
    assert fhir["total"] == 1
    a = fhir["entry"][0]["resource"]

    assert a["id"] == propia["cita_id"]
    assert datetime.fromisoformat(a["start"]) == datetime.fromisoformat(propia["fecha_hora"])
    assert datetime.fromisoformat(a["end"]) == datetime.fromisoformat(propia["fecha_hora_fin"])
    assert a["minutesDuration"] == propia["duracion_min"]
    assert a["specialty"][0]["coding"][0]["code"] == propia["especialidad"]["codigo"]
    refs = {p["actor"]["reference"] for p in a["participant"]}
    assert f"Practitioner/{propia['profesional_id']}" in refs
    assert f"Location/{propia['centro_id']}-{propia['box']}" in refs
    ext = {x["url"].rsplit("/", 1)[1]: x for x in a["extension"]}
    riesgo = {x["url"]: x for x in ext["riesgo-inasistencia"]["extension"]}
    assert riesgo["en-riesgo"]["valueBoolean"] is propia["riesgo_inasistencia"]["en_riesgo"] is True
    assert riesgo["inasistencias"]["valueInteger"] == 2


def test_auditoria_fhir_refleja_la_api_propia(cliente, crear_cita, reloj_fijo):
    reloj_fijo(datetime(2026, 12, 16, 8, tzinfo=Z))
    crear_cita(datetime(2026, 12, 16, 10, tzinfo=Z), paciente_id="PAC-A1", cita_id="CIT-A1")
    cliente.get("/api/fhir/Appointment/CIT-A1", headers=H1)
    propia = cliente.get("/api/auditoria?accion=R", headers=HJEFA).json()
    fhir = _fhir(cliente, "/AuditEvent?action=R", HJEFA)
    assert fhir["total"] >= 1 and propia["total"] >= 1
    ev = fhir["entry"][0]["resource"]
    assert ev["type"]["code"] == "rest" and ev["source"]["observer"]["display"] == "noshow-api"
    assert ev["agent"][0]["requestor"] is True and ev["agent"][0]["who"]["display"]
    todos = _fhir(cliente, "/AuditEvent?entity=Patient/PAC-A1", HJEFA)
    assert todos["total"] >= 1
    assert _fhir(cliente, "/AuditEvent?agent=1&action=R", HJEFA)["total"] >= 1
