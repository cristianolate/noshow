"""Contrato frontend↔backend (D62): `modelos.ts` contra `app.openapi()`.

Las respuestas del backend se devuelven como `dict` (sin `response_model`), por lo que OpenAPI solo
describe los cuerpos de entrada; esos se comparan campo a campo y por opcionalidad. Además se
verifica que todo código de error que emite el backend exista en `CodigoError` (D89).
"""

from __future__ import annotations

import re
from pathlib import Path

from app.main import app

MODELOS = Path(__file__).resolve().parents[3] / "frontend/src/app/core/modelos.ts"
APP = Path(__file__).resolve().parents[2] / "app"

# interfaz TypeScript -> esquema de OpenAPI
TABLA = {
    "RelojEntrada": "CambioReloj",
    "TransicionEntrada": "Transicion",
    "OfrecerEntrada": "NuevaOferta",
    "ResponderOfertaEntrada": "RespuestaOferta",
    "RecordatorioEntrada": "NuevoRecordatorio",
}


def campos_interfaz(texto: str, nombre: str) -> dict[str, bool]:
    """Devuelve {campo: obligatorio} de `export interface <nombre> { ... }`."""
    m = re.search(rf"export interface {nombre}\b[^{{]*\{{(.*?)\n\}}", texto, re.S)
    assert m, f"No se encontró la interfaz {nombre} en modelos.ts"
    campos = {}
    for c in re.finditer(r"^\s{2}(\w+)(\??):", m.group(1), re.M):
        campos[c.group(1)] = c.group(2) == ""
    return campos


def campos_esquema(esquema: dict) -> dict[str, bool]:
    req = set(esquema.get("required", []))
    return {k: k in req for k in esquema.get("properties", {})}


def diferencias(ts: dict[str, bool], api: dict[str, bool]) -> list[str]:
    out = []
    for c in sorted(set(ts) - set(api)):
        out.append(f"campo '{c}' solo en modelos.ts")
    for c in sorted(set(api) - set(ts)):
        out.append(f"campo '{c}' solo en la API")
    for c in sorted(set(ts) & set(api)):
        if ts[c] != api[c]:
            out.append(f"campo '{c}': opcionalidad distinta (ts obligatorio={ts[c]}, api={api[c]})")
    return out


def test_interfaces_de_entrada_coinciden_con_openapi():
    texto = MODELOS.read_text(encoding="utf-8")
    esquemas = app.openapi()["components"]["schemas"]
    problemas = []
    for interfaz, esquema in TABLA.items():
        assert esquema in esquemas, f"Falta el esquema {esquema} en OpenAPI"
        for d in diferencias(campos_interfaz(texto, interfaz), campos_esquema(esquemas[esquema])):
            problemas.append(f"{interfaz} <-> {esquema}: {d}")
    assert not problemas, "\n".join(problemas)


def test_deteccion_nombra_el_campo_que_falta():
    ts = {"a": True, "nuevo_campo": True}
    api = {"a": True, "otro": False}
    d = " | ".join(diferencias(ts, api))
    assert "nuevo_campo" in d and "otro" in d
    assert "opcionalidad" in " ".join(diferencias({"a": True}, {"a": False}))


def test_codigos_de_error_del_backend_existen_en_el_frontend():
    texto = MODELOS.read_text(encoding="utf-8")
    m = re.search(r"export type CodigoError =(.*?);", texto, re.S)
    assert m
    front = set(re.findall(r"'([A-Z_]+)'", m.group(1)))
    back = set()
    for py in APP.rglob("*.py"):
        back |= set(re.findall(r"ErrorNegocio\(\s*\"([A-Z_]+)\"", py.read_text(encoding="utf-8")))
    faltan = sorted(back - front)
    assert not faltan, f"Códigos del backend ausentes en CodigoError: {faltan}"
