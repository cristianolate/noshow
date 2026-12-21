"""CapabilityStatement de la fachada (§22.5), derivado del registro de tipos."""

from __future__ import annotations

from datetime import date
from typing import Any

from app.fhir.consultas import TIPOS


def capability_statement(base: str, fecha: date) -> dict[str, Any]:
    recursos = []
    for t in TIPOS.values():
        r: dict[str, Any] = {
            "type": t.nombre,
            "interaction": [{"code": "read"}, {"code": "search-type"}],
        }
        if t.params:
            r["searchParam"] = [{"name": n, "type": tp} for n, tp in sorted(t.params.items())]
        if t.solo_jefa:
            r["documentation"] = "Solo disponible para el rol jefa."
        recursos.append(r)
    return {
        "resourceType": "CapabilityStatement",
        "status": "active",
        "date": fecha.isoformat(),
        "publisher": "noshow (datos ficticios)",
        "kind": "instance",
        "software": {"name": "noshow", "version": "0.1.0"},
        "implementation": {"description": "Fachada FHIR R4 de solo lectura de noshow", "url": base},
        "fhirVersion": "4.0.1",
        "format": ["json"],
        "rest": [
            {
                "mode": "server",
                "documentation": "Solo lectura: read, search-type y capabilities.",
                "resource": recursos,
            }
        ],
    }
