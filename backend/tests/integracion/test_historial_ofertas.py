"""§10.10: historial de ofertas paginado y exportación CSV (D45, D63)."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

Z = ZoneInfo("America/Santiago")
H1 = {"X-Usuario-Id": "1"}
AHORA = datetime(2026, 12, 16, 9, 0, tzinfo=Z)
T0 = datetime(2026, 12, 17, 10, 0, tzinfo=Z)
COLUMNAS = (
    "oferta_id;cupo_id;fecha_cupo;hora_cupo;especialidad_codigo;especialidad;profesional_id;"
    "box;paciente_id;prioridad;fecha_ingreso;orden_en_cupo;ofrecida_en;ofrecida_por;respuesta;"
    "respondida_en;respondida_por;observacion"
)


@pytest.fixture
def ofertas(crear_cupo, crear_entrada_lista, reloj_fijo, cliente):
    """Tres ofertas en tres cupos; la 2.ª se ofrece a las 23:30 locales (ya es 18-12 en UTC)."""
    momentos = [
        AHORA,
        datetime(2026, 12, 17, 23, 30, tzinfo=Z),
        datetime(2026, 12, 18, 9, 0, tzinfo=Z),
    ]
    ids = []
    for i, pac in enumerate(("PAC-T0001", "PAC-T0002", "PAC-T0003")):
        reloj_fijo(momentos[i])
        crear_entrada_lista(pac, prioridad="Alta", fecha_ingreso=date(2026, 11, 10 - i))
        cupo = crear_cupo(T0 + timedelta(days=10 + i), box=f"B{i}")
        obs = "=SUMA(A1)" if i == 2 else None
        r = cliente.post(
            f"/api/cupos/{cupo.cupo_id}/ofertas", json={"observacion": obs}, headers=H1
        )
        assert r.status_code == 201, r.text
        ids.append(r.json()["oferta"]["oferta_id"])
    return ids


def test_lista_orden_total_y_cupo_anidado(cliente, ofertas):
    j = cliente.get("/api/ofertas", headers=H1).json()
    assert (j["total"], j["pagina"], j["tamano"]) == (3, 1, 50)
    assert [o["oferta_id"] for o in j["items"]] == list(reversed(ofertas))
    c = j["items"][0]["cupo"]
    assert c["box"] == "B2" and c["fecha_hora"].startswith("2026-12-29T10:00")
    assert set(c["especialidad"]) == {"codigo", "glosa"}
    assert j["items"][0]["ofrecida_por"]["usuario_id"] == 1


def test_paginacion(cliente, ofertas):
    j = cliente.get("/api/ofertas?pagina=2&tamano=2", headers=H1).json()
    assert j["total"] == 3 and [o["oferta_id"] for o in j["items"]] == [ofertas[0]]


def test_filtros_combinables(cliente, ofertas):
    def ids(q):
        j = cliente.get(f"/api/ofertas?{q}", headers=H1).json()
        return j["total"], [o["oferta_id"] for o in j["items"]]

    assert ids("paciente_id=PAC-T0002") == (1, [ofertas[1]])
    assert ids("desde=2026-12-17&hasta=2026-12-17") == (1, [ofertas[1]])
    assert ids("desde=2026-12-17")[0] == 2
    assert ids("hasta=2026-12-16") == (1, [ofertas[0]])  # 23:30 local cuenta como 17-12
    assert ids("respuesta=pendiente")[0] == 3 and ids("respuesta=acepta")[0] == 0
    assert ids("centro_id=CEN-01")[0] == 3 and ids("centro_id=NOEXISTE")[0] == 0
    assert ids("paciente_id=PAC-T0002&desde=2026-12-18")[0] == 0


def test_csv_bom_encabezado_y_filas(cliente, ofertas):
    r = cliente.get("/api/ofertas/export.csv", headers=H1)
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
    assert r.content.startswith(b"\xef\xbb\xbf")
    lineas = r.content.decode("utf-8-sig").splitlines()
    assert lineas[0] == COLUMNAS and len(lineas) == 4
    f = lineas[1].split(";")
    assert len(f) == 18
    assert f[0] == str(ofertas[2]) and f[2] == "2026-12-29" and f[3] == "10:00"
    assert f[8] == "PAC-T0003" and f[14] == "pendiente" and f[17] == "'=SUMA(A1)"


def test_csv_respeta_filtros_y_sin_paginacion(cliente, ofertas):
    r = cliente.get("/api/ofertas/export.csv?paciente_id=PAC-T0001&tamano=1", headers=H1)
    assert len(r.content.decode("utf-8-sig").splitlines()) == 2


def test_export_no_capturado_por_id(cliente, ofertas):
    assert cliente.get("/api/ofertas/export.csv", headers=H1).status_code == 200
    assert cliente.get(f"/api/ofertas/{ofertas[0]}", headers=H1).status_code == 200


def test_csv_consultas_constantes(cliente, db, ofertas):
    from sqlalchemy import event

    n = []
    ev = lambda _c, _cur, st, *_a: n.append(1) if "evento_auditoria" not in st else None  # noqa: E731
    event.listen(db.get_bind(), "before_cursor_execute", ev)
    try:
        cliente.get("/api/ofertas/export.csv", headers=H1)
    finally:
        event.remove(db.get_bind(), "before_cursor_execute", ev)
    assert len(n) <= 16  # constante: no crece con el número de ofertas
