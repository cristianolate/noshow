"""Importador de `data/` (§6.5): catálogos -> centros -> pacientes -> profesionales -> citas ->
lista de espera -> historial -> usuarios semilla -> reloj inicial.

Las filas inválidas se omiten y se reportan; nunca se aborta por una fila individual.
Número de `fila` del reporte = número de línea del archivo (el encabezado es la 1).
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from alembic.config import Config
from sqlalchemy import create_engine, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from alembic import command
from app.config import get_settings
from app.errores import traducir_integridad
from app.importador import normalizacion as norm
from app.importador.mapeo_columnas import mapear_fila
from app.modelos import (
    Centro,
    Cita,
    HistorialAsistencia,
    ListaEspera,
    Paciente,
    Profesional,
    Usuario,
)
from app.reloj import guardar_offset
from app.semillas.cargar import cargar_catalogos, cargar_usuarios

BACKEND = Path(__file__).resolve().parents[2]
CENTRO_AGENDA = "CEN-01"  # D51: `agenda.csv` no trae centro; el LEEME fija CEN-01
ARCHIVOS = {
    "centros": "centros.csv",
    "agenda": "agenda.csv",
    "lista_espera": "lista_espera.csv",
    "historial_asistencia": "historial_asistencia.csv",
}
MAPEO_DE = {"historial_asistencia": "historial"}


class ErrorImportacion(Exception):
    """Error que impide importar (no es una fila inválida)."""


class Reporte:
    def __init__(self) -> None:
        self.secciones: dict[str, dict[str, Any]] = {
            n: {"leidas": 0, "insertadas": 0, "rechazadas": []}
            for n in ("centros", "agenda", "lista_espera", "historial_asistencia", "usuarios")
        }
        self.advertencias: list[dict[str, Any]] = []

    def rechazar(self, archivo: str, fila: int, motivo: str) -> None:
        self.secciones[archivo]["rechazadas"].append({"fila": fila, "motivo": motivo})

    def advertir(self, archivo: str, fila: int | None, tipo: str, mensaje: str) -> None:
        self.advertencias.append(
            {"archivo": archivo, "fila": fila, "tipo": tipo, "mensaje": mensaje}
        )

    def como_dict(self) -> dict[str, Any]:
        return {**self.secciones, "advertencias": self.advertencias}


def config_alembic(url: str) -> Config:
    cfg = Config(str(BACKEND / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND / "alembic"))
    cfg.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    return cfg


def _leer(directorio: Path, archivo: str) -> list[tuple[int, dict[str, str]]]:
    ruta = directorio / ARCHIVOS[archivo]
    if not ruta.exists():
        raise ErrorImportacion(f"No existe el archivo {ruta}")
    with ruta.open(encoding="utf-8-sig", newline="") as f:
        return [(i, dict(fila)) for i, fila in enumerate(csv.DictReader(f), start=2)]


def _mapear(archivo: str, fila: dict[str, str]) -> dict[str, str]:
    return {
        k: (v or "").strip() for k, v in mapear_fila(MAPEO_DE.get(archivo, archivo), fila).items()
    }


def _nombre(texto: str) -> str:
    return norm._sin_tildes(texto.strip().lower())


def hay_datos(db: Session) -> bool:
    return bool(db.scalar(select(func.count()).select_from(Cita))) or bool(
        db.scalar(select(func.count()).select_from(Centro))
    )


def _catalogos(db: Session) -> dict[str, dict[str, str]]:
    cat: dict[str, dict[str, str]] = {"especialidad": {}}
    for codigo, glosa in db.execute(text("SELECT codigo, glosa FROM especialidad")):
        cat["especialidad"][codigo] = glosa
    for tipo, codigo, glosa in db.execute(text("SELECT tipo, codigo, glosa FROM catalogo_n231")):
        cat.setdefault(tipo, {})[codigo] = glosa
    return cat


def _glosa_especialidad(
    r: Reporte, archivo: str, fila: int, d: dict[str, str], cat: dict[str, dict[str, str]]
) -> str | None:
    """Valida el código de especialidad (rechazo) y compara el nombre (advertencia, D53)."""
    codigo = d["codigo_especialidad"]
    oficial = cat["especialidad"].get(codigo)
    if oficial is None:
        otros = [
            c
            for c, g in cat["especialidad"].items()
            if _nombre(g) == _nombre(d["nombre_especialidad"])
        ]
        extra = (
            f"; el nombre {d['nombre_especialidad']!r} corresponde al código {otros[0]}"
            if otros
            else ""
        )
        r.rechazar(
            archivo, fila, f"especialidad_codigo {codigo!r} no existe en el catálogo N231{extra}"
        )
        return None
    if _nombre(oficial) != _nombre(d["nombre_especialidad"]):
        r.advertir(
            archivo,
            fila,
            "GLOSA_DISTINTA",
            f"código {codigo}: el CSV dice {d['nombre_especialidad']!r}; "
            f"se usa la glosa oficial {oficial!r} (D53)",
        )
    return oficial


def _importar_centros(db: Session, r: Reporte, filas, cat) -> None:
    sec = r.secciones["centros"]
    for n, fila in filas:
        sec["leidas"] += 1
        try:
            d = _mapear("centros", fila)
            if not all(d[k] for k in ("centro_codigo", "nombre", "codigo_deis")):
                raise ValueError("faltan datos obligatorios del centro")
            with db.begin_nested():
                db.add(
                    Centro(
                        centro_id=d["centro_codigo"],
                        nombre=d["nombre"],
                        codigo_deis=d["codigo_deis"],
                        region_codigo=d["region_codigo"],
                        comuna_codigo=d["comuna_codigo"],
                    )
                )
                db.flush()
            sec["insertadas"] += 1
            if d["comuna_codigo"] not in cat.get("comuna", {}):
                r.advertir(
                    "centros",
                    n,
                    "COMUNA_DESCONOCIDA",
                    f"comuna {d['comuna_codigo']!r} no está en N231",
                )
        except (ValueError, KeyError, IntegrityError) as e:
            r.rechazar("centros", n, str(e).splitlines()[0])


def _insertar_pacientes(db: Session, ids: dict[str, str | None]) -> None:
    for pid, tipo in ids.items():
        db.add(Paciente(paciente_id=pid, tipo_identificador_codigo=tipo))
    db.flush()


def _importar_agenda(db: Session, r: Reporte, filas, cat, centros: set[str]) -> None:
    sec = r.secciones["agenda"]
    validas: list[tuple[int, dict[str, Any]]] = []
    vistos: set[str] = set()
    for n, fila in filas:
        sec["leidas"] += 1
        try:
            d = _mapear("agenda", fila)
            for k in ("cita_id", "profesional_id", "box", "paciente_id"):
                if not d[k]:
                    raise ValueError(f"falta {k}")
            if d["cita_id"] in vistos:
                raise ValueError(f"cita_id {d['cita_id']!r} duplicado en el archivo")
            if CENTRO_AGENDA not in centros:
                raise ValueError(f"el centro {CENTRO_AGENDA} (D51) no fue importado")
            inicio = norm.normalizar_fecha_hora(d["fecha_hora"])
            try:
                dur = int(d["duracion_min"])
            except ValueError as e:
                raise ValueError(f"duracion_min no válida: {d['duracion_min']!r}") from e
            if dur <= 0:
                raise ValueError(f"duracion_min no válida: {dur}")
            estado = norm.normalizar_estado_cita(d["estado"])
            if _glosa_especialidad(r, "agenda", n, d, cat) is None:
                continue
            tc = d["codigo_tipo_consulta"] or None
            if tc and tc not in cat.get("tipo_consulta", {}):
                r.advertir(
                    "agenda",
                    n,
                    "TIPO_CONSULTA_DESCONOCIDO",
                    f"tipo_consulta_codigo {tc!r} no está en N231",
                )
            vistos.add(d["cita_id"])
            validas.append((n, {**d, "inicio": inicio, "dur": dur, "estado": estado, "tc": tc}))
        except (ValueError, KeyError) as e:
            r.rechazar("agenda", n, str(e))

    _insertar_pacientes(
        db,
        _pacientes_nuevos(
            db, ((v["paciente_id"], v["codigo_tipo_identificador"]) for _, v in validas)
        ),
    )
    for pid in sorted({v["profesional_id"] for _, v in validas}):
        db.add(Profesional(profesional_id=pid, centro_id=CENTRO_AGENDA))
    db.flush()

    for n, v in validas:
        try:
            with db.begin_nested():
                db.add(
                    Cita(
                        cita_id=v["cita_id"],
                        centro_id=CENTRO_AGENDA,
                        profesional_id=v["profesional_id"],
                        box=v["box"],
                        especialidad_codigo=v["codigo_especialidad"],
                        tipo_consulta_codigo=v["tc"],
                        paciente_id=v["paciente_id"],
                        fecha_hora=v["inicio"],
                        duracion_min=v["dur"],
                        fecha_hora_fin=v["inicio"] + timedelta(minutes=v["dur"]),
                        estado=v["estado"],
                        origen="importada",
                    )
                )
                db.flush()
            sec["insertadas"] += 1
        except IntegrityError as e:
            err = traducir_integridad(e)
            motivo = (
                f"R6: solapa con otra cita en el box {v['box']} ({err.codigo})"
                if err
                else str(e.orig).splitlines()[0]
            )
            r.rechazar("agenda", n, motivo)


def _pacientes_nuevos(db: Session, pares) -> dict[str, str | None]:
    """Pacientes aún no insertados; el primer tipo de identificador no vacío prevalece."""
    existentes = set(db.scalars(select(Paciente.paciente_id)))
    nuevos: dict[str, str | None] = {}
    for pid, tipo in pares:
        if pid in existentes:
            continue
        if pid not in nuevos or (nuevos[pid] is None and tipo):
            nuevos[pid] = tipo or None
    return nuevos


def _importar_lista(db: Session, r: Reporte, filas, cat, centros: set[str]) -> None:
    sec = r.secciones["lista_espera"]
    validas = []
    for n, fila in filas:
        sec["leidas"] += 1
        try:
            d = _mapear("lista_espera", fila)
            if not d["paciente_id"]:
                raise ValueError("falta paciente_id")
            if d["centro_codigo"] not in centros:
                raise ValueError(f"centro_id {d['centro_codigo']!r} no existe")
            prioridad = norm.normalizar_prioridad(d["prioridad"])
            ingreso = norm.normalizar_fecha(d["fecha_ingreso"])
            if _glosa_especialidad(r, "lista_espera", n, d, cat) is None:
                continue
            validas.append((n, {**d, "prioridad": prioridad, "ingreso": ingreso}))
        except (ValueError, KeyError) as e:
            r.rechazar("lista_espera", n, str(e))

    _insertar_pacientes(
        db,
        _pacientes_nuevos(
            db, ((v["paciente_id"], v["codigo_tipo_identificador"]) for _, v in validas)
        ),
    )
    for n, v in validas:
        try:
            with db.begin_nested():
                db.add(
                    ListaEspera(
                        paciente_id=v["paciente_id"],
                        especialidad_codigo=v["codigo_especialidad"],
                        centro_id=v["centro_codigo"],
                        prioridad=v["prioridad"],
                        fecha_ingreso=v["ingreso"],
                        estado="activa",
                    )
                )
                db.flush()
            sec["insertadas"] += 1
        except IntegrityError as e:
            r.rechazar(
                "lista_espera",
                n,
                "ya existe una entrada activa del paciente para esa especialidad y centro",
            )
            del e


def _importar_historial(db: Session, r: Reporte, filas) -> None:
    sec = r.secciones["historial_asistencia"]
    validas = []
    for n, fila in filas:
        sec["leidas"] += 1
        try:
            d = _mapear("historial_asistencia", fila)
            if not d["paciente_id"]:
                raise ValueError("falta paciente_id")
            validas.append(
                (
                    n,
                    d["paciente_id"],
                    norm.normalizar_fecha(d["fecha"]),
                    norm.normalizar_estado_historial(d["estado_final"]),
                )
            )
        except (ValueError, KeyError) as e:
            r.rechazar("historial_asistencia", n, str(e))

    # Pacientes que solo aparecen aquí: tipo_identificador NULL (§6.5)
    _insertar_pacientes(db, _pacientes_nuevos(db, ((pid, None) for _, pid, _, _ in validas)))
    for _n, pid, fecha, estado in validas:
        db.add(HistorialAsistencia(paciente_id=pid, fecha=fecha, estado_final=estado))
        sec["insertadas"] += 1
    db.flush()
    # D54: sin deduplicar; los repetidos se informan
    cuenta = Counter((pid, fecha, estado) for _, pid, fecha, estado in validas)
    visto: set[tuple] = set()
    for n, pid, fecha, estado in validas:
        clave = (pid, fecha, estado)
        if cuenta[clave] > 1 and clave not in visto:
            visto.add(clave)
            r.advertir(
                "historial_asistencia",
                n,
                "DUPLICADO_INFORMATIVO",
                f"{pid} {fecha.isoformat()} {estado} aparece {cuenta[clave]} veces; "
                "se insertan todas (D54)",
            )


def _importar_usuarios(db: Session, r: Reporte) -> None:
    antes = db.scalar(select(func.count()).select_from(Usuario)) or 0
    cargar_usuarios(db)
    despues = db.scalar(select(func.count()).select_from(Usuario)) or 0
    sec = r.secciones["usuarios"]
    sec["insertadas"] = despues - antes
    sec["leidas"] = despues - antes


def importar_datos(
    directorio: str | Path,
    *,
    url: str | None = None,
    reset: bool = False,
    reloj_inicial: datetime | None = None,
    ruta_reporte: str | Path | None = None,
) -> dict[str, Any]:
    """Importa `directorio` en la BD `url` (por defecto DATABASE_URL). Devuelve el reporte."""
    s = get_settings()
    url = url or s.database_url
    directorio = Path(directorio)
    for nombre in ARCHIVOS:
        if not (directorio / ARCHIVOS[nombre]).exists():
            raise ErrorImportacion(f"No existe el archivo {directorio / ARCHIVOS[nombre]}")

    engine = create_engine(url, pool_pre_ping=True)
    try:
        if reset:
            cfg = config_alembic(url)
            command.downgrade(cfg, "base")
            command.upgrade(cfg, "head")
        r = Reporte()
        with sessionmaker(bind=engine, autoflush=False)() as db:
            if hay_datos(db):
                raise ErrorImportacion(
                    "La base de datos ya tiene datos importados. No se modificó nada; "
                    "usa --reset para reimportar (borra y recrea el esquema)."
                )
            cargar_catalogos(db)
            cat = _catalogos(db)
            _importar_centros(db, r, _leer(directorio, "centros"), cat)
            centros = set(db.scalars(select(Centro.centro_id)))
            _importar_agenda(db, r, _leer(directorio, "agenda"), cat, centros)
            _importar_lista(db, r, _leer(directorio, "lista_espera"), cat, centros)
            _importar_historial(db, r, _leer(directorio, "historial_asistencia"))
            _importar_usuarios(db, r)
            guardar_offset(db, reloj_inicial or s.reloj_inicial)
            db.commit()
    finally:
        engine.dispose()

    reporte = r.como_dict()
    destino = Path(ruta_reporte) if ruta_reporte else directorio / "reporte_importacion.json"
    destino.write_text(
        json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return reporte


def resumen(reporte: dict[str, Any]) -> str:
    lineas = []
    for nombre, sec in reporte.items():
        if nombre == "advertencias":
            lineas.append(f"advertencias: {len(sec)}")
        else:
            lineas.append(
                f"{nombre}: leidas={sec['leidas']} insertadas={sec['insertadas']} "
                f"rechazadas={len(sec['rechazadas'])}"
            )
    return "\n".join(lineas)
