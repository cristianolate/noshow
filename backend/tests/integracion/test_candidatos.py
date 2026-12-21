"""R4: elegibilidad de candidatos, excluidos con motivo y orden R3 (§8.3, §8.4, §10.7)."""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from app.dominio.lista_espera import clave_orden
from app.modelos import Oferta

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}
AHORA = datetime(2026, 12, 16, 9, 0, tzinfo=Z)
T0 = datetime(2026, 12, 17, 10, 0, tzinfo=Z)


def pedir(cliente, cupo_id, **q):
    r = cliente.get(f"/api/cupos/{cupo_id}/candidatos", params=q, headers=H1)
    assert r.status_code == 200, r.text
    return r.json()


def ids(j):
    return [c["paciente_id"] for c in j["candidatos"]]


def test_elegibles_en_orden_y_campos(cliente, crear_cupo, crear_entrada_lista, reloj_fijo):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    crear_entrada_lista("PAC-T0002", prioridad="Media", fecha_ingreso=date(2026, 11, 1))
    crear_entrada_lista("PAC-T0003", prioridad="Alta", fecha_ingreso=date(2026, 12, 1))
    crear_entrada_lista("PAC-T0001", prioridad="Alta", fecha_ingreso=date(2026, 11, 28))
    j = pedir(cliente, cupo.cupo_id)
    assert ids(j) == ["PAC-T0001", "PAC-T0003", "PAC-T0002"]
    assert j["total_elegibles"] == 3 and j["excluidos"] == []
    assert j["cupo"]["cupo_id"] == cupo.cupo_id and j["cupo"]["estado"] == "disponible"
    assert "Prioridad clínica" in j["criterio_orden"]
    c = j["candidatos"][0]
    assert (c["posicion"], c["prioridad"], c["fecha_ingreso"]) == (1, "Alta", "2026-11-28")
    assert c["dias_en_espera"] == 18
    assert c["riesgo_inasistencia"]["en_riesgo"] is False
    assert "Va antes que PAC-T0003 por prioridad" not in c["motivo"]  # misma prioridad
    assert "Misma prioridad que PAC-T0003; ingresó antes (28-11-2026 vs 01-12-2026)." in c["motivo"]


def test_limite_y_total(cliente, crear_cupo, crear_entrada_lista, reloj_fijo):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    for i in range(5):
        crear_entrada_lista(f"PAC-T10{i}", fecha_ingreso=date(2026, 11, 1 + i))
    j = pedir(cliente, cupo.cupo_id, limite=2)
    assert ids(j) == ["PAC-T100", "PAC-T101"] and j["total_elegibles"] == 5


def test_riesgo_en_candidato(cliente, crear_cupo, crear_entrada_lista, crear_historial, reloj_fijo):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    crear_entrada_lista("PAC-T0050")
    crear_historial("PAC-T0050", date(2026, 10, 5))
    crear_historial("PAC-T0050", date(2026, 11, 20))
    c = pedir(cliente, cupo.cupo_id)["candidatos"][0]
    assert c["riesgo_inasistencia"]["en_riesgo"] is True
    assert "Atención: riesgo de inasistencia (2 inasistencias en 90 días)." in c["motivo"]


def test_excluye_otra_especialidad_centro_y_no_activa(
    cliente, crear_cupo, crear_entrada_lista, reloj_fijo
):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    crear_entrada_lista("PAC-T0001")
    crear_entrada_lista("PAC-T0002", especialidad_codigo="1")
    crear_entrada_lista("PAC-T0003", centro_id="CEN-02")
    crear_entrada_lista("PAC-T0004", estado="asignada")
    j = pedir(cliente, cupo.cupo_id, incluir_excluidos=True)
    assert ids(j) == ["PAC-T0001"] and j["total_elegibles"] == 1
    assert j["excluidos"] == []  # solo se listan los que fallan 4, 5 o 6
    assert "Única persona elegible." in j["candidatos"][0]["motivo"]


def test_excluidos_4_5_6_con_motivo(
    cliente, db, crear_cupo, crear_cita, crear_entrada_lista, reloj_fijo
):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    # 4: cita solapada en otro centro y otro box
    crear_entrada_lista("PAC-T0001")
    crear_cita(
        T0 + timedelta(minutes=15),
        centro_id="CEN-02",
        box="BOX-9",
        paciente_id="PAC-T0001",
        especialidad_codigo="1",
    )
    # 5: ya ofrecido en este cupo (rechazó)
    e5 = crear_entrada_lista("PAC-T0002")
    db.add(
        Oferta(
            cupo_id=cupo.cupo_id,
            lista_espera_id=e5.lista_espera_id,
            paciente_id="PAC-T0002",
            orden_en_cupo=1,
            posicion_en_lista=1,
            prioridad="Media",
            fecha_ingreso=e5.fecha_ingreso,
            motivo="x",
            ofrecida_en=AHORA,
            ofrecida_por=1,
            respuesta="rechaza",
            respondida_en=AHORA,
            respondida_por=1,
        )
    )
    # 6: oferta pendiente en otro cupo simultáneo (mismo horario, otro box)
    e6 = crear_entrada_lista("PAC-T0003")
    otro = crear_cupo(T0, box="BOX-2", profesional_id="PRO-OTRO", estado="ofreciendo")
    db.flush()
    db.add(
        Oferta(
            cupo_id=otro.cupo_id,
            lista_espera_id=e6.lista_espera_id,
            paciente_id="PAC-T0003",
            orden_en_cupo=1,
            posicion_en_lista=1,
            prioridad="Media",
            fecha_ingreso=e6.fecha_ingreso,
            motivo="x",
            ofrecida_en=AHORA,
            ofrecida_por=1,
        )
    )
    crear_entrada_lista("PAC-T0004")
    db.flush()
    j = pedir(cliente, cupo.cupo_id, incluir_excluidos=True)
    assert ids(j) == ["PAC-T0004"] and j["total_elegibles"] == 1
    por = {e["paciente_id"]: e["motivo_exclusion"] for e in j["excluidos"]}
    assert por == {
        "PAC-T0001": "TIENE_CITA_A_ESA_HORA",
        "PAC-T0002": "YA_OFRECIDO_EN_ESTE_CUPO",
        "PAC-T0003": "OFERTA_PENDIENTE_EN_CUPO_SIMULTANEO",
    }
    # sin el parámetro no se listan
    assert pedir(cliente, cupo.cupo_id)["excluidos"] == []


def test_cita_adyacente_no_excluye(
    cliente, crear_cupo, crear_cita, crear_entrada_lista, reloj_fijo
):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    crear_entrada_lista("PAC-T0001")
    crear_entrada_lista("PAC-T0002")
    crear_cita(T0 - timedelta(minutes=30), box="BOX-8", paciente_id="PAC-T0001")  # termina a T0
    crear_cita(T0 + timedelta(minutes=30), box="BOX-8", paciente_id="PAC-T0002")  # empieza al fin
    assert sorted(ids(pedir(cliente, cupo.cupo_id))) == ["PAC-T0001", "PAC-T0002"]


def test_cita_cancelada_solapada_no_excluye(
    cliente, crear_cupo, crear_cita, crear_entrada_lista, reloj_fijo
):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    crear_entrada_lista("PAC-T0001")
    crear_cita(T0, box="BOX-8", paciente_id="PAC-T0001", estado="cancelada")
    assert ids(pedir(cliente, cupo.cupo_id)) == ["PAC-T0001"]


def test_cupo_cerrado_devuelve_vacio(cliente, crear_cupo, crear_entrada_lista, reloj_fijo):
    reloj_fijo(AHORA)
    crear_entrada_lista("PAC-T0001")
    for estado in ("recuperado", "expirado"):
        cupo = crear_cupo(T0, estado=estado, box=f"B-{estado}")
        j = pedir(cliente, cupo.cupo_id, incluir_excluidos=True)
        assert j["candidatos"] == [] and j["total_elegibles"] == 0


def test_cupo_inexistente_404(cliente):
    r = cliente.get("/api/cupos/999999/candidatos", headers=H1)
    assert r.status_code == 404 and r.json()["error"]["codigo"] == "NO_ENCONTRADO"


def test_candidatos_expira_cupo_vencido(cliente, crear_cupo, reloj_fijo):
    reloj_fijo(T0 + timedelta(minutes=1))
    cupo = crear_cupo(T0)
    j = pedir(cliente, cupo.cupo_id)
    assert j["cupo"]["estado"] == "expirado" and j["candidatos"] == []


def test_prueba_de_propiedad_orden_sql_igual_a_clave_orden(
    cliente, crear_cupo, crear_entrada_lista, reloj_fijo
):
    reloj_fijo(AHORA)
    cupo = crear_cupo(T0)
    rnd = random.Random(20261216)
    entradas = []
    for i in range(80):
        entradas.append(
            crear_entrada_lista(
                f"PAC-T{rnd.randint(2000, 2999):04d}-{i:03d}",
                prioridad=rnd.choice(["Alta", "Media", "Baja"]),
                fecha_ingreso=date(2026, 10, 1) + timedelta(days=rnd.randint(0, 20)),
            )
        )
    esperado = [e.lista_espera_id for e in sorted(entradas, key=clave_orden)]
    j = pedir(cliente, cupo.cupo_id, limite=200)
    assert [c["lista_espera_id"] for c in j["candidatos"]] == esperado
    assert j["total_elegibles"] == 80
