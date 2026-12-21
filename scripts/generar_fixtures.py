"""Genera frontend/src/app/mock/fixtures.json desde data/ (solo stdlib, determinista).

Uso: python scripts/generar_fixtures.py   (o: python scripts/tareas.py fixtures)
No modifica data/. Decisiones: D32 (fuente única), D33 (fechas con agenda), H2 (todas las citas son
de CEN-01 según el LEEME), H8 (glosas oficiales N231 por código; diferencias con el CSV = advertencia).
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATA = RAIZ / "data"
N231 = DATA / "codigos_n231"
SALIDA = RAIZ / "frontend" / "src" / "app" / "mock" / "fixtures.json"
CENTRO_AGENDA = "CEN-01"  # H2
OFFSET = "-03:00"  # America/Santiago en diciembre (horario de verano)

ESTADOS = [
    ("agendada", "Agendada"), ("confirmada", "Confirmada"), ("llego", "Llegó"),
    ("atendida", "Atendida"), ("cancelada", "Cancelada"), ("no_asistio", "No asistió"),
]
MOTIVOS = [
    ("paciente_avisa", "Paciente avisa"), ("enfermedad", "Enfermedad"), ("trabajo", "Trabajo"),
    ("transporte", "Transporte"), ("otro", "Otro"), ("sin_informacion", "Sin información"),
]
# §10.2: usuario 1 = 1er centro, usuario 2 = 2º centro, usuario 3 = jefa (todos)
USUARIOS = [
    (1, "Carolina Muñoz", "secretaria", 0),
    (2, "Javiera Soto", "secretaria", 1),
    (3, "Patricia Rojas", "jefa", None),
]


def leer_csv(ruta: Path, sep: str = ",") -> list[dict[str, str]]:
    with ruta.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=sep))


def lista_oficial(nombre: str) -> dict[str, str]:
    return {f["Código"].strip(): f["Valor"].strip() for f in leer_csv(N231 / nombre, ";")}


def main() -> None:
    espec_of = lista_oficial("especialidad-subespecialidad_medica_v1.0.0.csv")
    consulta_of = lista_oficial("consulta_clinica_v1.0.0.csv")
    ident_of = lista_oficial("tipo_identificador_v1.0.0.csv")
    region_of = lista_oficial("region_v1.0.0.csv")
    comuna_of = lista_oficial("comuna_v1.0.0.csv")

    agenda = leer_csv(DATA / "agenda.csv")
    espera = leer_csv(DATA / "lista_espera.csv")
    historial = leer_csv(DATA / "historial_asistencia.csv")
    centros_csv = leer_csv(DATA / "centros.csv")

    advertencias: set[str] = set()
    esp_usadas: dict[int, str] = {}
    cons_usadas: set[int] = set()
    ident_usados: set[int] = set()

    def glosa_espec(codigo: str, glosa_csv: str) -> str:
        oficial = espec_of[codigo]
        if oficial != glosa_csv:
            advertencias.add(f"especialidad {codigo}: CSV «{glosa_csv}» -> oficial «{oficial}»")
        esp_usadas[int(codigo)] = oficial
        return oficial

    citas = []
    for f in agenda:
        inicio = datetime.strptime(f["fecha_hora"], "%Y-%m-%d %H:%M")
        fin = inicio + timedelta(minutes=int(f["duracion_min"]))
        tc = f["tipo_consulta_codigo"]
        cons_usadas.add(int(tc))
        ident_usados.add(int(f["tipo_identificador"]))
        citas.append({
            "cita_id": f["cita_id"],
            "fecha_hora": inicio.strftime("%Y-%m-%dT%H:%M:%S") + OFFSET,
            "fecha_hora_fin": fin.strftime("%Y-%m-%dT%H:%M:%S") + OFFSET,
            "duracion_min": int(f["duracion_min"]),
            "profesional_id": f["profesional_id"],
            "box": f["box"],
            "centro_id": CENTRO_AGENDA,
            "especialidad": {"codigo": f["especialidad_codigo"],
                             "glosa": glosa_espec(f["especialidad_codigo"], f["especialidad"])},
            "tipo_consulta": {"codigo": tc, "glosa": consulta_of[tc]},
            "paciente": {"paciente_id": f["paciente_id"],
                         "tipo_identificador": {"codigo": f["tipo_identificador"],
                                                "glosa": ident_of[f["tipo_identificador"]]}},
            "estado": f["estado"],
            "origen": "importada",
        })
    citas.sort(key=lambda c: c["cita_id"])

    lista_espera = []
    for f in espera:
        ident_usados.add(int(f["tipo_identificador"]))
        lista_espera.append({
            "paciente_id": f["paciente_id"],
            "tipo_identificador": {"codigo": f["tipo_identificador"],
                                   "glosa": ident_of[f["tipo_identificador"]]},
            "especialidad": {"codigo": f["especialidad_codigo"],
                             "glosa": glosa_espec(f["especialidad_codigo"], f["especialidad"])},
            "prioridad": f["prioridad"],
            "fecha_ingreso": f["fecha_ingreso"],
            "centro_id": f["centro_id"],
        })

    hist = [{"paciente_id": f["paciente_id"], "fecha": f["fecha"], "estado_final": f["estado_final"]}
            for f in historial]

    centros = [{
        "centro_id": f["centro_id"], "nombre": f["nombre"], "codigo_deis": f["codigo_deis"],
        "region": {"codigo": f["region_codigo"], "glosa": region_of[f["region_codigo"]]},
        "comuna": {"codigo": f["comuna_codigo"], "glosa": comuna_of[f["comuna_codigo"]]},
    } for f in centros_csv]

    def cat(d: dict[int, str]) -> list[dict[str, str]]:
        return [{"codigo": str(k), "glosa": d[k]} for k in sorted(d)]

    fixtures = {
        "usuarios": [{"usuario_id": i, "nombre": n, "rol": r,
                      "centro_id": None if c is None else centros[c]["centro_id"]}
                     for i, n, r, c in USUARIOS],
        "catalogos": {
            "centros": centros,
            "especialidades": cat(esp_usadas),
            "estados_cita": [{"valor": v, "etiqueta": e} for v, e in ESTADOS],
            "motivos_cancelacion": [{"valor": v, "etiqueta": e} for v, e in MOTIVOS],
            "fechas_con_agenda": sorted({c["fecha_hora"][:10] for c in citas}),
        },
        "tipos_consulta": cat({k: consulta_of[str(k)] for k in cons_usadas}),
        "tipos_identificador": cat({k: ident_of[str(k)] for k in ident_usados}),
        "citas": citas,
        "lista_espera": lista_espera,
        "historial_asistencia": hist,
    }

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    texto = json.dumps(fixtures, ensure_ascii=False, indent=2) + "\n"
    with SALIDA.open("w", encoding="utf-8", newline="\n") as f:
        f.write(texto)

    for a in sorted(advertencias):
        print(f"ADVERTENCIA (H8): {a}", file=sys.stderr)
    print(f"fixtures.json: {len(citas)} citas, {len(lista_espera)} en espera, "
          f"{len(hist)} historial, {len(centros)} centros, fechas {fixtures['catalogos']['fechas_con_agenda']}")


if __name__ == "__main__":
    main()
