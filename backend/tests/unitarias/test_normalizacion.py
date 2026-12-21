from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from app.importador import mapeo_columnas as mc
from app.importador.normalizacion import (
    normalizar_estado_cita,
    normalizar_estado_historial,
    normalizar_fecha,
    normalizar_fecha_hora,
    normalizar_id,
    normalizar_prioridad,
)

SCL = ZoneInfo("America/Santiago")


@pytest.mark.parametrize("texto", ["2026-12-16T10:00", "2026-12-16 10:00", "16-12-2026 10:00"])
def test_fecha_hora_formatos(texto):
    r = normalizar_fecha_hora(texto)
    assert r == datetime(2026, 12, 16, 10, 0, tzinfo=SCL)
    assert r.utcoffset().total_seconds() == -3 * 3600


def test_fecha_hora_con_offset_se_convierte():
    r = normalizar_fecha_hora("2026-12-16T13:00:00+00:00")
    assert r.hour == 10 and r.tzinfo is not None


def test_fecha_hora_invalida():
    with pytest.raises(ValueError):
        normalizar_fecha_hora("ayer")


@pytest.mark.parametrize("texto", ["2026-12-16", "16-12-2026"])
def test_fecha_sin_hora(texto):
    assert normalizar_fecha(texto) == date(2026, 12, 16)


@pytest.mark.parametrize(
    "texto,esperado",
    [
        ("Llegó", "llego"),
        ("llego", "llego"),
        ("no asistió", "no_asistio"),
        ("no_asistió", "no_asistio"),
        ("no-asistio", "no_asistio"),
        (" NO ASISTIO ", "no_asistio"),
        ("Agendada", "agendada"),
        ("confirmada", "confirmada"),
        ("atendida", "atendida"),
        ("cancelada", "cancelada"),
    ],
)
def test_estado_cita(texto, esperado):
    assert normalizar_estado_cita(texto) == esperado


def test_asistio_rechazado_como_estado_de_cita():
    with pytest.raises(ValueError):
        normalizar_estado_cita("asistio")


def test_asistio_valido_en_historial():
    assert normalizar_estado_historial("Asistió") == "asistio"
    assert normalizar_estado_historial("no asistió") == "no_asistio"
    assert normalizar_estado_historial("cancelada") == "cancelada"


def test_estado_desconocido():
    with pytest.raises(ValueError):
        normalizar_estado_cita("fantasma")
    with pytest.raises(ValueError):
        normalizar_estado_historial("llego")


@pytest.mark.parametrize(
    "t,e", [("alta", "Alta"), ("MEDIA", "Media"), ("bája", "Baja"), ("Alta", "Alta")]
)
def test_prioridad(t, e):
    assert normalizar_prioridad(t) == e


def test_prioridad_invalida():
    with pytest.raises(ValueError):
        normalizar_prioridad("urgente")


def test_ids_recortados():
    assert normalizar_id("  PAC-001 ") == "PAC-001"


def test_mapeo_cubre_los_archivos():
    assert set(mc.MAPEOS) >= {"agenda", "lista_espera", "centros", "historial", "n231"}
    fila = {
        "cita_id": "CIT-1",
        "fecha_hora": "x",
        "duracion_min": "30",
        "profesional_id": "P",
        "box": "B1",
        "especialidad": "Cardiología",
        "especialidad_codigo": "3",
        "tipo_consulta_codigo": "1",
        "paciente_id": "PAC-1",
        "tipo_identificador": "7",
        "estado": "atendida",
    }
    interno = mc.mapear_fila("agenda", fila)
    assert interno["codigo_especialidad"] == "3" and interno["estado"] == "atendida"
    assert mc.mapear_fila("n231", {"Código": "03", "Valor": "X"}) == {"codigo": "03", "glosa": "X"}
