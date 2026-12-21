"""Carga idempotente de las semillas (catálogos N231 y usuarios) en la BD."""

from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.orm import Session

SEMILLAS = Path(__file__).resolve().parent


def _json(nombre: str):
    return json.loads((SEMILLAS / nombre).read_text(encoding="utf-8"))


def cargar_catalogos(db: Session) -> None:
    """Inserta especialidades y catálogos N231 (ON CONFLICT DO NOTHING). No hace commit."""
    cat = _json("catalogos_n231.json")
    db.execute(
        text(
            "INSERT INTO especialidad (codigo, glosa) VALUES (:codigo, :glosa) "
            "ON CONFLICT (codigo) DO NOTHING"
        ),
        [{"codigo": f["codigo"], "glosa": f["glosa"]} for f in cat["especialidad"]],
    )
    filas = []
    for tipo in ("tipo_consulta", "tipo_identificador", "region", "comuna"):
        for f in cat[tipo]:
            filas.append(
                {
                    "tipo": tipo,
                    "codigo": f["codigo"],
                    "glosa": f["glosa"],
                    "padre": f.get("region_codigo") if tipo == "comuna" else None,
                }
            )
    db.execute(
        text(
            "INSERT INTO catalogo_n231 (tipo, codigo, glosa, codigo_padre) "
            "VALUES (:tipo, :codigo, :glosa, :padre) ON CONFLICT (tipo, codigo) DO NOTHING"
        ),
        filas,
    )


def cargar_usuarios(db: Session) -> None:
    """Inserta los usuarios semilla. Los centros referidos deben existir. No hace commit."""
    for u in _json("usuarios.json"):
        db.execute(
            text(
                "INSERT INTO usuario (usuario_id, nombre, rol, centro_id) "
                "VALUES (:id, :nombre, :rol, :centro) ON CONFLICT (usuario_id) DO NOTHING"
            ),
            {
                "id": u["usuario_id"],
                "nombre": u["nombre"],
                "rol": u["rol"],
                "centro": u["centro_codigo"],
            },
        )
    db.execute(
        text(
            "SELECT setval(pg_get_serial_sequence('usuario','usuario_id'), "
            "(SELECT max(usuario_id) FROM usuario))"
        )
    )
