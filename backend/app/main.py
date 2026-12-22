"""Crea la aplicación FastAPI, registra routers y manejadores de error."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    rutas_agenda,
    rutas_auditoria,
    rutas_cupos,
    rutas_fhir,
    rutas_panel,
    rutas_sistema,
)
from app.config import get_settings
from app.db import SessionLocal, get_db
from app.errores import registrar_manejadores
from app.limite_tasa import LimiteTasa
from app.middleware_auditoria import MiddlewareAuditoria
from app.reloj import get_reloj, leer_offset


@asynccontextmanager
async def _ciclo_vida(app: FastAPI) -> AsyncIterator[None]:
    """Restaura el offset del reloj simulado persistido en `configuracion` (§9)."""
    if get_db not in app.dependency_overrides:
        try:
            with SessionLocal() as db:
                offset = leer_offset(db)
            if offset is not None:
                get_reloj().offset = offset
        except Exception:  # BD no disponible al arrancar: /api/salud lo informará
            pass
    yield


def crear_app() -> FastAPI:
    s = get_settings()
    app = FastAPI(
        title="noshow", docs_url="/api/docs", openapi_url="/api/openapi.json", lifespan=_ciclo_vida
    )
    app.add_middleware(
        CORSMiddleware, allow_origins=s.cors_lista, allow_methods=["*"], allow_headers=["*"]
    )
    app.add_middleware(MiddlewareAuditoria)
    app.add_middleware(LimiteTasa, maximo=s.rate_limit_por_min)  # D121 (capa más externa)
    registrar_manejadores(app)
    app.include_router(rutas_sistema.router)
    app.include_router(rutas_agenda.router)
    app.include_router(rutas_cupos.router)
    app.include_router(rutas_panel.router)
    app.include_router(rutas_auditoria.router)
    app.include_router(rutas_fhir.router)
    return app


app = crear_app()
