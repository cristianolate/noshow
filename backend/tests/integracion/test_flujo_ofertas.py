"""R5: flujo de ofertas, aceptación con revalidación y expiración (§8.5, §10.8, §10.9, D57)."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import select

from app.modelos import Cita, Cupo, HistorialEstadoCita, ListaEspera, Oferta

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}
HJEFA = {"X-Usuario-Id": "3"}
AHORA = datetime(2026, 12, 16, 9, 0, tzinfo=Z)
T0 = datetime(2026, 12, 17, 10, 0, tzinfo=Z)


@pytest.fixture
def escenario(crear_cupo, crear_entrada_lista, reloj_fijo, reiniciar_secuencia_rec):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    for i, pac in enumerate(("PAC-T0001", "PAC-T0002", "PAC-T0003")):
        crear_entrada_lista(pac, prioridad="Alta", fecha_ingreso=date(2026, 11, 1 + i))
    return cupo


def cerca(a, b):
    return abs(a - b) < timedelta(seconds=5)


def ofrecer(cliente, cupo_id, **kw):
    return cliente.post(f"/api/cupos/{cupo_id}/ofertas", json=kw or None, headers=H1)


def responder(cliente, oferta_id, respuesta, **kw):
    return cliente.post(
        f"/api/ofertas/{oferta_id}/respuesta", json={"respuesta": respuesta, **kw}, headers=H1
    )


def codigo(r):
    return r.json()["error"]["codigo"]


def test_ofrecer_crea_pendiente_y_cupo_ofreciendo(cliente, db, escenario):
    r = ofrecer(cliente, escenario.cupo_id, observacion="Llamar a las 10")
    assert r.status_code == 201
    j = r.json()
    o = j["oferta"]
    assert (o["paciente_id"], o["orden_en_cupo"], o["respuesta"]) == ("PAC-T0001", 1, "pendiente")
    assert o["prioridad"] == "Alta" and o["fecha_ingreso"] == "2026-11-01"
    assert o["ofrecida_por"]["usuario_id"] == 1 and o["respondida_por"] is None
    assert o["motivo"].startswith("Prioridad Alta; en lista de espera desde 01-11-2026")
    assert j["cupo"]["estado"] == "ofreciendo"
    assert j["cupo"]["oferta_pendiente"] == {
        "oferta_id": o["oferta_id"],
        "paciente_id": "PAC-T0001",
    }
    row = db.get(Oferta, o["oferta_id"])
    assert row.posicion_en_lista == 1 and cerca(row.ofrecida_en, AHORA)


def test_ofrecer_con_pendiente_409(cliente, escenario):
    assert ofrecer(cliente, escenario.cupo_id).status_code == 201
    r = ofrecer(cliente, escenario.cupo_id)
    assert r.status_code == 409 and codigo(r) == "OFERTA_PENDIENTE_EXISTENTE"


def test_ofrecer_sin_elegibles_200_sin_candidatos(cliente, crear_cupo, reloj_fijo):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    r = ofrecer(cliente, cupo.cupo_id)
    assert r.status_code == 200
    assert r.json()["oferta"] is None and r.json()["cupo"]["estado"] == "sin_candidatos"


def test_sin_candidatos_vuelve_a_ofrecer_si_hay_elegibles(
    cliente, crear_cupo, crear_entrada_lista, reloj_fijo
):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    assert ofrecer(cliente, cupo.cupo_id).json()["cupo"]["estado"] == "sin_candidatos"
    crear_entrada_lista("PAC-T0001")
    r = ofrecer(cliente, cupo.cupo_id)
    assert r.status_code == 201 and r.json()["cupo"]["estado"] == "ofreciendo"


@pytest.mark.parametrize("respuesta", ["rechaza", "no_contesta"])
def test_rechaza_y_no_contesta_crean_la_siguiente(cliente, escenario, respuesta):
    o1 = ofrecer(cliente, escenario.cupo_id).json()["oferta"]
    r = responder(cliente, o1["oferta_id"], respuesta, observacion="No quiere")
    assert r.status_code == 200
    j = r.json()
    assert (
        j["oferta"]["respuesta"] == respuesta and j["oferta"]["respondida_por"]["usuario_id"] == 1
    )
    assert j["oferta"]["observacion"] == "No quiere" and j["cita_creada"] is None
    sig = j["siguiente_oferta"]
    assert (sig["paciente_id"], sig["orden_en_cupo"], sig["respuesta"]) == (
        "PAC-T0002",
        2,
        "pendiente",
    )
    assert j["cupo"]["estado"] == "ofreciendo"
    assert j["cupo"]["ofertas_realizadas"] == 2


def test_ultimo_rechazo_deja_sin_candidatos(cliente, escenario):
    o = ofrecer(cliente, escenario.cupo_id).json()["oferta"]
    for _ in range(2):
        o = responder(cliente, o["oferta_id"], "rechaza").json()["siguiente_oferta"]
    j = responder(cliente, o["oferta_id"], "no_contesta").json()
    assert j["siguiente_oferta"] is None and j["cupo"]["estado"] == "sin_candidatos"
    assert j["cupo"]["oferta_pendiente"] is None


def test_acepta_crea_cita_rec_y_cierra(cliente, db, escenario):
    o = ofrecer(cliente, escenario.cupo_id).json()["oferta"]
    r = responder(cliente, o["oferta_id"], "acepta")
    assert r.status_code == 200
    j = r.json()
    assert j["oferta"]["respuesta"] == "acepta" and j["siguiente_oferta"] is None
    assert j["cupo"]["estado"] == "recuperado"
    cita = j["cita_creada"]
    assert cita["cita_id"] == "REC-000001"
    assert (cita["estado"], cita["origen"], cita["box"]) == ("confirmada", "recuperada", "BOX-1")
    assert cita["paciente"]["paciente_id"] == "PAC-T0001"
    assert cita["fecha_hora"] == T0.isoformat() or cita["fecha_hora"].startswith("2026-12-17T10:00")
    row = db.get(Cita, "REC-000001")
    assert row.cupo_origen_id == escenario.cupo_id and row.duracion_min == 30
    assert row.fecha_hora_fin == T0 + timedelta(minutes=30)
    h = db.scalars(
        select(HistorialEstadoCita).where(HistorialEstadoCita.cita_id == "REC-000001")
    ).all()
    assert [(x.estado_origen, x.estado_destino) for x in h] == [(None, "confirmada")]
    assert h[0].observacion == f"Cupo recuperado #{escenario.cupo_id}"
    le = db.scalars(select(ListaEspera).where(ListaEspera.paciente_id == "PAC-T0001")).one()
    assert le.estado == "asignada" and le.asignada_cupo_id == escenario.cupo_id
    db.refresh(escenario)
    assert escenario.estado == "recuperado" and escenario.cita_recuperada_id == "REC-000001"
    assert cerca(escenario.cerrado_en, AHORA)


def test_acepta_dos_recuperaciones_numeran_correlativo(
    cliente, crear_cupo, crear_entrada_lista, reloj_fijo, reiniciar_secuencia_rec
):
    reloj_fijo(AHORA)
    c1 = crear_cupo(T0, box="B-A")
    c2 = crear_cupo(T0 + timedelta(hours=2), box="B-B")
    crear_entrada_lista("PAC-T0001")
    crear_entrada_lista("PAC-T0002")
    o1 = ofrecer(cliente, c1.cupo_id).json()["oferta"]
    assert (
        responder(cliente, o1["oferta_id"], "acepta").json()["cita_creada"]["cita_id"]
        == "REC-000001"
    )
    o2 = ofrecer(cliente, c2.cupo_id).json()["oferta"]
    assert (
        responder(cliente, o2["oferta_id"], "acepta").json()["cita_creada"]["cita_id"]
        == "REC-000002"
    )


def test_acepta_falla_por_cita_solapada_y_oferta_sigue_pendiente(
    cliente, db, escenario, crear_cita
):
    o = ofrecer(cliente, escenario.cupo_id).json()["oferta"]
    crear_cita(T0 + timedelta(minutes=10), box="BOX-7", paciente_id="PAC-T0001")
    r = responder(cliente, o["oferta_id"], "acepta")
    assert r.status_code == 409 and codigo(r) == "PACIENTE_CON_CITA_A_ESA_HORA"
    assert db.get(Oferta, o["oferta_id"]).respuesta == "pendiente"
    # la secretaria registra «rechaza» y se pasa a la siguiente
    j = responder(cliente, o["oferta_id"], "rechaza", observacion="Tiene otra cita").json()
    assert j["siguiente_oferta"]["paciente_id"] == "PAC-T0002"


def test_acepta_falla_por_box_ocupado(cliente, db, escenario, crear_cita):
    o = ofrecer(cliente, escenario.cupo_id).json()["oferta"]
    crear_cita(T0, box="BOX-1", profesional_id="PRO-CEN-01")  # otra persona toma el box
    r = responder(cliente, o["oferta_id"], "acepta")
    assert r.status_code == 409 and codigo(r) == "BOX_OCUPADO"
    assert db.get(Oferta, o["oferta_id"]).respuesta == "pendiente"
    db.refresh(escenario)
    assert escenario.estado == "ofreciendo"


def test_acepta_falla_si_la_entrada_ya_no_esta_activa(
    cliente, db, crear_cupo, crear_entrada_lista, reloj_fijo, reiniciar_secuencia_rec
):
    """R4(1): una persona con ofertas pendientes en dos cupos no puede aceptar ambas."""
    reloj_fijo(AHORA)
    c1 = crear_cupo(T0, box="B-A")
    c2 = crear_cupo(T0 + timedelta(hours=3), box="B-B")
    crear_entrada_lista("PAC-T0001")
    o1 = ofrecer(cliente, c1.cupo_id).json()["oferta"]
    # estado heredado/concurrente: segunda oferta pendiente para la misma entrada
    db.add(
        Oferta(
            cupo_id=c2.cupo_id,
            lista_espera_id=o1["lista_espera_id"]
            if "lista_espera_id" in o1
            else db.get(Oferta, o1["oferta_id"]).lista_espera_id,
            paciente_id="PAC-T0001",
            orden_en_cupo=1,
            posicion_en_lista=1,
            prioridad="Alta",
            fecha_ingreso=date(2026, 11, 1),
            motivo="x",
            ofrecida_en=AHORA,
            ofrecida_por=1,
            respuesta="pendiente",
        )
    )
    c2.estado = "ofreciendo"
    db.commit()
    o2 = db.scalars(select(Oferta).where(Oferta.cupo_id == c2.cupo_id)).one()
    assert responder(cliente, o1["oferta_id"], "acepta").status_code == 200
    r = responder(cliente, o2.oferta_id, "acepta")
    assert r.status_code == 409 and codigo(r) == "LISTA_ESPERA_NO_ACTIVA"
    assert db.scalars(select(Cita).where(Cita.origen == "recuperada")).all().__len__() == 1


def test_responder_dos_veces_409(cliente, escenario):
    o = ofrecer(cliente, escenario.cupo_id).json()["oferta"]
    assert responder(cliente, o["oferta_id"], "rechaza").status_code == 200
    r = responder(cliente, o["oferta_id"], "acepta")
    assert r.status_code == 409 and codigo(r) == "OFERTA_YA_RESPONDIDA"


def test_responder_inexistente_404_y_respuesta_invalida_422(cliente, escenario):
    assert responder(cliente, 999999, "acepta").status_code == 404
    o = ofrecer(cliente, escenario.cupo_id).json()["oferta"]
    r = responder(cliente, o["oferta_id"], "quizas")
    assert r.status_code == 422 and codigo(r) == "VALIDACION"


def test_responder_con_cupo_vencido_expira_la_oferta(cliente, db, escenario, reloj_fijo):
    o = ofrecer(cliente, escenario.cupo_id).json()["oferta"]
    reloj_fijo(T0)  # ahora == fecha_hora: vencido
    r = responder(cliente, o["oferta_id"], "acepta")
    assert r.status_code == 409 and codigo(r) == "OFERTA_YA_RESPONDIDA"
    db.refresh(escenario)
    row = db.get(Oferta, o["oferta_id"])
    db.refresh(row)
    assert row.respuesta == "expirada" and row.respondida_por is None
    assert escenario.estado == "expirado"


def test_d57_ofrecer_vencido_expira_y_responde_cupo_vencido(
    cliente, db, crear_cupo, crear_entrada_lista, reloj_fijo
):
    reloj_fijo(T0)
    crear_entrada_lista("PAC-T0001")
    cupo = crear_cupo(T0)
    r = ofrecer(cliente, cupo.cupo_id)
    assert r.status_code == 409 and codigo(r) == "CUPO_VENCIDO"
    db.refresh(cupo)
    assert cupo.estado == "expirado" and cerca(cupo.cerrado_en, T0)
    r2 = ofrecer(cliente, cupo.cupo_id)
    assert r2.status_code == 409 and codigo(r2) == "CUPO_NO_DISPONIBLE"


def test_ofrecer_cupo_recuperado_o_expirado_no_disponible(cliente, crear_cupo, reloj_fijo):
    reloj_fijo(AHORA)
    for estado in ("recuperado", "expirado"):
        cupo = crear_cupo(T0, estado=estado, box=f"B-{estado}")
        r = ofrecer(cliente, cupo.cupo_id)
        assert r.status_code == 409 and codigo(r) == "CUPO_NO_DISPONIBLE"


def test_ofrecer_cupo_inexistente_404(cliente):
    assert ofrecer(cliente, 999999).status_code == 404


def test_listado_y_detalle_de_cupos(cliente, escenario, crear_cupo):
    otro = crear_cupo(T0 + timedelta(days=1), box="B-Z", centro_id="CEN-02")
    o1 = ofrecer(cliente, escenario.cupo_id).json()["oferta"]
    responder(cliente, o1["oferta_id"], "rechaza")
    lista = cliente.get("/api/cupos", params={"fecha": "2026-12-17"}, headers=H1).json()
    assert [c["cupo_id"] for c in lista] == [escenario.cupo_id]
    c = lista[0]
    assert c["estado"] == "ofreciendo" and c["ofertas_realizadas"] == 2
    assert c["oferta_pendiente"]["paciente_id"] == "PAC-T0002"
    assert c["especialidad"]["codigo"] == "3" and c["profesional_id"] == escenario.profesional_id
    todos = cliente.get("/api/cupos", headers=H1).json()
    assert {x["cupo_id"] for x in todos} >= {escenario.cupo_id, otro.cupo_id}
    solo = cliente.get(
        "/api/cupos", params={"centro_id": "CEN-02", "estado": "disponible"}, headers=H1
    )
    assert [x["cupo_id"] for x in solo.json()] == [otro.cupo_id]
    d = cliente.get(f"/api/cupos/{escenario.cupo_id}", headers=H1).json()
    assert [(x["orden_en_cupo"], x["paciente_id"], x["respuesta"]) for x in d["ofertas"]] == [
        (1, "PAC-T0001", "rechaza"),
        (2, "PAC-T0002", "pendiente"),
    ]
    assert d["oferta_pendiente"]["paciente_id"] == "PAC-T0002" and d["cita_recuperada"] is None


def test_listado_expira_vencidos(cliente, crear_cupo, reloj_fijo):
    reloj_fijo(T0 + timedelta(minutes=5))
    cupo = crear_cupo(T0)
    lista = cliente.get("/api/cupos", headers=H1).json()
    assert [(c["cupo_id"], c["estado"]) for c in lista if c["cupo_id"] == cupo.cupo_id] == [
        (cupo.cupo_id, "expirado")
    ]


def test_jefa_no_puede_ofrecer_ni_responder(cliente, escenario):
    r = cliente.post(f"/api/cupos/{escenario.cupo_id}/ofertas", headers=HJEFA)
    assert r.status_code == 403
    r = cliente.post("/api/ofertas/1/respuesta", json={"respuesta": "acepta"}, headers=HJEFA)
    assert r.status_code == 403
    assert cliente.get(f"/api/cupos/{escenario.cupo_id}", headers=HJEFA).status_code == 200


def test_cupo_recuperado_muestra_cita_recuperada(cliente, escenario):
    o = ofrecer(cliente, escenario.cupo_id).json()["oferta"]
    responder(cliente, o["oferta_id"], "acepta")
    d = cliente.get(f"/api/cupos/{escenario.cupo_id}", headers=H1).json()
    assert d["estado"] == "recuperado" and d["cita_recuperada"]["cita_id"] == "REC-000001"


def test_cupo_modelo_ok(db, escenario):
    assert db.get(Cupo, escenario.cupo_id).estado == "disponible"
