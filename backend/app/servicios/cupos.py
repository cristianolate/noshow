"""Cupos: expiración, consulta y candidatos R4 con orden R3 (§8.3–8.5, §10.6, §10.7)."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date, datetime
from typing import Any

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.auditoria import auditar
from app.config import get_settings
from app.dominio.lista_espera import EntradaMotivo, texto_motivo
from app.errores import ErrorNegocio
from app.modelos import Cupo, Especialidad, Oferta
from app.servicios.riesgo import riesgo_en_lote

CRITERIO_ORDEN = (
    "Prioridad clínica (Alta > Media > Baja); a igual prioridad, fecha de ingreso más antigua; "
    "desempate: identificador del paciente."
)
ESTADOS_CERRADOS = frozenset({"recuperado", "expirado"})
MOTIVOS_EXCLUSION = (
    "TIENE_CITA_A_ESA_HORA",
    "YA_OFRECIDO_EN_ESTE_CUPO",
    "OFERTA_PENDIENTE_EN_CUPO_SIMULTANEO",
)

_SQL_EXPIRAR = text(
    """
WITH vencidos AS (
  UPDATE cupo SET estado = 'expirado', cerrado_en = :ahora
   WHERE estado IN ('disponible', 'ofreciendo', 'sin_candidatos') AND fecha_hora <= :ahora
  RETURNING cupo_id
)
UPDATE oferta SET respuesta = 'expirada', respondida_en = :ahora, respondida_por = NULL
 WHERE respuesta = 'pendiente' AND cupo_id IN (SELECT cupo_id FROM vencidos)
"""
)


def expirar_vencidos(db: Session, ahora: datetime) -> None:
    """Expira cupos con `fecha_hora <= ahora` y sus ofertas pendientes, en una sola sentencia.

    No hace commit: lo hace la ruta o el llamador. Idempotente.
    """
    db.execute(_SQL_EXPIRAR, {"ahora": ahora})


# Condiciones R4 (4, 5, 6) como fragmentos SQL; se componen para elegibles y excluidos.
_TIENE_CITA = """EXISTS (SELECT 1 FROM cita c
   WHERE c.paciente_id = le.paciente_id
     AND c.estado IN ('agendada','confirmada','llego','atendida')
     AND tstzrange(c.fecha_hora, c.fecha_hora_fin, '[)') && tstzrange(:ini, :fin, '[)'))"""
_YA_OFRECIDO = """EXISTS (SELECT 1 FROM oferta o
   WHERE o.cupo_id = :cupo_id AND o.paciente_id = le.paciente_id)"""
_PENDIENTE_SIMULTANEA = """EXISTS (SELECT 1 FROM oferta o2 JOIN cupo k ON k.cupo_id = o2.cupo_id
   WHERE o2.paciente_id = le.paciente_id AND o2.respuesta = 'pendiente'
     AND o2.cupo_id <> :cupo_id
     AND tstzrange(k.fecha_hora, k.fecha_hora_fin, '[)') && tstzrange(:ini, :fin, '[)'))"""

_BASE = """FROM lista_espera le
WHERE le.estado = 'activa' AND le.especialidad_codigo = :esp AND le.centro_id = :centro"""
_ORDEN = "ORDER BY le.prioridad_orden, le.fecha_ingreso, le.paciente_id, le.lista_espera_id"
_COLS = "le.lista_espera_id, le.paciente_id, le.prioridad, le.fecha_ingreso"

_SQL_ELEGIBLES = text(
    f"SELECT {_COLS} {_BASE}\n  AND NOT {_YA_OFRECIDO}\n  AND NOT {_TIENE_CITA}\n"
    f"  AND NOT {_PENDIENTE_SIMULTANEA}\n{_ORDEN} LIMIT :limite"
)
_SQL_TOTAL = text(
    f"SELECT COUNT(*) {_BASE}\n  AND NOT {_YA_OFRECIDO}\n  AND NOT {_TIENE_CITA}\n"
    f"  AND NOT {_PENDIENTE_SIMULTANEA}"
)
_SQL_EXCLUIDOS = text(
    f"""SELECT {_COLS},
  CASE WHEN {_TIENE_CITA} THEN 'TIENE_CITA_A_ESA_HORA'
       WHEN {_YA_OFRECIDO} THEN 'YA_OFRECIDO_EN_ESTE_CUPO'
       ELSE 'OFERTA_PENDIENTE_EN_CUPO_SIMULTANEO' END AS motivo_exclusion
{_BASE}
  AND ({_TIENE_CITA} OR {_YA_OFRECIDO} OR {_PENDIENTE_SIMULTANEA})
{_ORDEN}"""
)


def _params(cupo: Cupo) -> dict[str, Any]:
    return {
        "cupo_id": cupo.cupo_id,
        "esp": cupo.especialidad_codigo,
        "centro": cupo.centro_id,
        "ini": cupo.fecha_hora,
        "fin": cupo.fecha_hora_fin,
    }


def _ref(codigo: str | None, glosa: str | None) -> dict[str, str] | None:
    return None if codigo is None else {"codigo": codigo, "glosa": glosa or codigo}


def no_encontrado(cupo_id: int) -> ErrorNegocio:
    return ErrorNegocio("NO_ENCONTRADO", f"No existe el cupo {cupo_id}.", 404)


def obtener_cupo(db: Session, cupo_id: int, *, bloquear: bool = False) -> Cupo:
    # populate_existing: `expirar_vencidos` actualiza por SQL y la fila puede estar en la sesión.
    consulta = select(Cupo).where(Cupo.cupo_id == cupo_id).execution_options(populate_existing=True)
    if bloquear:
        consulta = consulta.with_for_update()
    cupo = db.scalars(consulta).first()
    if cupo is None:
        raise no_encontrado(cupo_id)
    return cupo


def resumenes_cupos(db: Session, cupos: Sequence[Cupo]) -> list[dict[str, Any]]:
    """Formato de §10.6 para varios cupos con 3 consultas (glosas, conteos, pendientes)."""
    if not cupos:
        return []
    ids = [c.cupo_id for c in cupos]
    glosas = dict(
        db.execute(
            select(Especialidad.codigo, Especialidad.glosa).where(
                Especialidad.codigo.in_({c.especialidad_codigo for c in cupos})
            )
        ).all()
    )
    conteos = dict(
        db.execute(
            select(Oferta.cupo_id, func.count())
            .where(Oferta.cupo_id.in_(ids))
            .group_by(Oferta.cupo_id)
        ).all()
    )
    pendientes = {
        cupo_id: {"oferta_id": oferta_id, "paciente_id": paciente_id}
        for cupo_id, oferta_id, paciente_id in db.execute(
            select(Oferta.cupo_id, Oferta.oferta_id, Oferta.paciente_id).where(
                Oferta.cupo_id.in_(ids), Oferta.respuesta == "pendiente"
            )
        )
    }
    for c in cupos:
        auditar("Slot", c.cupo_id)
        if c.cupo_id in pendientes:
            auditar("Patient", pendientes[c.cupo_id]["paciente_id"])
    return [
        {
            "cupo_id": c.cupo_id,
            "cita_origen_id": c.cita_origen_id,
            "fecha_hora": c.fecha_hora.isoformat(),
            "fecha_hora_fin": c.fecha_hora_fin.isoformat(),
            "duracion_min": c.duracion_min,
            "centro_id": c.centro_id,
            "profesional_id": c.profesional_id,
            "box": c.box,
            "especialidad": _ref(c.especialidad_codigo, glosas.get(c.especialidad_codigo)),
            "estado": c.estado,
            "liberado_en": c.liberado_en.isoformat(),
            "cerrado_en": c.cerrado_en.isoformat() if c.cerrado_en else None,
            "ofertas_realizadas": conteos.get(c.cupo_id, 0),
            "oferta_pendiente": pendientes.get(c.cupo_id),
        }
        for c in cupos
    ]


def resumen_cupo(db: Session, cupo: Cupo) -> dict[str, Any]:
    return resumenes_cupos(db, [cupo])[0]


def listar_cupos(
    db: Session,
    ahora: datetime,
    fecha: date | None,
    centro_id: str | None,
    estado: str | None,
) -> list[dict[str, Any]]:
    expirar_vencidos(db, ahora)
    consulta = (
        select(Cupo)
        .order_by(Cupo.fecha_hora, Cupo.cupo_id)
        .execution_options(populate_existing=True)
    )
    if fecha is not None:
        zona = get_settings().zona_horaria
        consulta = consulta.where(
            func.date(func.timezone(zona, Cupo.fecha_hora)) == fecha  # fecha local del cupo
        )
    if centro_id:
        consulta = consulta.where(Cupo.centro_id == centro_id)
    if estado:
        consulta = consulta.where(Cupo.estado == estado)
    resultado = resumenes_cupos(db, db.scalars(consulta).all())
    db.commit()  # persiste la expiración
    return resultado


def elegibles(db: Session, cupo: Cupo, limite: int) -> list[Any]:
    return list(db.execute(_SQL_ELEGIBLES, {**_params(cupo), "limite": limite}))


def total_elegibles(db: Session, cupo: Cupo) -> int:
    return db.scalar(_SQL_TOTAL, _params(cupo)) or 0


def _candidato(fila: Any, posicion: int, ref: date, riesgo: dict, motivo: str) -> dict[str, Any]:
    auditar("Patient", fila.paciente_id)
    return {
        "posicion": posicion,
        "lista_espera_id": fila.lista_espera_id,
        "paciente_id": fila.paciente_id,
        "prioridad": fila.prioridad,
        "fecha_ingreso": fila.fecha_ingreso.isoformat(),
        "dias_en_espera": (ref - fila.fecha_ingreso).days,
        "riesgo_inasistencia": riesgo,
        "motivo": motivo,
    }


def armar_candidatos(
    db: Session, cupo: Cupo, limite: int, fecha_referencia: date
) -> tuple[int, list[dict[str, Any]]]:
    """Devuelve `(total_elegibles, candidatos)` con riesgo en lote y motivo determinista R3/R4.

    Se piden `limite + 1` filas para poder comparar al primero con el segundo.
    """
    if cupo.estado in ESTADOS_CERRADOS:
        return 0, []
    filas = elegibles(db, cupo, limite + 1)
    total = total_elegibles(db, cupo)
    visibles = filas[:limite]
    riesgos = riesgo_en_lote(db, (f.paciente_id for f in visibles), fecha_referencia)
    entradas = [EntradaMotivo(f.paciente_id, f.prioridad, f.fecha_ingreso) for f in filas]
    resultado = []
    for i, fila in enumerate(visibles):
        if i == 0:
            vecino = entradas[1] if len(entradas) > 1 else None
        else:
            vecino = entradas[i - 1]
        r = riesgos[fila.paciente_id]
        motivo = texto_motivo(
            entradas[i],
            i + 1,
            total,
            vecino,
            fecha_referencia,
            r["inasistencias_90d"],
            r["en_riesgo"],
        )
        resultado.append(_candidato(fila, i + 1, fecha_referencia, r, motivo))
    return total, resultado


def _excluidos(db: Session, cupo: Cupo, fecha_referencia: date) -> list[dict[str, Any]]:
    filas = list(db.execute(_SQL_EXCLUIDOS, _params(cupo)))
    riesgos = riesgo_en_lote(db, (f.paciente_id for f in filas), fecha_referencia)
    for f in filas:
        auditar("Patient", f.paciente_id)
    return [
        {
            "lista_espera_id": f.lista_espera_id,
            "paciente_id": f.paciente_id,
            "prioridad": f.prioridad,
            "fecha_ingreso": f.fecha_ingreso.isoformat(),
            "dias_en_espera": (fecha_referencia - f.fecha_ingreso).days,
            "riesgo_inasistencia": riesgos[f.paciente_id],
            "motivo_exclusion": f.motivo_exclusion,
        }
        for f in filas
    ]


def candidatos(
    db: Session,
    cupo_id: int,
    ahora: datetime,
    limite: int = 20,
    incluir_excluidos: bool = False,
) -> dict[str, Any]:
    expirar_vencidos(db, ahora)
    cupo = obtener_cupo(db, cupo_id)
    ref = ahora.date()
    total, lista = armar_candidatos(db, cupo, limite, ref)
    excluidos = (
        _excluidos(db, cupo, ref)
        if incluir_excluidos and cupo.estado not in ESTADOS_CERRADOS
        else []
    )
    resultado = {
        "cupo": resumen_cupo(db, cupo),
        "criterio_orden": CRITERIO_ORDEN,
        "total_elegibles": total,
        "candidatos": lista,
        "excluidos": excluidos,
    }
    db.commit()
    return resultado
