"""GET /api/agenda (§10.4)."""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import event

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}  # secretaria, CEN-01
H3 = {"X-Usuario-Id": "3"}  # jefa


def t(h: int, m: int = 0, dia: int = 16) -> datetime:
    return datetime(2026, 12, dia, h, m, tzinfo=Z)


def test_agenda_todos_los_estados_orden_y_agrupacion(cliente, crear_cita, reloj_fijo):
    reloj_fijo(t(9, 12))
    crear_cita(t(11), estado="atendida", cita_id="CIT-B", profesional_id="PRO-2", box="B2")
    crear_cita(t(10), estado="cancelada", cita_id="CIT-C", profesional_id="PRO-1", box="B1")
    crear_cita(t(10), estado="no_asistio", cita_id="CIT-A", profesional_id="PRO-2", box="B2")
    crear_cita(t(8), estado="agendada", cita_id="CIT-Z", profesional_id="PRO-1", box="B1")
    crear_cita(t(8), dia=17) if False else crear_cita(t(8, dia=17), cita_id="CIT-OTRO")
    r = cliente.get("/api/agenda", headers=H1)
    assert r.status_code == 200
    j = r.json()
    assert j["fecha"] == "2026-12-16" and j["centro_id"] == "CEN-01"
    assert j["agrupado_por"] == "profesional"
    assert j["resumen"]["total"] == 4
    assert j["resumen"]["por_estado"]["cancelada"] == 1
    assert [g["clave"] for g in j["grupos"]] == ["PRO-1", "PRO-2"]
    assert [c["cita_id"] for c in j["grupos"][0]["citas"]] == ["CIT-Z", "CIT-C"]
    assert [c["cita_id"] for c in j["grupos"][1]["citas"]] == ["CIT-A", "CIT-B"]
    c = j["grupos"][0]["citas"][0]
    assert c["acciones_permitidas"] == ["cancelada", "confirmada", "no_asistio"]
    assert c["cupo"] is None and c["especialidad"]["glosa"]
    por_box = cliente.get("/api/agenda?agrupar_por=box", headers=H1).json()
    assert [g["clave"] for g in por_box["grupos"]] == ["B1", "B2"]


def test_agenda_fecha_y_centro_explicitos_jefa(cliente, crear_cita, reloj_fijo):
    reloj_fijo(t(9))
    crear_cita(t(10), centro_id="CEN-02", cita_id="CIT-C2", profesional_id="PRO-9")
    r = cliente.get("/api/agenda?fecha=2026-12-16&centro_id=CEN-02", headers=H3)
    assert r.json()["resumen"]["total"] == 1
    # La jefa (centro NULL) usa el primer centro por defecto
    assert cliente.get("/api/agenda", headers=H3).json()["centro_id"] == "CEN-01"
    assert cliente.get("/api/agenda?agrupar_por=otro", headers=H1).status_code == 422


def test_agenda_maximo_5_consultas(cliente, db, crear_cita, crear_historial, reloj_fijo):
    reloj_fijo(t(9, 12))
    for i in range(12):
        crear_cita(t(8 + i % 4, 30 * (i % 2)), box=f"B{i}", profesional_id=f"PRO-{i % 3}")
    crear_historial("PAC-X", date(2026, 11, 1))
    conteo = []
    conn = db.get_bind()

    def contar(_c, _cur, statement, *_a):
        propio = statement.startswith(("SAVEPOINT", "RELEASE")) or "evento_auditoria" in statement
        if not propio:  # artefactos del fixture y de la auditoría
            conteo.append(statement)

    event.listen(conn, "before_cursor_execute", contar)
    try:
        r = cliente.get("/api/agenda", headers=H1)
    finally:
        event.remove(conn, "before_cursor_execute", contar)
    assert r.status_code == 200 and r.json()["resumen"]["total"] == 12
    assert len(conteo) <= 5, "\n".join(s[:90] for s in conteo)


def test_agenda_expira_cupos_vencidos(cliente, db, crear_cita, reloj_fijo):
    from app.modelos import Cupo

    reloj_fijo(t(9))
    cita = crear_cita(t(8), estado="cancelada")
    db.add(
        Cupo(
            cita_origen_id=cita.cita_id,
            centro_id="CEN-01",
            profesional_id=cita.profesional_id,
            box=cita.box,
            especialidad_codigo=cita.especialidad_codigo,
            fecha_hora=cita.fecha_hora,
            fecha_hora_fin=cita.fecha_hora_fin,
            duracion_min=30,
            estado="disponible",
            liberado_en=t(7),
        )
    )
    db.flush()
    j = cliente.get("/api/agenda", headers=H1).json()
    assert j["grupos"][0]["citas"][0]["cupo"]["estado"] == "expirado"
    assert j["resumen"]["cupos_abiertos"] == 0


def test_agenda_requiere_usuario(cliente):
    assert cliente.get("/api/agenda").status_code == 401
