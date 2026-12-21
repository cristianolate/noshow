"""Configuración (pydantic-settings). Lee el `.env` de la raíz del repositorio."""

from __future__ import annotations

from datetime import datetime
from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

RAIZ = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=RAIZ / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    database_url: str = "postgresql+psycopg://noshow:noshow_dev@localhost:5432/noshow"
    database_url_test: str = "postgresql+psycopg://noshow:noshow_dev@localhost:5432/noshow_test"
    clock_mode: str = "simulado"
    # D26/D64: 12:00 como hora de referencia (H1)
    reloj_inicial: datetime = datetime.fromisoformat("2026-12-16T12:00:00-03:00")
    zona_horaria: str = "America/Santiago"
    data_dir: str = "../data"
    cors_origins: str = "http://localhost:8100,http://localhost:4200"
    log_level: str = "INFO"

    @field_validator("clock_mode")
    @classmethod
    def _modo(cls, v: str) -> str:
        if v not in ("simulado", "real"):
            raise ValueError("CLOCK_MODE debe ser 'simulado' o 'real'")
        return v

    @property
    def cors_lista(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
