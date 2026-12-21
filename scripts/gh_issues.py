"""Gestiona milestone, etiquetas e issues de un sprint con `gh` (GitHub CLI). Solo stdlib.

Uso (Git Bash):
  python scripts/gh_issues.py etiquetas                       # crea/actualiza etiquetas base
  python scripts/gh_issues.py crear      docs/sprints/sprint-1/issues.json
  python scripts/gh_issues.py pendientes docs/sprints/sprint-1/issues.json
  python scripts/gh_issues.py cerrar     docs/sprints/sprint-1/issues.json
  python scripts/gh_issues.py tabla      docs/sprints/sprint-1/issues.json

Formato de issues.json:
{
  "sprint": 1,
  "nombre": "Frontend",
  "milestone": "Sprint 1 — Frontend",
  "rama": "sprint-1-frontend",
  "fecha_limite": "2027-01-08",            # opcional (AAAA-MM-DD)
  "issues": [
    {
      "clave": "S1-01",
      "titulo": "Andamiaje del repositorio",
      "cuerpo": "## Contexto\\n...\\n## Secciones de spec\\n- §5.2\\n## Criterios de aceptación\\n- [ ] ...",
      "etiquetas": ["frontend", "tipo:chore"],
      "depende_de": [],                      # claves de otros issues del mismo archivo
      "tamano": "S",                         # S | M | L
      "numero": null                         # lo completa este script
    }
  ]
}

Todas las operaciones son idempotentes (se pueden repetir sin duplicar).
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

ETIQUETAS_BASE = {
    "sprint-1": "1d76db", "sprint-2": "5319e7", "sprint-3": "0e8a16",
    "frontend": "c5def5", "backend": "bfd4f2", "bd": "d4c5f9", "fhir": "f9d0c4",
    "auditoria": "fef2c0", "docs": "0075ca", "devops": "006b75", "pruebas": "e4e669",
    "tipo:feature": "a2eeef", "tipo:bug": "d73a4a", "tipo:chore": "ededed",
    "tipo:decision": "fbca04", "prioridad:alta": "b60205",
}


def gh(*args: str, entrada: str | None = None, verificar: bool = True) -> str:
    r = subprocess.run(
        ["gh", *args], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", input=entrada
    )
    if verificar and r.returncode != 0:
        sys.exit(f"Error en gh {' '.join(args[:3])}: {r.stderr.strip()}")
    return r.stdout.strip()


def git(*args: str) -> str:
    r = subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip()


def cargar(ruta: str) -> dict:
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def guardar(ruta: str, datos: dict) -> None:
    Path(ruta).write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def repo() -> str:
    return json.loads(gh("repo", "view", "--json", "nameWithOwner"))["nameWithOwner"]


def orden_topologico(issues: list[dict]) -> list[dict]:
    por_clave = {i["clave"]: i for i in issues}
    visitado: set[str] = set()
    salida: list[dict] = []

    def visitar(clave: str, pila: tuple = ()) -> None:
        if clave in visitado:
            return
        if clave in pila:
            sys.exit(f"Dependencia circular: {' -> '.join(pila + (clave,))}")
        for dep in por_clave[clave].get("depende_de", []):
            if dep not in por_clave:
                sys.exit(f"{clave} depende de {dep}, que no existe en el archivo")
            visitar(dep, pila + (clave,))
        visitado.add(clave)
        salida.append(por_clave[clave])

    for i in issues:
        visitar(i["clave"])
    return salida


def asegurar_etiquetas(extra: set[str] = frozenset()) -> None:
    existentes = {e["name"] for e in json.loads(gh("label", "list", "--limit", "200", "--json", "name"))}
    for nombre in sorted(set(ETIQUETAS_BASE) | set(extra)):
        if nombre not in existentes:
            gh("label", "create", nombre, "--color", ETIQUETAS_BASE.get(nombre, "cccccc"))
            print(f"  etiqueta creada: {nombre}")


def asegurar_milestone(datos: dict) -> None:
    r = repo()
    existentes = json.loads(gh("api", f"repos/{r}/milestones?state=all&per_page=100"))
    if any(m["title"] == datos["milestone"] for m in existentes):
        return
    args = ["api", f"repos/{r}/milestones", "-f", f"title={datos['milestone']}",
            "-f", f"description=Sprint {datos['sprint']} — {datos.get('nombre', '')}"]
    if datos.get("fecha_limite"):
        args += ["-f", f"due_on={datos['fecha_limite']}T23:59:59Z"]
    gh(*args)
    print(f"  milestone creada: {datos['milestone']}")


def issues_existentes() -> dict[str, dict]:
    lista = json.loads(gh("issue", "list", "--state", "all", "--limit", "500", "--json", "number,title,state"))
    salida = {}
    for i in lista:
        if i["title"].startswith("[") and "]" in i["title"]:
            salida[i["title"][1:i["title"].index("]")]] = i
    return salida


def cmd_crear(ruta: str) -> None:
    datos = cargar(ruta)
    etiqueta_sprint = f"sprint-{datos['sprint']}"
    extra = {e for i in datos["issues"] for e in i.get("etiquetas", [])} | {etiqueta_sprint}
    asegurar_etiquetas(extra)
    asegurar_milestone(datos)
    existentes = issues_existentes()
    numeros: dict[str, int] = {}
    for issue in orden_topologico(datos["issues"]):
        clave = issue["clave"]
        if clave in existentes:
            numeros[clave] = existentes[clave]["number"]
            issue["numero"] = numeros[clave]
            continue
        deps = [f"#{numeros[d]}" for d in issue.get("depende_de", []) if d in numeros]
        cuerpo = issue["cuerpo"].rstrip() + "\n\n---\n"
        cuerpo += f"**Clave:** {clave} · **Tamaño:** {issue.get('tamano', '-')} · **Rama:** `{datos['rama']}`\n"
        if deps:
            cuerpo += f"**Depende de:** {', '.join(deps)}\n"
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
            f.write(cuerpo)
            archivo = f.name
        etiquetas = ",".join(sorted(set(issue.get("etiquetas", [])) | {etiqueta_sprint}))
        url = gh("issue", "create", "--title", f"[{clave}] {issue['titulo']}", "--body-file", archivo,
                 "--milestone", datos["milestone"], "--label", etiquetas)
        Path(archivo).unlink(missing_ok=True)
        numeros[clave] = int(url.rstrip("/").split("/")[-1])
        issue["numero"] = numeros[clave]
        print(f"  creado #{numeros[clave]} [{clave}] {issue['titulo']}")
    guardar(ruta, datos)
    cmd_tabla(ruta)


def estado_issue(numero: int) -> str:
    return json.loads(gh("issue", "view", str(numero), "--json", "state"))["state"]


def cmd_pendientes(ruta: str) -> None:
    datos = cargar(ruta)
    print("clave\tnumero\ttitulo")
    for i in orden_topologico(datos["issues"]):
        if i.get("numero") and estado_issue(i["numero"]) == "OPEN":
            print(f"{i['clave']}\t{i['numero']}\t{i['titulo']}")


def cmd_cerrar(ruta: str) -> None:
    datos = cargar(ruta)
    r = repo()
    carpeta = Path(ruta).parent / "evidencias"
    faltantes = []
    for i in orden_topologico(datos["issues"]):
        n = i.get("numero")
        if not n or estado_issue(n) == "CLOSED":
            continue
        evidencia = carpeta / f"issue-{n}.md"
        if not evidencia.exists():
            faltantes.append(f"#{n} [{i['clave']}]")
            continue
        commits = git("log", "--all", f"--grep=#{n}([^0-9]|$)", "-E", "--format=- [`%h`](https://github.com/" + r + "/commit/%H) %s")
        cuerpo = "## Evidencia de implementación\n\n" + evidencia.read_text(encoding="utf-8").strip()
        cuerpo += "\n\n### Commits\n" + (commits or "- (sin commits que referencien este issue)")
        cuerpo += f"\n\nInforme del sprint: `docs/sprints/sprint-{datos['sprint']}/INFORME.md` · Rama `{datos['rama']}`"
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
            f.write(cuerpo)
            archivo = f.name
        gh("issue", "comment", str(n), "--body-file", archivo)
        gh("issue", "close", str(n), "--reason", "completed")
        Path(archivo).unlink(missing_ok=True)
        print(f"  cerrado #{n} [{i['clave']}] con evidencia")
    if faltantes:
        sys.exit("Sin evidencia (no se cerraron): " + ", ".join(faltantes))


def cmd_tabla(ruta: str) -> None:
    datos = cargar(ruta)
    print(f"\n| Clave | # | Título | Depende de |\n|---|---|---|---|")
    for i in orden_topologico(datos["issues"]):
        print(f"| {i['clave']} | {i.get('numero') or '-'} | {i['titulo']} | {', '.join(i.get('depende_de', [])) or '-'} |")


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    accion = sys.argv[1]
    if accion == "etiquetas":
        asegurar_etiquetas()
        return
    if len(sys.argv) < 3:
        sys.exit("Falta la ruta a issues.json")
    {"crear": cmd_crear, "pendientes": cmd_pendientes, "cerrar": cmd_cerrar, "tabla": cmd_tabla}[accion](sys.argv[2])


if __name__ == "__main__":
    main()
