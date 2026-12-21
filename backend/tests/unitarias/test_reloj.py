from datetime import datetime

from app.config import get_settings
from app.reloj import Reloj


def test_reloj_inicial_por_defecto():
    assert get_settings().reloj_inicial == datetime.fromisoformat("2026-12-16T12:00:00-03:00")


def test_reloj_simulado_parte_de_referencia():
    ahora = Reloj().ahora()
    assert ahora.tzinfo is not None
    assert ahora.date().isoformat() == "2026-12-16"
