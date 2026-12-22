"""Configuración (pydantic-settings). Lee el `.env` de la raíz del repositorio."""

from __future__ import annotations

from datetime import datetime
from functools import lru_cache
from pathlib import Path

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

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
    rate_limit_por_min: int = 0  # D121: 0 = sin límite (desarrollo y pruebas)
    # D124: en producción la URL se arma por partes para codificar la contraseña (@ : / # %).
    db_user: str | None = None
    db_password: str | None = None
    db_host: str = "db"
    db_port: int = 5432
    db_name: str = "noshow"

    @model_validator(mode="after")
    def _url_por_partes(self) -> Settings:
        if self.db_user and self.db_password:
            self.database_url = URL.create(
                "postgresql+psycopg",
                username=self.db_user,
                password=self.db_password,
                host=self.db_host,
                port=self.db_port,
                database=self.db_name,
            ).render_as_string(hide_password=False)
        return self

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
