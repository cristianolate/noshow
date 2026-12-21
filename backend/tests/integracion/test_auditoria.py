"""Middleware de auditoría y GET /api/auditoria (§10.12, §22.7)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import select

from app.modelos import EventoAuditoria

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}
H3 = {"X-Usuario-Id": "3"}
HOY = datetime(2026, 12, 16, 9, 0, tzinfo=Z)


def eventos(db):
    return list(db.scalars(select(EventoAuditoria).order_by(EventoAuditoria.id)))


def test_un_evento_por_request_y_exclusiones(cliente, db, reloj_fijo):
    reloj_fijo(HOY)
    antes = len(eventos(db))
    for url in ("/api/salud", "/api/sistema/reloj", "/api/usuarios", "/api/catalogos"):
        cliente.get(url, headers=H1)
    assert len(eventos(db)) == antes
    cliente.get("/api/agenda?fecha=2026-12-16", headers=H1)
    ev = eventos(db)
    assert len(ev) == antes + 1
    e = ev[-1]
    assert (e.accion, e.interaccion, e.resultado, e.http_status) == ("R", "search-type", 0, 200)
    assert e.usuario_id == 1 and e.ruta == "/api/agenda"


def test_ca4_rechazada_resultado_4_accion_u(cliente, db, crear_cita, reloj_fijo):
    reloj_fijo(HOY)
    crear_cita(HOY + timedelta(hours=1), cita_id="CIT-A1", estado="agendada")
    r = cliente.post(
        "/api/citas/CIT-A1/transiciones", json={"estado_destino": "atendida"}, headers=H1
    )
    assert r.status_code >= 400
    e = eventos(db)[-1]
    assert (e.accion, e.interaccion, e.resultado) == ("U", "update", 4)
    assert e.ruta == "/api/citas/{cita_id}/transiciones"
    assert {"tipo": "Appointment", "id": "CIT-A1"} in e.entidades


def test_agenda_lista_patients_y_ruta_sin_query(cliente, db, crear_cita, reloj_fijo):
    reloj_fijo(HOY)
    c = crear_cita(HOY + timedelta(hours=1), paciente_id="PAC-AUD1")
    cliente.get(f"/api/agenda?fecha=2026-12-16&centro_id={c.centro_id}", headers=H1)
    e = eventos(db)[-1]
    assert {"tipo": "Patient", "id": "PAC-AUD1"} in e.entidades
    assert "?" not in e.ruta and "centro_id" not in e.ruta


def test_registrado_en_es_hora_real_con_reloj_simulado(cliente, db, reloj_fijo):
    reloj_fijo(HOY)
    cliente.get("/api/agenda?fecha=2026-12-16", headers=H1)
    e = eventos(db)[-1]
    assert abs(datetime.now(UTC) - e.registrado_en) < timedelta(minutes=1)
    assert e.momento_sistema.astimezone(Z).date() == HOY.date()


def test_evento_sobrevive_al_rollback_del_caso_de_uso(cliente, db, reloj_fijo):
    reloj_fijo(HOY)
    r = cliente.post(
        "/api/citas/NO-EXISTE/transiciones", json={"estado_destino": "confirmada"}, headers=H1
    )
    assert r.status_code == 404
    assert eventos(db)[-1].resultado == 4


def test_auditoria_secretaria_403_y_jefa_filtros(cliente, db, crear_cita, reloj_fijo):
    reloj_fijo(HOY)
    assert cliente.get("/api/auditoria", headers=H1).status_code == 403
    crear_cita(HOY + timedelta(hours=1), paciente_id="PAC-AUD2")
    cliente.get("/api/agenda?fecha=2026-12-16&centro_id=CEN-01", headers=H1)
    cliente.get("/api/citas/NO-EXISTE", headers=H1)
    r = cliente.get("/api/auditoria?pagina=1&tamano=2", headers=H3)
    j = r.json()
    assert r.status_code == 200 and j["tamano"] == 2 and len(j["items"]) == 2 and j["total"] >= 3
    regs = [i["registrado_en"] for i in j["items"]]
    assert regs == sorted(regs, reverse=True)
    f = cliente.get("/api/auditoria?paciente_id=PAC-AUD2", headers=H3).json()
    assert f["total"] >= 1
    assert all({"tipo": "Patient", "id": "PAC-AUD2"} in i["entidades"] for i in f["items"])
    u = cliente.get("/api/auditoria?usuario_id=1&accion=R", headers=H3).json()
    assert u["total"] >= 2 and all(i["accion"] == "R" for i in u["items"])
    assert cliente.get("/api/auditoria?accion=X", headers=H3).status_code == 422
