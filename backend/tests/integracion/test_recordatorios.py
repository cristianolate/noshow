"""§13: recordatorios priorizados (GET/POST /api/recordatorios) y riesgo (§10.11)."""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import event

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}  # secretaria
H3 = {"X-Usuario-Id": "3"}  # jefa
AHORA = datetime(2026, 12, 16, 9, 0, tzinfo=Z)


def _dia17(hora: int, minuto: int = 0) -> datetime:
    return datetime(2026, 12, 17, hora, minuto, tzinfo=Z)


def _armar(crear_cita, crear_historial):
    """Cuatro agendadas el 17-12 y una confirmada (excluida)."""
    crear_historial("PAC-R1", date(2026, 11, 1))
    crear_historial("PAC-R1", date(2026, 11, 20))  # 2 inasistencias -> en riesgo
    crear_historial("PAC-R2", date(2026, 12, 1))  # 1 inasistencia
    crear_historial("PAC-R4", date(2026, 10, 1))
    crear_historial("PAC-R4", date(2026, 10, 2))  # en riesgo, 2 inasistencias
    crear_historial("PAC-R4", date(2026, 10, 3))  # 3 -> primero
    crear_cita(_dia17(11), cita_id="C-R1", paciente_id="PAC-R1", box="B1")
    crear_cita(_dia17(9), cita_id="C-R2", paciente_id="PAC-R2", box="B2")
    crear_cita(_dia17(8), cita_id="C-R3", paciente_id="PAC-R3", box="B3")
    crear_cita(_dia17(15), cita_id="C-R4", paciente_id="PAC-R4", box="B4")
    crear_cita(_dia17(8), cita_id="C-RX", paciente_id="PAC-RX", box="B5", estado="confirmada")
    crear_cita(_dia17(8), cita_id="C-OTRO", paciente_id="PAC-RO", box="B6", centro_id="CEN-02")


def test_orden_fecha_por_defecto_y_motivos(cliente, crear_cita, crear_historial, reloj_fijo):
    reloj_fijo(AHORA)
    _armar(crear_cita, crear_historial)
    r = cliente.get("/api/recordatorios?centro_id=CEN-01", headers=H1)
    assert r.status_code == 200, r.text
    items = r.json()
    # en_riesgo DESC, inasistencias DESC, hora ASC: R4(3), R1(2), luego R3 (8h, 0) vs R2 (1)
    assert [i["cita_id"] for i in items] == ["C-R4", "C-R1", "C-R2", "C-R3"]
    assert [i["prioridad_recordatorio"] for i in items] == [1, 2, 3, 4]
    assert items[0]["motivo"] == "Riesgo de inasistencia: 3 inasistencias en 90 días"
    assert items[2]["motivo"] == "1 inasistencia en 90 días"
    assert items[3]["motivo"] == "Sin inasistencias recientes"
    assert all(i["ultimo_recordatorio"] is None for i in items)
    assert items[0]["riesgo_inasistencia"]["en_riesgo"] is True


def test_fecha_explicita_y_sin_filtro_centro(cliente, crear_cita, crear_historial, reloj_fijo):
    reloj_fijo(AHORA)
    _armar(crear_cita, crear_historial)
    ids = [
        i["cita_id"] for i in cliente.get("/api/recordatorios?fecha=2026-12-17", headers=H3).json()
    ]
    assert "C-OTRO" in ids and len(ids) == 5
    assert cliente.get("/api/recordatorios?fecha=2026-12-18", headers=H1).json() == []


def test_post_confirma_transiciona_y_ultimo_recordatorio(
    cliente, crear_cita, crear_historial, reloj_fijo
):
    reloj_fijo(AHORA)
    _armar(crear_cita, crear_historial)
    r = cliente.post(
        "/api/recordatorios",
        json={"cita_id": "C-R1", "resultado": "confirma", "observacion": "ok"},
        headers=H1,
    )
    assert r.status_code == 201, r.text
    j = r.json()
    assert j["recordatorio"]["resultado"] == "confirma" and j["cita"]["estado"] == "confirmada"
    h = cliente.get("/api/citas/C-R1/historial", headers=H1).json()
    assert [(x["estado_origen"], x["estado_destino"]) for x in h] == [("agendada", "confirmada")]
    # confirmada sale de la lista
    ids = [
        i["cita_id"] for i in cliente.get("/api/recordatorios?centro_id=CEN-01", headers=H1).json()
    ]
    assert "C-R1" not in ids


def test_post_no_contesta_deja_agendada_y_aparece_ultimo(
    cliente, crear_cita, crear_historial, reloj_fijo
):
    reloj_fijo(AHORA)
    _armar(crear_cita, crear_historial)
    r = cliente.post(
        "/api/recordatorios", json={"cita_id": "C-R2", "resultado": "no_contesta"}, headers=H1
    )
    assert r.status_code == 201 and r.json()["cita"]["estado"] == "agendada"
    items = cliente.get("/api/recordatorios?centro_id=CEN-01", headers=H1).json()
    it = next(i for i in items if i["cita_id"] == "C-R2")
    assert it["ultimo_recordatorio"]["resultado"] == "no_contesta"
    assert it["ultimo_recordatorio"]["usuario"]["usuario_id"] == 1
    assert it["ultimo_recordatorio"]["registrado_en"]


def test_post_confirma_sobre_no_agendada_registra_sin_transicionar(cliente, crear_cita, reloj_fijo):
    reloj_fijo(AHORA)
    crear_cita(_dia17(8), cita_id="C-YA", estado="confirmada")
    r = cliente.post(
        "/api/recordatorios", json={"cita_id": "C-YA", "resultado": "confirma"}, headers=H1
    )
    assert r.status_code == 201 and r.json()["cita"]["estado"] == "confirmada"
    assert cliente.get("/api/citas/C-YA/historial", headers=H1).json() == []


def test_post_validaciones_y_permisos(cliente, crear_cita, reloj_fijo):
    reloj_fijo(AHORA)
    crear_cita(_dia17(8), cita_id="C-V")
    cuerpo = {"cita_id": "C-V", "resultado": "confirma"}
    assert cliente.post("/api/recordatorios", json=cuerpo, headers=H3).status_code == 403
    assert (
        cliente.post(
            "/api/recordatorios", json={"cita_id": "NO", "resultado": "confirma"}, headers=H1
        ).status_code
        == 404
    )
    assert (
        cliente.post(
            "/api/recordatorios", json={"cita_id": "C-V", "resultado": "xx"}, headers=H1
        ).status_code
        == 422
    )


def test_riesgo_paciente(cliente, crear_historial, reloj_fijo):
    reloj_fijo(AHORA)
    crear_historial("PAC-Q", date(2026, 11, 1))
    crear_historial("PAC-Q", date(2026, 12, 1))
    j = cliente.get("/api/pacientes/PAC-Q/riesgo", headers=H1).json()
    assert j["en_riesgo"] is True and j["inasistencias_90d"] == 2
    assert j["fecha_referencia"] == "2026-12-16"
    j = cliente.get("/api/pacientes/PAC-Q/riesgo?fecha_referencia=2026-12-31", headers=H1).json()
    assert j["fecha_referencia"] == "2026-12-31"
    assert cliente.get("/api/pacientes/NOEXISTE/riesgo", headers=H1).status_code == 404


def test_recordatorios_sin_n_mas_1(cliente, db, crear_cita, crear_historial, reloj_fijo):
    reloj_fijo(AHORA)
    _armar(crear_cita, crear_historial)
    n = {"c": 0}

    def contar(*_a, **_k):
        n["c"] += 1

    event.listen(db.get_bind(), "before_cursor_execute", contar)
    try:
        cliente.get("/api/recordatorios?centro_id=CEN-01", headers=H1)
        base = n["c"]
        for k in range(10):
            crear_cita(
                _dia17(16, 0) if k == 0 else _dia17(12 + k % 3, k * 5),
                cita_id=f"C-N{k}",
                paciente_id=f"PAC-N{k}",
                box=f"BN{k}",
            )
        n["c"] = 0
        cliente.get("/api/recordatorios?centro_id=CEN-01", headers=H1)
    finally:
        event.remove(db.get_bind(), "before_cursor_execute", contar)
    assert n["c"] <= base + 1
