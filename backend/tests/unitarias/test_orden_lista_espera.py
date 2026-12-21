from dataclasses import dataclass
from datetime import date

from app.dominio.lista_espera import EntradaMotivo, clave_orden, texto_motivo


@dataclass
class E:
    lista_espera_id: int
    paciente_id: str
    prioridad: str
    fecha_ingreso: date


REF = date(2026, 12, 16)


def test_ca1():
    es = [
        E(1, "PAC-014", "Alta", date(2026, 12, 1)),
        E(2, "PAC-031", "Media", date(2026, 11, 20)),
        E(3, "PAC-022", "Alta", date(2026, 11, 28)),
    ]
    assert [e.paciente_id for e in sorted(es, key=clave_orden)] == ["PAC-022", "PAC-014", "PAC-031"]


def test_baja_despues_de_media_aunque_mas_antigua():
    es = [E(1, "A", "Baja", date(2020, 1, 1)), E(2, "B", "Media", date(2026, 1, 1))]
    assert [e.paciente_id for e in sorted(es, key=clave_orden)] == ["B", "A"]


def test_desempate_por_paciente_y_luego_id():
    d = date(2026, 1, 1)
    es = [E(2, "PAC-2", "Alta", d), E(9, "PAC-1", "Alta", d), E(1, "PAC-1", "Alta", d)]
    assert [(e.paciente_id, e.lista_espera_id) for e in sorted(es, key=clave_orden)] == [
        ("PAC-1", 1),
        ("PAC-1", 9),
        ("PAC-2", 2),
    ]


def M(pid, prio, f):
    return EntradaMotivo(pid, prio, f)


def test_motivo_unica():
    t = texto_motivo(M("P1", "Alta", date(2026, 12, 1)), 1, 1, None, REF)
    assert (
        t
        == "Prioridad Alta; en lista de espera desde 01-12-2026 (15 días). Única persona elegible."
    )


def test_motivo_p1_prioridad_distinta():
    t = texto_motivo(
        M("P1", "Alta", date(2026, 12, 1)), 1, 2, M("P2", "Media", date(2026, 11, 1)), REF
    )
    assert t.endswith("Va antes que P2 por prioridad clínica (Alta sobre Media).")


def test_motivo_p1_misma_prioridad_otra_fecha():
    t = texto_motivo(
        M("P1", "Alta", date(2026, 11, 28)), 1, 2, M("P2", "Alta", date(2026, 12, 1)), REF
    )
    assert t.endswith("Misma prioridad que P2; ingresó antes (28-11-2026 vs 01-12-2026).")


def test_motivo_p1_empate_total():
    t = texto_motivo(
        M("P1", "Alta", date(2026, 12, 1)), 1, 2, M("P2", "Alta", date(2026, 12, 1)), REF
    )
    assert t.endswith("Empata con P2 en prioridad y fecha; desempate por identificador.")


def test_motivo_p_mayor_1_simetricas():
    r = M("P1", "Alta", date(2026, 11, 28))
    t = texto_motivo(M("P2", "Media", date(2026, 11, 1)), 2, 3, r, REF)
    assert "Después de P1 por prioridad clínica (Media después de Alta)." in t
    t = texto_motivo(M("P2", "Alta", date(2026, 12, 1)), 2, 3, r, REF)
    assert "Misma prioridad que P1, pero ingresó después (01-12-2026 vs 28-11-2026)." in t
    t = texto_motivo(M("P2", "Alta", date(2026, 11, 28)), 2, 3, r, REF)
    assert "Empata con P1 en prioridad y fecha; desempate por identificador." in t


def test_motivo_nota_de_riesgo():
    t = texto_motivo(M("P1", "Alta", date(2026, 12, 1)), 1, 1, None, REF, 2, True)
    assert t.endswith("Atención: riesgo de inasistencia (2 inasistencias en 90 días).")
