"""§14.5 / §20: lista de espera de 5.000 personas (`pytest -m rendimiento`)."""

from __future__ import annotations

import math
import time
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import text

from app.dominio.lista_espera import clave_orden
from app.modelos import Cita, ListaEspera
from app.semillas.rendimiento import CENTRO, ESPECIALIDAD, sembrar_rendimiento
from app.servicios import cupos as srv_cupos

pytestmark = pytest.mark.rendimiento

AHORA = datetime(2026, 12, 16, 9, 0, tzinfo=ZoneInfo("America/Santiago"))
H1 = {"X-Usuario-Id": "1"}
N = 5000


@pytest.fixture
def cupo_id(db):
    return sembrar_rendimiento(db, N)


def test_p95_candidatos_bajo_150_ms(cliente, cupo_id, reloj_fijo, capsys):
    reloj_fijo(AHORA)
    url = f"/api/cupos/{cupo_id}/candidatos"
    assert cliente.get(url, params={"limite": 20}, headers=H1).status_code == 200  # calentamiento
    tiempos = []
    for _ in range(50):
        t0 = time.perf_counter()
        r = cliente.get(url, params={"limite": 20}, headers=H1)
        tiempos.append((time.perf_counter() - t0) * 1000)
        assert r.status_code == 200
    assert len(r.json()["candidatos"]) == 20
    tiempos.sort()
    p95 = tiempos[math.ceil(0.95 * len(tiempos)) - 1]
    with capsys.disabled():
        mediana, maximo = tiempos[24], tiempos[-1]
        print(f"\n[rendimiento] p95={p95:.1f} ms mediana={mediana:.1f} ms max={maximo:.1f} ms")
    assert p95 < 150, f"p95 = {p95:.1f} ms"


def test_plan_usa_indice_y_orden_coincide(db, cupo_id):
    cupo = srv_cupos.obtener_cupo(db, cupo_id)
    params = {**srv_cupos._params(cupo), "limite": 20}
    sql = srv_cupos._SQL_ELEGIBLES.text
    plan = "\n".join(r[0] for r in db.execute(text("EXPLAIN " + sql), params))
    print(plan)
    assert "idx_lista_espera_orden" in plan
    assert "Index" in plan
    assert "Seq Scan on lista_espera" not in plan

    filas = srv_cupos.elegibles(db, cupo, 20)
    todas = (
        db.query(ListaEspera)
        .filter_by(estado="activa", especialidad_codigo=ESPECIALIDAD, centro_id=CENTRO)
        .all()
    )
    ocupados = {
        c.paciente_id for c in db.query(Cita).filter(Cita.fecha_hora == cupo.fecha_hora).all()
    }  # R4: ya tienen cita a la hora del cupo
    esperado = [
        e.lista_espera_id for e in sorted(todas, key=clave_orden) if e.paciente_id not in ocupados
    ]
    assert len(todas) == N and ocupados
    assert [f.lista_espera_id for f in filas] == esperado[:20]
