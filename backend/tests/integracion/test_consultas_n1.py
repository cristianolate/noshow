"""§14.1/§20: sin N+1. El número de consultas por endpoint no crece con los datos y tiene tope."""

from __future__ import annotations

from datetime import date, datetime
from itertools import count
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import event

from app.modelos import Oferta

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}
H3 = {"X-Usuario-Id": "3"}
AHORA = datetime(2026, 12, 16, 9, 0, tzinfo=Z)
DIA = datetime(2026, 12, 17, 10, 0, tzinfo=Z)
_n = count(1)


class Sembrador:
    """Agrega `k` unidades de cada tipo de dato que tocan los 6 endpoints."""

    def __init__(self, db, crear_cita, crear_cupo, crear_entrada_lista):
        self.db, self.cita, self.cupo, self.lista = db, crear_cita, crear_cupo, crear_entrada_lista
        self.cupo_base = crear_cupo(DIA.replace(hour=8), box="BX-BASE")

    def agregar(self, k: int) -> None:
        for _ in range(k):
            i = next(_n)
            hora = 9 + i % 8
            self.cita(
                DIA.replace(hour=hora, minute=(i * 7) % 60),
                box=f"B{i}",
                profesional_id=f"PRO-N{i}",
                especialidad_codigo=str(1 + i % 3),
            )
            cupo = self.cupo(DIA.replace(hour=hora, minute=(i * 3) % 60), box=f"K{i}")
            e = self.lista(f"PAC-N{i:04d}", fecha_ingreso=date(2026, 11, 1 + i % 20))
            self.db.add(Oferta(
                cupo_id=cupo.cupo_id, lista_espera_id=e.lista_espera_id, paciente_id=e.paciente_id,
                orden_en_cupo=1, posicion_en_lista=1, prioridad="Media",
                fecha_ingreso=e.fecha_ingreso, motivo="m", ofrecida_en=AHORA, ofrecida_por=1,
                respuesta="pendiente",
            ))  # fmt: skip
        self.db.flush()


@pytest.fixture
def sembrar(db, crear_cita, crear_cupo, crear_entrada_lista, reloj_fijo):
    reloj_fijo(AHORA)
    return Sembrador(db, crear_cita, crear_cupo, crear_entrada_lista)


def contar(cliente, db, url, headers):
    n: list[int] = []

    def alescuchar(_c, _cur, st, *_a):
        if "evento_auditoria" not in st:
            n.append(1)

    event.listen(db.get_bind(), "before_cursor_execute", alescuchar)
    try:
        r = cliente.get(url, headers=headers)
    finally:
        event.remove(db.get_bind(), "before_cursor_execute", alescuchar)
    assert r.status_code == 200, r.text
    return len(n)


# endpoint -> (url con {cupo}, cabeceras, tope de consultas)
ENDPOINTS = {
    "agenda": ("/api/agenda?fecha=2026-12-17&centro_id=CEN-01", H1, 8),
    "candidatos": ("/api/cupos/{cupo}/candidatos", H1, 15),
    "recordatorios": ("/api/recordatorios?fecha=2026-12-17&centro_id=CEN-01", H1, 10),
    "panel": ("/api/panel/resumen?desde=2026-12-16&hasta=2026-12-17&centro_id=CEN-01", H3, 15),
    "historial_ofertas": ("/api/ofertas?tamano=50", H1, 16),
    "fhir_appointment": ("/api/fhir/Appointment?_count=50", H1, 12),
}


@pytest.mark.parametrize("nombre", list(ENDPOINTS))
def test_sin_n_mas_1(nombre, cliente, db, sembrar):
    url, headers, tope = ENDPOINTS[nombre]
    url = url.format(cupo=sembrar.cupo_base.cupo_id)
    sembrar.agregar(3)
    pocas = contar(cliente, db, url, headers)
    sembrar.agregar(12)
    muchas = contar(cliente, db, url, headers)
    assert muchas == pocas, f"{nombre}: {pocas} consultas con 3 filas y {muchas} con 15"
    assert muchas <= tope, f"{nombre}: {muchas} consultas superan el tope {tope}"
