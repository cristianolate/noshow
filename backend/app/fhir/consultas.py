"""Lectura y búsqueda de recursos FHIR sobre el modelo interno (§22.5).

Cada tipo declara sus parámetros soportados; cualquier otro → 400 `not-supported`.
Los maestros (centros, profesionales, boxes, agendas) son pocos y se paginan en memoria;
los transaccionales (citas, cupos, lista de espera, ofertas, auditoría) paginan en SQL.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from functools import cached_property
from typing import Any
from zoneinfo import ZoneInfo

from sqlalchemy import Select, and_, func, select, union
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from app.config import get_settings
from app.fhir import convertidores as cv
from app.fhir import mapeos as m
from app.fhir import sistemas as s
from app.fhir.outcome import ErrorFhir
from app.modelos import (
    CatalogoN231,
    Centro,
    Cita,
    Cupo,
    Especialidad,
    EventoAuditoria,
    ListaEspera,
    Oferta,
    Paciente,
    Profesional,
    Usuario,
)
from app.servicios.cupos import expirar_vencidos
from app.servicios.riesgo import riesgo_en_lote

COUNT_DEFECTO = 50
COUNT_MAX = 200
_COMUNES = {"_count", "_offset", "_format"}
_PREFIJOS = ("eq", "ge", "le", "gt", "lt")


@dataclass
class Ctx:
    db: Session
    ahora: datetime
    params: Any  # starlette QueryParams

    @cached_property
    def glosas(self) -> cv.Glosas:
        t: dict[str, dict[str, str]] = {
            "especialidad": {e.codigo: e.glosa for e in self.db.scalars(select(Especialidad))}
        }
        for c in self.db.scalars(select(CatalogoN231)):
            t.setdefault(c.tipo, {})[c.codigo] = c.glosa
        return cv.Glosas(t)

    def lista(self, nombre: str) -> list[str]:
        return [v for v in self.params.getlist(nombre) if v != ""]


# ---------- parámetros ----------


def validar_parametros(tipo: str, params: Any, permitidos: set[str], leer: bool = False) -> None:
    validos = _COMUNES if leer else _COMUNES | permitidos
    for nombre in params.keys():
        if nombre not in validos:
            soportados = ", ".join(sorted(validos - {"_format"}))
            raise ErrorFhir(
                400,
                "not-supported",
                f"El parámetro «{nombre}» no está soportado para {tipo}. "
                f"Parámetros soportados: {soportados or 'ninguno'}.",
            )


def paginacion(params: Any) -> tuple[int, int]:
    def entero(nombre: str, defecto: int, minimo: int) -> int:
        bruto = params.get(nombre)
        if bruto is None:
            return defecto
        try:
            valor = int(bruto)
        except ValueError:
            valor = minimo - 1
        if valor < minimo:
            raise ErrorFhir(
                400,
                "invalid",
                f"El parámetro {nombre} debe ser un entero mayor o igual a {minimo}.",
            )
        return valor

    return min(entero("_count", COUNT_DEFECTO, 1), COUNT_MAX), entero("_offset", 0, 0)


def _id_ref(valor: str, *tipos: str) -> str:
    """Acepta `Tipo/id` o `id`."""
    if "/" in valor:
        tipo, _, resto = valor.partition("/")
        if tipo not in tipos:
            raise ErrorFhir(400, "invalid", f"Referencia «{valor}» de tipo no admitido aquí.")
        return resto
    return valor


def _codigo(valor: str) -> str:
    return valor.rpartition("|")[2]


def _zona() -> ZoneInfo:
    return ZoneInfo(get_settings().zona_horaria)


def filtro_fecha(col: ColumnElement, valor: str) -> ColumnElement:
    prefijo, v = "eq", valor.strip()
    if v[:2] in _PREFIJOS:
        prefijo, v = v[:2], v[2:]
    try:
        if len(v) == 10:
            d = date.fromisoformat(v)
            ini = datetime.combine(d, time.min, tzinfo=_zona())
            fin = datetime.combine(d + timedelta(days=1), time.min, tzinfo=_zona())
            dia = True
        else:
            ini = datetime.fromisoformat(v.replace(" ", "+").replace("Z", "+00:00"))
            if ini.tzinfo is None:
                ini = ini.replace(tzinfo=_zona())
            fin, dia = ini, False
    except ValueError:
        raise ErrorFhir(
            400, "invalid", f"La fecha «{valor}» no es válida (use YYYY-MM-DD o ISO 8601)."
        ) from None
    if prefijo == "eq":
        return and_(col >= ini, col < fin) if dia else col == ini
    if prefijo == "ge":
        return col >= ini
    if prefijo == "gt":
        return col >= fin if dia else col > ini
    if prefijo == "le":
        return col < fin if dia else col <= ini
    return col < ini  # lt


def _estados_internos(valor: str, desde_fhir: dict[str, str]) -> list[str]:
    salida = []
    for v in valor.split(","):
        if v not in desde_fhir:
            raise ErrorFhir(
                400,
                "invalid",
                f"El estado «{v}» no es válido. Valores: {', '.join(sorted(desde_fhir))}.",
            )
        salida.append(desde_fhir[v])
    return salida


def _entero(valor: str) -> int | None:
    try:
        return int(valor)
    except ValueError:
        return None


# ---------- paginación ----------


@dataclass
class Resultado:
    total: int
    recursos: list[dict[str, Any]] = field(default_factory=list)


def _paginar_sql(
    ctx: Ctx, q: Select, orden: list, count: int, offset: int
) -> tuple[int, list[Any]]:
    total = ctx.db.scalar(select(func.count()).select_from(q.order_by(None).subquery())) or 0
    filas = ctx.db.scalars(q.order_by(*orden).limit(count).offset(offset)).all()
    return total, list(filas)


def _paginar_lista(items: list[dict[str, Any]], count: int, offset: int) -> Resultado:
    return Resultado(len(items), items[offset : offset + count])


# ---------- maestros ----------


def _pares(ctx: Ctx, *columnas: str) -> list[tuple]:
    """Combinaciones distintas presentes en citas o cupos."""
    cols_c = [getattr(Cita, c) for c in columnas]
    cols_u = [getattr(Cupo, c) for c in columnas]
    sub = union(select(*cols_c), select(*cols_u)).subquery()
    return [tuple(f) for f in ctx.db.execute(select(sub))]


def _especialidades_por_prof(ctx: Ctx) -> dict[str, set[str]]:
    r: dict[str, set[str]] = {}
    for prof, esp in _pares(ctx, "profesional_id", "especialidad_codigo"):
        r.setdefault(prof, set()).add(esp)
    return r


def _organizaciones(ctx: Ctx) -> list[dict]:
    return [
        cv.organizacion(c, ctx.glosas)
        for c in ctx.db.scalars(select(Centro).order_by(Centro.centro_id))
    ]


def _ubicaciones(ctx: Ctx) -> list[dict]:
    centros = list(ctx.db.scalars(select(Centro).order_by(Centro.centro_id)))
    boxes = sorted(_pares(ctx, "centro_id", "box"))
    return [cv.ubicacion_centro(c) for c in centros] + [cv.ubicacion_box(c, b) for c, b in boxes]


def _profesionales(ctx: Ctx) -> list[Profesional]:
    return list(ctx.db.scalars(select(Profesional).order_by(Profesional.profesional_id)))


def _agendas(ctx: Ctx) -> list[dict]:
    esp: dict[tuple[str, str], set[str]] = {}
    for centro, prof, e in _pares(ctx, "centro_id", "profesional_id", "especialidad_codigo"):
        esp.setdefault((centro, prof), set()).add(e)
    return [cv.agenda_profesional(c, p, es, ctx.glosas) for (c, p), es in sorted(esp.items())]


def _filtrar_ubicaciones(items: list[dict], ctx: Ctx) -> list[dict]:
    for v in ctx.lista("organization"):
        org = _id_ref(v, "Organization")
        items = [
            i for i in items if i["managingOrganization"]["reference"] == f"Organization/{org}"
        ]
    for v in ctx.lista("partof"):
        padre = _id_ref(v, "Location")
        items = [i for i in items if i.get("partOf", {}).get("reference") == f"Location/{padre}"]
    return items


def _filtrar_agendas(items: list[dict], ctx: Ctx) -> list[dict]:
    for v in ctx.lista("actor"):
        valor = _id_ref(v, "Practitioner", "Location")
        items = [i for i in items if any(a["reference"].split("/")[1] == valor for a in i["actor"])]
    for v in ctx.lista("specialty"):
        cod = _codigo(v)
        items = [
            i
            for i in items
            if any(c["code"] == cod for e in i.get("specialty", []) for c in e["coding"])
        ]
    return items


def _roles(ctx: Ctx) -> list[dict]:
    esp = _especialidades_por_prof(ctx)
    return [
        cv.rol_profesional(p, esp.get(p.profesional_id, ()), ctx.glosas)
        for p in _profesionales(ctx)
    ]


def _filtrar_roles(items: list[dict], ctx: Ctx) -> list[dict]:
    for v in ctx.lista("practitioner"):
        pid = _id_ref(v, "Practitioner")
        items = [i for i in items if i["practitioner"]["reference"] == f"Practitioner/{pid}"]
    for v in ctx.lista("specialty"):
        cod = _codigo(v)
        items = [
            i
            for i in items
            if any(c["code"] == cod for e in i.get("specialty", []) for c in e["coding"])
        ]
    return items


# ---------- transaccionales: búsqueda ----------


def _buscar_citas(ctx: Ctx, count: int, offset: int) -> Resultado:
    expirar_vencidos(ctx.db, ctx.ahora)
    ctx.db.commit()  # igual que la agenda: persiste la expiración antes de leer
    q = select(Cita)
    for v in ctx.lista("date"):
        q = q.where(filtro_fecha(Cita.fecha_hora, v))
    for v in ctx.lista("status"):
        q = q.where(Cita.estado.in_(_estados_internos(v, m.CITA_DESDE_FHIR)))
    for v in ctx.lista("patient"):
        q = q.where(Cita.paciente_id == _id_ref(v, "Patient"))
    for v in ctx.lista("practitioner"):
        q = q.where(Cita.profesional_id == _id_ref(v, "Practitioner"))
    for v in ctx.lista("location"):
        loc = _id_ref(v, "Location")
        q = q.where((func.concat(Cita.centro_id, "-", Cita.box) == loc) | (Cita.centro_id == loc))
    for v in ctx.lista("specialty"):
        q = q.where(Cita.especialidad_codigo == _codigo(v))
    total, citas = _paginar_sql(ctx, q, [Cita.fecha_hora, Cita.cita_id], count, offset)
    return Resultado(total, _citas_a_fhir(ctx, citas))


def _citas_a_fhir(ctx: Ctx, citas: list[Cita]) -> list[dict]:
    riesgos = riesgo_en_lote(ctx.db, (c.paciente_id for c in citas), ctx.ahora.date())
    cupos = {c.cupo_origen_id for c in citas if c.cupo_origen_id is not None}
    asignadas: dict[tuple[int, str], int] = {}
    if cupos:
        for e in ctx.db.scalars(select(ListaEspera).where(ListaEspera.asignada_cupo_id.in_(cupos))):
            asignadas[(e.asignada_cupo_id, e.paciente_id)] = e.lista_espera_id
    return [
        cv.cita(
            c,
            ctx.glosas,
            riesgos[c.paciente_id],
            asignadas.get((c.cupo_origen_id, c.paciente_id)),
        )
        for c in citas
    ]


_SLOT_DESDE_FHIR: dict[str, list[str]] = {}
for _interno, _fhir in m.CUPO_SLOT.items():
    _SLOT_DESDE_FHIR.setdefault(_fhir, []).append(_interno)


def _buscar_cupos(ctx: Ctx, count: int, offset: int) -> Resultado:
    q = select(Cupo)
    for v in ctx.lista("schedule"):
        sch = _id_ref(v, "Schedule")
        q = q.where(func.concat(Cupo.centro_id, "-", Cupo.profesional_id) == sch)
    for v in ctx.lista("status"):
        internos: list[str] = []
        for x in v.split(","):
            if x not in _SLOT_DESDE_FHIR:
                raise ErrorFhir(400, "invalid", f"El estado de Slot «{x}» no es válido.")
            internos += _SLOT_DESDE_FHIR[x]
        q = q.where(Cupo.estado.in_(internos))
    for v in ctx.lista("start"):
        q = q.where(filtro_fecha(Cupo.fecha_hora, v))
    for v in ctx.lista("specialty"):
        q = q.where(Cupo.especialidad_codigo == _codigo(v))
    total, filas = _paginar_sql(ctx, q, [Cupo.fecha_hora, Cupo.cupo_id], count, offset)
    return Resultado(total, [cv.cupo(c, ctx.glosas) for c in filas])


def _buscar_lista(ctx: Ctx, count: int, offset: int) -> Resultado:
    q = select(ListaEspera)
    for v in ctx.lista("patient"):
        q = q.where(ListaEspera.paciente_id == _id_ref(v, "Patient"))
    desde = {v: k for k, v in m.LISTA_ESPERA_SERVICEREQUEST.items()}
    for v in ctx.lista("status"):
        q = q.where(ListaEspera.estado.in_(_estados_internos(v, desde)))
    for v in ctx.lista("performer-type"):
        q = q.where(ListaEspera.especialidad_codigo == _codigo(v))
    orden = [ListaEspera.fecha_ingreso, ListaEspera.lista_espera_id]
    sort = ctx.params.get("_sort")
    if sort is not None:
        if sort not in ("authored", "-authored"):
            raise ErrorFhir(400, "not-supported", "Solo se soporta _sort=authored o -authored.")
        if sort == "-authored":
            orden = [ListaEspera.fecha_ingreso.desc(), ListaEspera.lista_espera_id.desc()]
    total, filas = _paginar_sql(ctx, q, orden, count, offset)
    return Resultado(total, [cv.lista_espera(e, ctx.glosas) for e in filas])


def _buscar_ofertas(ctx: Ctx, count: int, offset: int) -> Resultado:
    q = select(Oferta)
    for v in ctx.lista("focus"):
        cupo_id = _entero(_id_ref(v, "Slot"))
        q = q.where(Oferta.cupo_id == (cupo_id if cupo_id is not None else -1))
    for v in ctx.lista("patient"):
        q = q.where(Oferta.paciente_id == _id_ref(v, "Patient"))
    for v in ctx.lista("status"):
        q = q.where(Oferta.respuesta.in_(_estados_internos(v, m.OFERTA_DESDE_FHIR)))
    for v in ctx.lista("authored-on"):
        q = q.where(filtro_fecha(Oferta.ofrecida_en, v))
    total, filas = _paginar_sql(ctx, q, [Oferta.ofrecida_en, Oferta.oferta_id], count, offset)
    return Resultado(total, _ofertas_a_fhir(ctx, filas))


def _ofertas_a_fhir(ctx: Ctx, ofertas: list[Oferta]) -> list[dict]:
    uids = {o.ofrecida_por for o in ofertas}
    nombres = _nombres_usuarios(ctx, uids)
    return [cv.oferta(o, nombres.get(o.ofrecida_por)) for o in ofertas]


def _nombres_usuarios(ctx: Ctx, uids: set[int]) -> dict[int, str]:
    if not uids:
        return {}
    filas = ctx.db.execute(
        select(Usuario.usuario_id, Usuario.nombre).where(Usuario.usuario_id.in_(uids))
    )
    return dict(filas.all())


def _buscar_auditoria(ctx: Ctx, count: int, offset: int) -> Resultado:
    q = select(EventoAuditoria)
    for v in ctx.lista("date"):
        q = q.where(filtro_fecha(EventoAuditoria.registrado_en, v))
    for v in ctx.lista("agent"):
        uid = _entero(_id_ref(v, "Practitioner", "Person"))
        q = q.where(EventoAuditoria.usuario_id == (uid if uid is not None else -1))
    for v in ctx.lista("entity"):
        if "/" in v:
            tipo, _, id_ = v.partition("/")
            q = q.where(EventoAuditoria.entidades.contains([{"tipo": tipo, "id": id_}]))
        else:
            q = q.where(EventoAuditoria.entidades.contains([{"id": v}]))
    for v in ctx.lista("action"):
        if v not in m.ACCION_AUDITORIA:
            raise ErrorFhir(400, "invalid", f"La acción «{v}» no es válida (C, R, U, D o E).")
        q = q.where(EventoAuditoria.accion == v)
    total, filas = _paginar_sql(
        ctx, q, [EventoAuditoria.registrado_en.desc(), EventoAuditoria.id.desc()], count, offset
    )
    nombres = _nombres_usuarios(ctx, {e.usuario_id for e in filas if e.usuario_id is not None})
    return Resultado(total, [cv.evento_auditoria(e, nombres.get(e.usuario_id)) for e in filas])


def _buscar_pacientes(ctx: Ctx, count: int, offset: int) -> Resultado:
    valores = ctx.lista("identifier")
    if not valores:
        raise ErrorFhir(
            400,
            "invalid",
            "La búsqueda de Patient requiere el parámetro identifier (system|value).",
        )
    ids: list[str] = []
    for v in valores:
        sistema, sep, valor = v.rpartition("|") if "|" in v else ("", "", v)
        if sistema and sistema != s.SID_PACIENTE:
            continue
        ids.append(valor)
    pacientes = (
        list(
            ctx.db.scalars(
                select(Paciente).where(Paciente.paciente_id.in_(ids)).order_by(Paciente.paciente_id)
            )
        )
        if ids
        else []
    )
    todos = [cv.paciente(p, ctx.glosas) for p in pacientes]
    return _paginar_lista(todos, count, offset)


# ---------- lectura por id ----------


def _no_existe(tipo: str, id_: str) -> ErrorFhir:
    return ErrorFhir(404, "not-found", f"No existe un recurso {tipo} con id «{id_}».")


def _leer_cita(ctx: Ctx, id_: str) -> dict:
    c = ctx.db.get(Cita, id_)
    if c is None:
        raise _no_existe("Appointment", id_)
    return _citas_a_fhir(ctx, [c])[0]


def _leer_con(ctx: Ctx, modelo: Any, tipo: str, id_: str, conv: Callable[[Any], dict]) -> dict:
    n = _entero(id_)
    fila = ctx.db.get(modelo, n) if n is not None and abs(n) < 2**62 else None
    if fila is None:
        raise _no_existe(tipo, id_)
    return conv(fila)


def _leer_de_lista(items: list[dict], tipo: str, id_: str) -> dict:
    for i in items:
        if i["id"] == id_:
            return i
    raise _no_existe(tipo, id_)


# ---------- registro de tipos ----------


@dataclass(frozen=True)
class TipoFhir:
    nombre: str
    leer: Callable[[Ctx, str], dict[str, Any]]
    buscar: Callable[[Ctx, int, int], Resultado] | None
    params: dict[str, str]  # nombre -> tipo de searchParam FHIR
    extra: frozenset[str] = frozenset()  # permitidos pero no declarados en el CapabilityStatement
    solo_jefa: bool = False


def _tipos() -> dict[str, TipoFhir]:
    def leer_paciente(ctx: Ctx, id_: str) -> dict:
        p = ctx.db.get(Paciente, id_)
        if p is None:
            raise _no_existe("Patient", id_)
        return cv.paciente(p, ctx.glosas)

    def leer_prof(ctx: Ctx, id_: str) -> dict:
        p = ctx.db.get(Profesional, id_)
        if p is None:
            raise _no_existe("Practitioner", id_)
        return cv.profesional(p)

    def buscar_prof(ctx: Ctx, count: int, offset: int) -> Resultado:
        return _paginar_lista([cv.profesional(p) for p in _profesionales(ctx)], count, offset)

    def leer_rol(ctx: Ctx, id_: str) -> dict:
        return _leer_de_lista(_roles(ctx), "PractitionerRole", id_)

    def buscar_rol(ctx: Ctx, count: int, offset: int) -> Resultado:
        return _paginar_lista(_filtrar_roles(_roles(ctx), ctx), count, offset)

    def leer_org(ctx: Ctx, id_: str) -> dict:
        return _leer_de_lista(_organizaciones(ctx), "Organization", id_)

    def buscar_org(ctx: Ctx, count: int, offset: int) -> Resultado:
        return _paginar_lista(_organizaciones(ctx), count, offset)

    def leer_loc(ctx: Ctx, id_: str) -> dict:
        return _leer_de_lista(_ubicaciones(ctx), "Location", id_)

    def buscar_loc(ctx: Ctx, count: int, offset: int) -> Resultado:
        return _paginar_lista(_filtrar_ubicaciones(_ubicaciones(ctx), ctx), count, offset)

    def leer_sch(ctx: Ctx, id_: str) -> dict:
        return _leer_de_lista(_agendas(ctx), "Schedule", id_)

    def buscar_sch(ctx: Ctx, count: int, offset: int) -> Resultado:
        return _paginar_lista(_filtrar_agendas(_agendas(ctx), ctx), count, offset)

    return {
        t.nombre: t
        for t in (
            TipoFhir(
                "Appointment",
                _leer_cita,
                _buscar_citas,
                {
                    "date": "date",
                    "status": "token",
                    "patient": "reference",
                    "practitioner": "reference",
                    "location": "reference",
                    "specialty": "token",
                },
            ),
            TipoFhir(
                "Slot",
                lambda c, i: _leer_con(c, Cupo, "Slot", i, lambda x: cv.cupo(x, c.glosas)),
                _buscar_cupos,
                {
                    "schedule": "reference",
                    "status": "token",
                    "start": "date",
                    "specialty": "token",
                },
            ),
            TipoFhir(
                "Schedule", leer_sch, buscar_sch, {"actor": "reference", "specialty": "token"}
            ),
            TipoFhir("Patient", leer_paciente, _buscar_pacientes, {"identifier": "token"}),
            TipoFhir("Practitioner", leer_prof, buscar_prof, {}),
            TipoFhir(
                "PractitionerRole",
                leer_rol,
                buscar_rol,
                {"practitioner": "reference", "specialty": "token"},
            ),
            TipoFhir("Organization", leer_org, buscar_org, {}),
            TipoFhir(
                "Location",
                leer_loc,
                buscar_loc,
                {"organization": "reference", "partof": "reference"},
            ),
            TipoFhir(
                "ServiceRequest",
                lambda c, i: _leer_con(
                    c, ListaEspera, "ServiceRequest", i, lambda x: cv.lista_espera(x, c.glosas)
                ),
                _buscar_lista,
                {"patient": "reference", "status": "token", "performer-type": "token"},
                extra=frozenset({"_sort"}),
            ),
            TipoFhir(
                "Task",
                lambda c, i: _leer_con(c, Oferta, "Task", i, lambda x: _ofertas_a_fhir(c, [x])[0]),
                _buscar_ofertas,
                {
                    "focus": "reference",
                    "patient": "reference",
                    "status": "token",
                    "authored-on": "date",
                },
            ),
            TipoFhir(
                "AuditEvent",
                lambda c, i: _leer_auditoria(c, i),
                _buscar_auditoria,
                {"date": "date", "agent": "reference", "entity": "reference", "action": "token"},
                solo_jefa=True,
            ),
        )
    }


def _leer_auditoria(ctx: Ctx, id_: str) -> dict:
    n = _entero(id_)
    e = ctx.db.get(EventoAuditoria, n) if n is not None and abs(n) < 2**62 else None
    if e is None:
        raise _no_existe("AuditEvent", id_)
    nombres = _nombres_usuarios(ctx, {e.usuario_id} if e.usuario_id is not None else set())
    return cv.evento_auditoria(e, nombres.get(e.usuario_id))


TIPOS: dict[str, TipoFhir] = _tipos()


# ---------- Bundle ----------


def bundle(
    tipo: str, resultado: Resultado, url_propia: str, url_siguiente: str | None, base: str
) -> dict[str, Any]:
    enlaces = [{"relation": "self", "url": url_propia}]
    if url_siguiente:
        enlaces.append({"relation": "next", "url": url_siguiente})
    return {
        "resourceType": "Bundle",
        "type": "searchset",
        "total": resultado.total,
        "link": enlaces,
        "entry": [
            {
                "fullUrl": f"{base}/{r['resourceType']}/{r['id']}",
                "resource": r,
                "search": {"mode": "match"},
            }
            for r in resultado.recursos
        ],
    }


__all__ = ["TIPOS", "Ctx", "Resultado", "bundle", "paginacion", "validar_parametros"]
