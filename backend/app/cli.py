"""CLI (Typer): `importar --dir ../data [--reset]` y `reloj --fijar <ISO> | --reiniciar`."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Annotated

import typer
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.db import engine
from app.importador.importar import ErrorImportacion, importar_datos, resumen
from app.reloj import guardar_offset, leer_offset

app = typer.Typer(help="Utilidades de noshow", no_args_is_help=True)


@app.command("importar")
def importar(
    dir: Annotated[Path, typer.Option("--dir", help="Carpeta con los CSV")] = Path("../data"),
    reset: Annotated[
        bool, typer.Option("--reset", help="downgrade base + upgrade head antes")
    ] = False,
) -> None:
    """Importa los CSV de `--dir` (§6.5) y deja el reloj en RELOJ_INICIAL."""
    try:
        reporte = importar_datos(dir, reset=reset)
    except ErrorImportacion as e:
        typer.echo(f"ERROR: {e}", err=True)
        raise typer.Exit(1) from e
    typer.echo(resumen(reporte))
    typer.echo(f"Reporte: {dir / 'reporte_importacion.json'}")


@app.command("reloj")
def reloj(
    fijar: str = typer.Option(
        None, "--fijar", help="Instante ISO con zona, p. ej. 2026-12-16T09:30:00-03:00"
    ),
    reiniciar: bool = typer.Option(False, "--reiniciar", help="Vuelve a RELOJ_INICIAL"),
) -> None:
    """Fija o reinicia el reloj simulado (offset en `configuracion`)."""
    if bool(fijar) == reiniciar:
        typer.echo("ERROR: indica exactamente una opción: --fijar <ISO> o --reiniciar", err=True)
        raise typer.Exit(2)
    if fijar:
        try:
            ahora = datetime.fromisoformat(fijar)
        except ValueError as e:
            typer.echo(f"ERROR: fecha no válida: {fijar!r}", err=True)
            raise typer.Exit(2) from e
        if ahora.tzinfo is None:
            typer.echo("ERROR: el instante debe incluir zona horaria (p. ej. -03:00)", err=True)
            raise typer.Exit(2)
    else:
        ahora = get_settings().reloj_inicial
    with sessionmaker(bind=engine)() as db:
        guardar_offset(db, ahora)
        db.commit()
        offset = leer_offset(db)
    typer.echo(f"Reloj fijado en {ahora.isoformat()} (offset {offset.total_seconds():.0f} s)")


if __name__ == "__main__":
    app()
