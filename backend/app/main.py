"""Crea la aplicación FastAPI, registra routers y manejadores de error."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import rutas_sistema
from app.config import get_settings
from app.errores import registrar_manejadores


def crear_app() -> FastAPI:
    s = get_settings()
    app = FastAPI(title="noshow", docs_url="/api/docs", openapi_url="/api/openapi.json")
    app.add_middleware(
        CORSMiddleware, allow_origins=s.cors_lista, allow_methods=["*"], allow_headers=["*"]
    )
    registrar_manejadores(app)
    app.include_router(rutas_sistema.router)
    return app


app = crear_app()
