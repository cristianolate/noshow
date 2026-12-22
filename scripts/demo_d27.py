"""Recorre el guion de demo D27 contra la API real (solo stdlib).

Uso: python scripts/demo_d27.py [URL_BASE]   (por defecto http://localhost:$NOSHOW_API_PORT o 8000/api)
Requiere BD importada (`tareas.py import`) y la API levantada. Modifica la BD de desarrollo.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else f"http://localhost:{os.environ.get('NOSHOW_API_PORT', '8000')}/api").rstrip("/")
usuario = {"id": None}
fallas = []


def llamar(metodo, ruta, cuerpo=None):
    h = {"Content-Type": "application/json"}
    if usuario["id"]:
        h["X-Usuario-Id"] = str(usuario["id"])
    req = urllib.request.Request(
        BASE + ruta, method=metodo, headers=h,
        data=json.dumps(cuerpo).encode() if cuerpo is not None else None,
    )
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read() or "null")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or "null")


def chequear(paso, condicion, detalle=""):
    print(f"[{'OK' if condicion else 'FALLA'}] {paso} {detalle}")
    if not condicion:
        fallas.append(paso)


def cita_en(agenda, cita_id):
    for g in agenda["grupos"]:
        for c in g["citas"]:
            if c["cita_id"] == cita_id:
                return c
    return None


def main():
    _, usuarios = llamar("GET", "/usuarios")
    por_nombre = {u["nombre"]: u for u in usuarios}
    usuario["id"] = por_nombre["Carolina Muñoz"]["usuario_id"]
    s, _ = llamar("PUT", "/sistema/reloj", {"ahora": "2026-12-16T12:00:00-03:00"})
    chequear("1-2 Carolina y reloj 16-12 12:00", s == 200)
    s, ag = llamar("GET", "/agenda?fecha=2026-12-17")
    chequear("2 agenda 17-12 visible", s == 200 and cita_en(ag, "CIT-0068") is not None)
    s, t = llamar("POST", "/citas/CIT-0068/transiciones",
                  {"estado_destino": "cancelada", "motivo_cancelacion": "paciente_avisa"})
    chequear("3 cancelar CIT-0068 libera cupo", s == 200 and t["cupo_liberado"], f"cupo={t.get('cupo')}")
    cupo_id = t["cupo"]["cupo_id"]
    s, c = llamar("GET", f"/cupos/{cupo_id}/candidatos")
    chequear("4 candidatos con motivo", s == 200 and len(c["candidatos"]) > 0)
    s, o = llamar("POST", f"/cupos/{cupo_id}/ofertas", {})
    pac1 = o["oferta"]["paciente_id"] if s == 201 else None
    chequear("5a oferta a PAC-022", pac1 == "PAC-022", f"(primero={pac1})")
    s, r = llamar("POST", f"/ofertas/{o['oferta']['oferta_id']}/respuesta", {"respuesta": "rechaza"})
    sig = r.get("siguiente_oferta") or {}
    chequear("5b PAC-022 rechaza y pasa a PAC-014", s == 200 and sig.get("paciente_id") == "PAC-014")
    s, r = llamar("POST", f"/ofertas/{sig['oferta_id']}/respuesta", {"respuesta": "acepta"})
    rec = r.get("cita_creada") or {}
    chequear("5c PAC-014 acepta y se crea REC", s == 200 and rec.get("origen") == "recuperada", rec.get("cita_id", ""))
    s, ag = llamar("GET", "/agenda?fecha=2026-12-17")
    chequear("5d REC visible en agenda", cita_en(ag, rec.get("cita_id")) is not None)
    llamar("PUT", "/sistema/reloj", {"ahora": "2026-12-17T09:31:00-03:00"})
    s, t = llamar("POST", "/citas/CIT-0069/transiciones",
                  {"estado_destino": "cancelada", "motivo_cancelacion": "paciente_avisa"})
    chequear("6 CIT-0069 a <60 min no libera", s == 200 and not t["cupo_liberado"], t.get("motivo_no_liberado", ""))
    llamar("PUT", "/sistema/reloj", {"ahora": "2026-12-16T08:00:00-03:00"})
    s, ag = llamar("GET", "/agenda?fecha=2026-12-16")
    atendida = next((c["cita_id"] for g in ag["grupos"] for c in g["citas"] if c["estado"] == "atendida"), None)
    if atendida:
        s, e = llamar("POST", f"/citas/{atendida}/transiciones", {"estado_destino": "no_asistio"})
        chequear("7 atendida -> no_asistio = 409", s == 409 and e["error"]["codigo"] == "TRANSICION_INVALIDA", atendida)
    else:
        chequear("7 hay una cita atendida", False)
    s, ag = llamar("GET", "/agenda?fecha=2026-12-16")
    c49 = cita_en(ag, "CIT-0049") or {}
    chequear("8 CIT-0049 (PAC-052) en riesgo", c49.get("paciente", {}).get("paciente_id") == "PAC-052"
             and c49["riesgo_inasistencia"]["en_riesgo"])
    s, rc = llamar("GET", "/recordatorios?fecha=2026-12-17")
    chequear("9 recordatorios 17-12", s == 200 and len(rc) > 0, f"({len(rc)} citas)")
    usuario["id"] = por_nombre["Patricia Rojas"]["usuario_id"]
    s, p = llamar("GET", "/panel/resumen?desde=2026-12-14&hasta=2026-12-18")
    chequear("10 Patricia ve el panel", s == 200 and "cancelaciones_sin_registro" in p["kpis"])
    s, a = llamar("GET", "/auditoria")
    chequear("10 Patricia ve la auditoría", s == 200)
    llamar("POST", "/sistema/reloj/reiniciar")
    print("\nResultado:", "TODO OK" if not fallas else f"FALLAS: {fallas}")
    sys.exit(1 if fallas else 0)


main()
