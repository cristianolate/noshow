"""Mapeo nombre real de columna del CSV -> campo interno (§6.2 punto 2).

Este es el ÚNICO módulo que conoce los nombres de columna de los archivos de `data/`.
El resto del importador trabaja con los campos internos.
"""

from __future__ import annotations

AGENDA = {
    "cita_id": "cita_id",
    "fecha_hora": "fecha_hora",
    "duracion_min": "duracion_min",
    "profesional_id": "profesional_id",
    "box": "box",
    "especialidad": "nombre_especialidad",
    "especialidad_codigo": "codigo_especialidad",
    "tipo_consulta_codigo": "codigo_tipo_consulta",
    "paciente_id": "paciente_id",
    "tipo_identificador": "codigo_tipo_identificador",
    "estado": "estado",
}

LISTA_ESPERA = {
    "paciente_id": "paciente_id",
    "tipo_identificador": "codigo_tipo_identificador",
    "especialidad": "nombre_especialidad",
    "especialidad_codigo": "codigo_especialidad",
    "prioridad": "prioridad",
    "fecha_ingreso": "fecha_ingreso",
    "centro_id": "centro_codigo",
}

CENTROS = {
    "centro_id": "centro_codigo",
    "nombre": "nombre",
    "codigo_deis": "codigo_deis",
    "region_codigo": "region_codigo",
    "comuna_codigo": "comuna_codigo",
}

HISTORIAL = {
    "paciente_id": "paciente_id",
    "fecha": "fecha",
    "estado_final": "estado_final",
}

# Listas oficiales NT N°231 (data/codigos_n231/*.csv): `Código;Valor`.
N231 = {"Código": "codigo", "Valor": "glosa"}

MAPEOS = {
    "agenda": AGENDA,
    "lista_espera": LISTA_ESPERA,
    "centros": CENTROS,
    "historial": HISTORIAL,
    "n231": N231,
}

# Archivos de lista oficial N231 -> clave del catálogo en catalogos_n231.json.
ARCHIVOS_N231 = {
    "especialidad": "especialidad-subespecialidad_medica_v1.0.0.csv",
    "tipo_consulta": "consulta_clinica_v1.0.0.csv",
    "tipo_identificador": "tipo_identificador_v1.0.0.csv",
    "region": "region_v1.0.0.csv",
    "comuna": "comuna_v1.0.0.csv",
}


def mapear_fila(archivo: str, fila: dict[str, str]) -> dict[str, str]:
    """Traduce una fila del CSV a campos internos; falla si falta una columna."""
    mapeo = MAPEOS[archivo]
    faltantes = [c for c in mapeo if c not in fila]
    if faltantes:
        raise KeyError(f"faltan columnas en {archivo}: {', '.join(faltantes)}")
    return {interno: fila[real] for real, interno in mapeo.items()}
