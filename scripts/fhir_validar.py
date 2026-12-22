"""Valida con el validador oficial de HL7 un recurso de cada tipo servido por /api/fhir (H14, §22.6).

Uso: python scripts/fhir_validar.py [URL_BASE]
Requiere Java 17, la API levantada con BD importada y acceso a internet la primera vez
(el validador se descarga a build/fhir/validator_cli.jar y se reutiliza).

Variables de entorno:
  NOSHOW_API_PORT   puerto local de la API (por defecto 8000)
  FHIR_IG           paquete(s) de IG separados por coma (p. ej. el de CL Core); si se define,
                    se validan además con ese IG. Sin él, solo contra FHIR R4 base.
  FHIR_VALIDATOR_URL  URL del jar (por defecto la última versión publicada por HL7)
Salida: build/fhir/*.json (recursos), build/fhir/resultado.json y build/fhir/resultado.md.
`meta.profile` solo se justifica para un tipo que pasa sin errores con el IG de CL Core (§22.6).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "build" / "fhir"
JAR = SALIDA / "validator_cli.jar"
URL_JAR = os.environ.get(
    "FHIR_VALIDATOR_URL",
    "https://github.com/hapifhir/org.hl7.fhir.core/releases/latest/download/validator_cli.jar",
)
BASE = (
    sys.argv[1] if len(sys.argv) > 1 else f"http://localhost:{os.environ.get('NOSHOW_API_PORT', '8000')}/api"
).rstrip("/")
TIPOS = [
    "Appointment", "Slot", "Schedule", "Patient", "Practitioner", "PractitionerRole",
    "Organization", "Location", "ServiceRequest", "Task", "AuditEvent",
]


def pedir(ruta: str, usuario: int | None = None):
    cab = {"Accept": "application/fhir+json"}
    if usuario is not None:
        cab["X-Usuario-Id"] = str(usuario)
    with urllib.request.urlopen(urllib.request.Request(BASE + ruta, headers=cab), timeout=60) as r:
        return json.loads(r.read())


def descargar_validador() -> None:
    if JAR.exists() and JAR.stat().st_size > 1_000_000:
        print(f"validador en caché: {JAR.relative_to(RAIZ)}")
        return
    SALIDA.mkdir(parents=True, exist_ok=True)
    print(f"descargando validador desde {URL_JAR} ...")
    tmp = JAR.with_suffix(".tmp")
    with urllib.request.urlopen(URL_JAR, timeout=300) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f)
    tmp.replace(JAR)


def exportar_ejemplos() -> list[Path]:
    SALIDA.mkdir(parents=True, exist_ok=True)
    for viejo in SALIDA.glob("*.json"):
        viejo.unlink()
    usuarios = pedir("/usuarios")
    jefa = next((u["usuario_id"] for u in usuarios if u["rol"] == "jefa"), None)
    if jefa is None:
        sys.exit("No hay usuario con rol jefa: importa los datos primero (`tareas.py import`).")
    archivos = []
    for tipo in TIPOS:
        try:
            if tipo == "Patient":  # solo se busca por identifier: se lee el de la primera cita
                cita = json.loads((SALIDA / "Appointment.json").read_text(encoding="utf-8"))
                ref = next(
                    p["actor"]["reference"] for p in cita["participant"]
                    if p["actor"]["reference"].startswith("Patient/")
                )
                bundle = {"entry": [{"resource": pedir(f"/fhir/{ref}", jefa)}]}
            else:
                bundle = pedir(f"/fhir/{tipo}?_count=1", jefa)
        except urllib.error.HTTPError as e:
            print(f"[AVISO] {tipo}: HTTP {e.code}, se omite")
            continue
        entradas = bundle.get("entry") or []
        if not entradas:
            print(f"[AVISO] {tipo}: sin recursos, se omite")
            continue
        destino = SALIDA / f"{tipo}.json"
        destino.write_text(json.dumps(entradas[0]["resource"], ensure_ascii=False, indent=2), encoding="utf-8")
        archivos.append(destino)
    return archivos


def validar(archivos: list[Path]) -> dict:
    cmd = ["java", "-Dfile.encoding=UTF-8", "-jar", str(JAR), "-version", "4.0.1", "-tx", "n/a"]
    for ig in filter(None, (os.environ.get("FHIR_IG", "").split(","))):
        cmd += ["-ig", ig.strip()]
    cmd += [str(a) for a in archivos]
    print("$ " + " ".join(cmd[:7]) + " ...")
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    salida = r.stdout + r.stderr
    (SALIDA / "validador.log").write_text(salida, encoding="utf-8")
    resultado = {}
    actual = None
    for linea in salida.splitlines():
        if linea.startswith("***") or linea.startswith("-- "):
            m = re.search(r"([A-Za-z]+)\.json", linea)
            if m:
                actual = m.group(1)
                resultado.setdefault(actual, {"errores": 0, "advertencias": 0})
        if actual:
            m2 = re.search(r"(\d+) errors?, (\d+) warnings?", linea)
            if m2:
                resultado[actual] = {"errores": int(m2.group(1)), "advertencias": int(m2.group(2))}
    # Respaldo: si el formato no se reconoció, cuenta por línea en todo el archivo
    if not resultado and archivos:
        errores = len(re.findall(r"^\s*Error @", salida, re.M))
        advert = len(re.findall(r"^\s*Warning @", salida, re.M))
        resultado["(todos)"] = {"errores": errores, "advertencias": advert}
    return {"codigo_salida": r.returncode, "por_tipo": resultado}


def informe(res: dict, ig: str) -> str:
    filas = ["| Tipo | Errores | Advertencias | ¿meta.profile? |", "|---|---|---|---|"]
    for tipo, v in sorted(res["por_tipo"].items()):
        ok = "sí" if (ig and v["errores"] == 0) else "no"
        filas.append(f"| {tipo} | {v['errores']} | {v['advertencias']} | {ok} |")
    return f"Validación FHIR 4.0.1{' + ' + ig if ig else ''}\n\n" + "\n".join(filas) + "\n"


def main() -> None:
    if not shutil.which("java"):
        sys.exit("Java 17 no está en el PATH (requisito de H14). Ejecuta este objetivo en CI.")
    descargar_validador()
    archivos = exportar_ejemplos()
    if not archivos:
        sys.exit("No se exportó ningún recurso: ¿API levantada y datos importados?")
    res = validar(archivos)
    ig = os.environ.get("FHIR_IG", "")
    (SALIDA / "resultado.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    texto = informe(res, ig)
    (SALIDA / "resultado.md").write_text(texto, encoding="utf-8")
    print(texto)
    print("Detalle completo: build/fhir/validador.log")
    # Los errores contra FHIR base son un hallazgo a documentar; el objetivo falla solo si el validador no corrió.
    if res["codigo_salida"] not in (0, 1) or not res["por_tipo"]:
        sys.exit("El validador no produjo un resultado interpretable (ver build/fhir/validador.log).")


if __name__ == "__main__":
    main()
