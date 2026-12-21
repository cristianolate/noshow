"""Rutas /api/fhir: metadata, búsquedas, paginación y errores como OperationOutcome (§22.5)."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}
HJEFA = {"X-Usuario-Id": "3"}
AHORA = datetime(2026, 12, 16, 8, tzinfo=Z)
FHIR = "application/fhir+json"


@pytest.fixture
def citas(crear_cita, reloj_fijo):
    reloj_fijo(AHORA)
    for i in range(5):
        crear_cita(
            datetime(2026, 12, 16, 9 + i, tzinfo=Z),
            cita_id=f"CIT-F{i}",
            paciente_id=f"PAC-F{i}",
            box=f"BOX-{i}",
            estado="confirmada" if i % 2 else "agendada",
        )
    crear_cita(datetime(2026, 12, 18, 9, tzinfo=Z), cita_id="CIT-F9", paciente_id="PAC-F9")


def get(cliente, ruta, headers=H1, **kw):
    return cliente.get(f"/api/fhir{ruta}", headers=headers, **kw)


def test_metadata(cliente):
    r = get(cliente, "/metadata")
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/fhir+json; charset=utf-8"
    j = r.json()
    assert j["resourceType"] == "CapabilityStatement"
    assert j["fhirVersion"] == "4.0.1" and j["format"] == ["json"] and j["kind"] == "instance"
    assert j["software"]["name"] == "noshow"
    res = {x["type"]: x for x in j["rest"][0]["resource"]}
    assert set(res) >= {
        "Appointment", "Slot", "Schedule", "Patient", "Practitioner", "PractitionerRole",
        "Organization", "Location", "ServiceRequest", "Task", "AuditEvent",
    }  # fmt: skip
    assert {p["name"] for p in res["Appointment"]["searchParam"]} == {
        "date", "status", "patient", "practitioner", "location", "specialty",
    }  # fmt: skip
    assert {i["code"] for i in res["Slot"]["interaction"]} == {"read", "search-type"}


def test_bundle_searchset(cliente, citas):
    j = get(cliente, "/Appointment").json()
    assert j["resourceType"] == "Bundle" and j["type"] == "searchset"
    assert j["total"] == 6 and len(j["entry"]) == 6
    assert {x["relation"] for x in j["link"]} == {"self"}
    e = j["entry"][0]
    assert e["fullUrl"] == f"http://testserver/api/fhir/Appointment/{e['resource']['id']}"
    assert e["search"] == {"mode": "match"}


def test_paginacion_count_y_offset(cliente, citas):
    j = get(cliente, "/Appointment?_count=2&_offset=0").json()
    assert j["total"] == 6 and len(j["entry"]) == 2
    nxt = next(x["url"] for x in j["link"] if x["relation"] == "next")
    assert "_offset=2" in nxt and "_count=2" in nxt
    ids = [e["resource"]["id"] for e in j["entry"]]
    j2 = cliente.get(nxt.replace("http://testserver", ""), headers=H1).json()
    assert [e["resource"]["id"] for e in j2["entry"]] != ids
    ultimo = get(cliente, "/Appointment?_count=2&_offset=4").json()
    assert len(ultimo["entry"]) == 2 and all(x["relation"] != "next" for x in ultimo["link"])


def test_count_se_acota_a_200(cliente, citas):
    j = get(cliente, "/Appointment?_count=9999").json()
    assert j["total"] == 6
    assert get(cliente, "/Appointment?_count=0").status_code == 400
    assert get(cliente, "/Appointment?_count=abc").status_code == 400


def test_filtros_de_appointment(cliente, citas):
    assert get(cliente, "/Appointment?date=2026-12-16").json()["total"] == 5
    assert get(cliente, "/Appointment?date=ge2026-12-17").json()["total"] == 1
    assert get(cliente, "/Appointment?date=ge2026-12-16&date=le2026-12-16").json()["total"] == 5
    assert get(cliente, "/Appointment?status=booked").json()["total"] == 2
    assert get(cliente, "/Appointment?status=booked,pending").json()["total"] == 6
    assert get(cliente, "/Appointment?patient=Patient/PAC-F2").json()["total"] == 1
    assert get(cliente, "/Appointment?location=CEN-01-BOX-3").json()["total"] == 1
    assert get(cliente, "/Appointment?specialty=3").json()["total"] == 6
    assert get(cliente, "/Appointment?specialty=999").json()["total"] == 0
    assert get(cliente, "/Appointment?practitioner=PRO-CEN-01").json()["total"] == 6
    assert get(cliente, "/Appointment?status=inventado").status_code == 400
    assert get(cliente, "/Appointment?date=ayer").status_code == 400


def test_parametro_desconocido_400_not_supported(cliente, citas):
    r = get(cliente, "/Appointment?color=rojo")
    assert r.status_code == 400
    i = r.json()["issue"][0]
    assert r.json()["resourceType"] == "OperationOutcome"
    assert i["code"] == "not-supported" and i["severity"] == "error"
    assert "color" in i["diagnostics"] and "soportado" in i["diagnostics"]
    assert get(cliente, "/Appointment/CIT-F0?color=1").status_code == 400


def test_404_operation_outcome(cliente, citas):
    for ruta in ("/Appointment/NO-EXISTE", "/Slot/999999", "/Slot/abc", "/Patient/NADIE"):
        r = get(cliente, ruta)
        assert r.status_code == 404, ruta
        assert r.headers["content-type"].startswith(FHIR)
        i = r.json()["issue"][0]
        assert i["code"] == "not-found" and "No existe" in i["diagnostics"]
    assert get(cliente, "/Inventado").json()["issue"][0]["code"] == "not-found"


def test_401_y_403(cliente, citas):
    r = cliente.get("/api/fhir/Appointment")
    assert r.status_code == 401 and r.json()["issue"][0]["code"] == "security"
    r = get(cliente, "/AuditEvent", headers=H1)  # secretaria
    assert r.status_code == 403
    assert r.json()["issue"][0]["code"] == "forbidden"
    assert "rol" in r.json()["issue"][0]["diagnostics"].lower()
    assert get(cliente, "/AuditEvent/1", headers=H1).status_code == 403
    assert get(cliente, "/AuditEvent", headers=HJEFA).status_code == 200


def test_405_solo_lectura(cliente, citas):
    for metodo in ("post", "put", "delete", "patch"):
        r = getattr(cliente, metodo)("/api/fhir/Appointment", headers=H1)
        assert r.status_code == 405, metodo
        assert r.json()["issue"][0]["code"] == "not-supported"
        assert r.headers["content-type"].startswith(FHIR)
    assert cliente.post("/api/fhir/Appointment/CIT-F0", headers=H1).status_code == 405


def test_406_formato(cliente, citas):
    r = get(cliente, "/Appointment?_format=xml")
    assert r.status_code == 406 and r.json()["issue"][0]["code"] == "not-supported"
    r = cliente.get("/api/fhir/Appointment", headers={**H1, "Accept": "application/xml"})
    assert r.status_code == 406
    for ok in ("application/json", "application/fhir+json", "*/*", "application/fhir+json;q=1"):
        r = cliente.get("/api/fhir/Appointment", headers={**H1, "Accept": ok})
        assert r.status_code == 200, ok
    assert get(cliente, "/Appointment?_format=json").status_code == 200


def test_patient_por_identifier(cliente, citas):
    j = get(
        cliente, "/Patient?identifier=https://noshow.example.cl/fhir/sid/paciente|PAC-F1"
    ).json()
    assert j["total"] == 1 and j["entry"][0]["resource"]["id"] == "PAC-F1"
    assert get(cliente, "/Patient?identifier=PAC-F2").json()["total"] == 1
    assert get(cliente, "/Patient?identifier=otro.sistema|PAC-F2").json()["total"] == 0
    assert get(cliente, "/Patient").status_code == 400


def test_maestros(cliente, citas):
    org = get(cliente, "/Organization/CEN-01").json()
    ids = {i["system"].rsplit("/", 1)[1]: i["value"] for i in org["identifier"]}
    assert ids == {"centro": "CEN-01", "deis": "100001"}
    assert org["type"][0]["coding"][0]["code"] == "prov"
    box = get(cliente, "/Location/CEN-01-BOX-2").json()
    assert box["physicalType"]["coding"][0]["code"] == "ro"
    assert box["partOf"]["reference"] == "Location/CEN-01"
    assert box["identifier"][0]["value"] == "CEN-01/BOX-2"
    hijos = get(cliente, "/Location?partof=Location/CEN-01").json()
    assert hijos["total"] == 5
    assert get(cliente, "/Location?organization=CEN-02").json()["total"] == 1  # solo el centro
    sch = get(cliente, "/Schedule/CEN-01-PRO-CEN-01").json()
    assert {a["reference"] for a in sch["actor"]} == {"Practitioner/PRO-CEN-01", "Location/CEN-01"}
    assert get(cliente, "/Schedule?actor=Practitioner/PRO-CEN-01").json()["total"] == 1
    rol = get(cliente, "/PractitionerRole?practitioner=PRO-CEN-01&specialty=3").json()
    assert rol["total"] == 1
    assert get(cliente, "/Practitioner/PRO-CEN-01").json()["identifier"][0]["value"] == "PRO-CEN-01"
