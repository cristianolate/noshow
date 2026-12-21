from datetime import date

from app.dominio.riesgo import evaluar_riesgo, riesgo_por_paciente, ventana

REF = date(2026, 12, 16)


def test_ventana():
    assert ventana(REF) == (date(2026, 9, 17), date(2026, 12, 16))


def test_bordes():
    assert evaluar_riesgo([date(2026, 9, 17)], REF)["inasistencias_90d"] == 1
    assert evaluar_riesgo([date(2026, 9, 16)], REF)["inasistencias_90d"] == 0
    assert evaluar_riesgo([date(2026, 12, 16)], REF)["inasistencias_90d"] == 1
    assert evaluar_riesgo([date(2026, 12, 17)], REF)["inasistencias_90d"] == 0


def test_umbral():
    assert not evaluar_riesgo([date(2026, 10, 5)], REF)["en_riesgo"]
    r = evaluar_riesgo([date(2026, 10, 5), date(2026, 11, 20)], REF)
    assert r == {
        "en_riesgo": True,
        "inasistencias_90d": 2,
        "fechas": ["2026-10-05", "2026-11-20"],
        "fecha_referencia": "2026-12-16",
    }


def test_duplicado_mismo_dia_cuenta_1():
    r = riesgo_por_paciente([("P", date(2026, 10, 5)), ("P", date(2026, 10, 5))], REF)
    assert r["P"]["inasistencias_90d"] == 1 and not r["P"]["en_riesgo"]
