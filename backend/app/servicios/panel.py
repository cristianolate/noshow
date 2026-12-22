"""Panel de la jefa (§12, D55): KPIs, causas de pérdida, ofertas y serie diaria."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.errores import ErrorNegocio
from app.servicios.cupos import expirar_vencidos

MAX_DIAS_RANGO = 366  # D111: evita iterar rangos sin tope en serie_diaria

FECHA_CITA = "(c.fecha_hora AT TIME ZONE 'America/Santiago')::date"
FECHA_CUPO = "(k.fecha_hora AT TIME ZONE 'America/Santiago')::date"
FILTRO_CITA = f"""{FECHA_CITA} BETWEEN :desde AND :hasta
  AND (CAST(:centro AS text) IS NULL OR c.centro_id = :centro)
  AND (CAST(:esp AS text) IS NULL OR c.especialidad_codigo = :esp)"""
FILTRO_CUPO = f"""{FECHA_CUPO} BETWEEN :desde AND :hasta
  AND (CAST(:centro AS text) IS NULL OR k.centro_id = :centro)
  AND (CAST(:esp AS text) IS NULL OR k.especialidad_codigo = :esp)"""

# Una fila por especialidad con todo lo que sale de `cita`.
_SQL_CITAS = text(
    f"""
SELECT c.especialidad_codigo AS esp,
  count(*) FILTER (WHERE c.origen = 'importada') AS programadas,
  count(*) FILTER (WHERE c.origen = 'recuperada') AS recuperadas,
  count(*) FILTER (WHERE c.estado = 'atendida') AS atendidas,
  count(*) FILTER (WHERE c.estado = 'cancelada') AS cancelaciones,
  count(*) FILTER (WHERE c.estado = 'cancelada' AND k.cupo_id IS NOT NULL) AS con_cupo,
  count(*) FILTER (WHERE c.estado = 'cancelada' AND k.cupo_id IS NULL
                     AND c.cancelada_en IS NOT NULL) AS tardias,
  coalesce(sum(c.duracion_min) FILTER (WHERE c.estado = 'cancelada' AND k.cupo_id IS NULL
                     AND c.cancelada_en IS NOT NULL), 0) AS min_tardias,
  count(*) FILTER (WHERE c.estado = 'cancelada' AND k.cupo_id IS NULL
                     AND c.cancelada_en IS NULL) AS sin_registro,
  count(*) FILTER (WHERE c.estado = 'no_asistio') AS no_asistio,
  coalesce(sum(c.duracion_min) FILTER (WHERE c.estado = 'no_asistio'), 0) AS min_no_asistio
FROM cita c LEFT JOIN cupo k ON k.cita_origen_id = c.cita_id
WHERE {FILTRO_CITA}
GROUP BY c.especialidad_codigo
"""
)

_SQL_CUPOS = text(
    f"""
SELECT k.especialidad_codigo AS esp, k.estado, count(*) AS n, sum(k.duracion_min) AS minutos
FROM cupo k WHERE {FILTRO_CUPO} GROUP BY k.especialidad_codigo, k.estado
"""
)

_SQL_MOTIVOS = text(
    f"""
SELECT c.motivo_cancelacion AS motivo, count(*) AS n FROM cita c
WHERE c.estado = 'cancelada' AND c.motivo_cancelacion IS NOT NULL AND {FILTRO_CITA}
GROUP BY c.motivo_cancelacion ORDER BY n DESC, motivo
"""
)

_SQL_OFERTAS = text(
    f"""
SELECT o.respuesta, count(*) AS n, count(*) FILTER (WHERE k.estado = 'recuperado') AS en_recuperados
FROM oferta o JOIN cupo k ON k.cupo_id = o.cupo_id
WHERE {FILTRO_CUPO} GROUP BY o.respuesta
"""
)

_SQL_RANGO = text(
    f"""
SELECT min({FECHA_CITA}), max({FECHA_CITA}) FROM cita c
WHERE (CAST(:centro AS text) IS NULL OR c.centro_id = :centro)
  AND (CAST(:esp AS text) IS NULL OR c.especialidad_codigo = :esp)
"""
)

_SQL_SERIE_CUPOS = text(
    f"""
SELECT {FECHA_CUPO} AS fecha, count(*) AS liberados,
  count(*) FILTER (WHERE k.estado = 'recuperado') AS recuperados,
  count(*) FILTER (WHERE k.estado IN ('sin_candidatos', 'expirado')) AS perdidos
FROM cupo k WHERE {FILTRO_CUPO} GROUP BY 1
"""
)

_SQL_SERIE_NO_ASISTIO = text(
    f"""
SELECT {FECHA_CITA} AS fecha, count(*) AS n FROM cita c
WHERE c.estado = 'no_asistio' AND {FILTRO_CITA} GROUP BY 1
"""
)

_SQL_ESPECIALIDADES = text("SELECT codigo, glosa FROM especialidad")

ETIQUETAS_CAUSA = {
    "no_asistio": "No asistió",
    "cancelacion_tardia": "Cancelación con menos de 60 min",
    "cupo_sin_candidatos": "Cupo sin candidatos elegibles",
    "cupo_expirado": "Cupo vencido sin aceptación",
}
ETIQUETAS_MOTIVO = {
    "paciente_avisa": "Paciente avisa",
    "enfermedad": "Enfermedad",
    "trabajo": "Trabajo",
    "transporte": "Transporte",
    "otro": "Otro",
    "sin_informacion": "Sin información",
}
RESPUESTAS = ("acepta", "rechaza", "no_contesta", "expirada", "pendiente")


def _tasa(numerador: int, divisor: int) -> float | None:
    return None if divisor == 0 else round(numerador / divisor, 3)


def _rango(
    db: Session, ahora: datetime, desde: date | None, hasta: date | None, p: dict[str, Any]
) -> tuple[date, date]:
    """Defaults de §12: mínima y máxima fecha con citas (con los filtros de centro/especialidad)."""
    if desde is None or hasta is None:
        minimo, maximo = db.execute(_SQL_RANGO, p).one()
        hoy = ahora.date()
        acotado = desde is not None or hasta is not None
        desde = desde or minimo or hoy
        hasta = hasta or maximo or hoy
        # D111/D123: con un solo extremo el rango efectivo también está acotado.
        if acotado and (hasta - desde).days + 1 > MAX_DIAS_RANGO:
            raise ErrorNegocio(
                "VALIDACION",
                f"El rango del panel no puede superar {MAX_DIAS_RANGO} días.",
                422,
                {"errores": [{"campo": "query.desde", "mensaje": "Rango superior a 366 días."}]},
            )
    return desde, hasta


def _parametros(
    desde: date | None, hasta: date | None, centro_id: str | None, esp: str | None
) -> dict[str, Any]:
    return {"desde": desde, "hasta": hasta, "centro": centro_id, "esp": esp}


def resumen(
    db: Session,
    ahora: datetime,
    desde: date | None,
    hasta: date | None,
    centro_id: str | None,
    especialidad_codigo: str | None,
) -> dict[str, Any]:
    expirar_vencidos(db, ahora)
    db.commit()
    p = _parametros(desde, hasta, centro_id, especialidad_codigo)
    p["desde"], p["hasta"] = _rango(db, ahora, desde, hasta, p)

    por_esp: dict[str, dict[str, int]] = {}

    def fila(codigo: str) -> dict[str, int]:
        return por_esp.setdefault(
            codigo,
            dict.fromkeys(
                (
                    "programadas", "recuperadas", "atendidas", "cancelaciones", "con_cupo",
                    "tardias", "min_tardias", "sin_registro", "no_asistio", "min_no_asistio",
                    "liberados", "cupos_recuperados", "sin_candidatos", "min_sin_candidatos",
                    "expirados", "min_expirados", "en_curso",
                ),
                0,
            ),
        )  # fmt: skip

    for r in db.execute(_SQL_CITAS, p).mappings():
        f = fila(r["esp"])
        for clave in (
            "programadas", "recuperadas", "atendidas", "cancelaciones", "con_cupo", "tardias",
            "min_tardias", "sin_registro", "no_asistio", "min_no_asistio",
        ):  # fmt: skip
            f[clave] = int(r[clave])
    for r in db.execute(_SQL_CUPOS, p).mappings():
        f = fila(r["esp"])
        n, minutos = int(r["n"]), int(r["minutos"] or 0)
        f["liberados"] += n
        if r["estado"] == "recuperado":
            f["cupos_recuperados"] += n
        elif r["estado"] == "sin_candidatos":
            f["sin_candidatos"] += n
            f["min_sin_candidatos"] += minutos
        elif r["estado"] == "expirado":
            f["expirados"] += n
            f["min_expirados"] += minutos
        else:
            f["en_curso"] += n

    def total(clave: str) -> int:
        return sum(f[clave] for f in por_esp.values())

    perdidos = total("sin_candidatos") + total("expirados")
    horas = total("no_asistio") + total("tardias") + perdidos
    minutos = (
        total("min_no_asistio") + total("min_tardias")
        + total("min_sin_candidatos") + total("min_expirados")
    )  # fmt: skip
    kpis = {
        "citas_programadas": total("programadas"),
        "citas_recuperadas": total("recuperadas"),
        "atendidas": total("atendidas"),
        "cancelaciones": total("cancelaciones"),
        "cancelaciones_con_cupo": total("con_cupo"),
        "cancelaciones_tardias": total("tardias"),
        "cancelaciones_sin_registro": total("sin_registro"),
        "no_asistio": total("no_asistio"),
        "cupos_liberados": total("liberados"),
        "cupos_recuperados": total("cupos_recuperados"),
        "cupos_perdidos": perdidos,
        "cupos_en_curso": total("en_curso"),
        "tasa_recuperacion": _tasa(total("cupos_recuperados"), total("liberados")),
        "horas_perdidas": horas,
        "minutos_perdidos": minutos,
        "tasa_perdida": _tasa(horas, total("programadas")),
    }
    causas = [
        ("no_asistio", total("no_asistio"), total("min_no_asistio")),
        ("cancelacion_tardia", total("tardias"), total("min_tardias")),
        ("cupo_sin_candidatos", total("sin_candidatos"), total("min_sin_candidatos")),
        ("cupo_expirado", total("expirados"), total("min_expirados")),
    ]
    ofertas = dict.fromkeys(RESPUESTAS, 0)
    en_recuperados = 0
    for r in db.execute(_SQL_OFERTAS, p).mappings():
        ofertas[r["respuesta"]] = int(r["n"])
        en_recuperados += int(r["en_recuperados"])
    n_recuperados = total("cupos_recuperados")
    glosas = dict(db.execute(_SQL_ESPECIALIDADES).all())
    return {
        "filtros": {
            "desde": p["desde"].isoformat(),
            "hasta": p["hasta"].isoformat(),
            "centro_id": centro_id,
            "especialidad_codigo": especialidad_codigo,
        },
        "kpis": kpis,
        "causas_perdida": [
            {"causa": c, "etiqueta": ETIQUETAS_CAUSA[c], "cantidad": n, "minutos": m}
            for c, n, m in causas
        ],
        "motivos_cancelacion": [
            {
                "motivo": r.motivo,
                "etiqueta": ETIQUETAS_MOTIVO.get(r.motivo, r.motivo),
                "cantidad": int(r.n),
            }
            for r in db.execute(_SQL_MOTIVOS, p)
        ],  # fmt: skip
        "ofertas": {
            "total": sum(ofertas.values()),
            **ofertas,
            "promedio_ofertas_por_cupo_recuperado": (
                None if n_recuperados == 0 else round(en_recuperados / n_recuperados, 3)
            ),
        },
        "por_especialidad": [
            {
                "especialidad": {"codigo": cod, "glosa": glosas.get(cod, cod)},
                "citas_programadas": f["programadas"],
                "no_asistio": f["no_asistio"],
                "cupos_liberados": f["liberados"],
                "cupos_recuperados": f["cupos_recuperados"],
                "tasa_recuperacion": _tasa(f["cupos_recuperados"], f["liberados"]),
            }
            for cod, f in sorted(por_esp.items(), key=lambda kv: glosas.get(kv[0], kv[0]))
        ],
    }


def serie_diaria(
    db: Session,
    ahora: datetime,
    desde: date | None,
    hasta: date | None,
    centro_id: str | None,
    especialidad_codigo: str | None,
) -> list[dict[str, Any]]:
    expirar_vencidos(db, ahora)
    db.commit()
    p = _parametros(desde, hasta, centro_id, especialidad_codigo)
    ini, fin = _rango(db, ahora, desde, hasta, p)
    p["desde"], p["hasta"] = ini, fin
    cupos = {r.fecha: r for r in db.execute(_SQL_SERIE_CUPOS, p)}
    no_asistio = {r.fecha: int(r.n) for r in db.execute(_SQL_SERIE_NO_ASISTIO, p)}
    serie = []
    dia = ini
    while dia <= fin:
        c = cupos.get(dia)
        serie.append(
            {
                "fecha": dia.isoformat(),
                "liberados": int(c.liberados) if c else 0,
                "recuperados": int(c.recuperados) if c else 0,
                "perdidos": int(c.perdidos) if c else 0,
                "no_asistio": no_asistio.get(dia, 0),
            }
        )
        dia += timedelta(days=1)
    return serie
