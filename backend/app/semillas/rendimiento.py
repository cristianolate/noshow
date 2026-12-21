"""Siembra de rendimiento (spec §14.5, §20): lista de espera grande con semilla fija.

Genera `n` pacientes con entrada activa en una especialidad/centro, `n` citas distribuidas
en 50 boxes (sin solapes, R6) y 1 cupo disponible. Datos 100 % ficticios (prefijo `PAC-R`).
"""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import delete, insert, select, text
from sqlalchemy.orm import Session

from app.modelos import Cita, Cupo, ListaEspera, Paciente, Profesional

ZONA = ZoneInfo("America/Santiago")
ESPECIALIDAD = "3"  # Cardiología (catálogo N231)
CENTRO = "CEN-01"
PROFESIONAL = "PRO-RENDIMIENTO"
PREFIJO = "PAC-R"
BOXES = 50
INICIO = datetime(2026, 12, 17, 8, 0, tzinfo=ZONA)
HORA_CUPO = datetime(2026, 12, 17, 9, 0, tzinfo=ZONA)


def limpiar_rendimiento(db: Session) -> None:
    """Borra la siembra previa (idempotencia de la CLI)."""
    pacientes = select(Paciente.paciente_id).where(Paciente.paciente_id.like(f"{PREFIJO}%"))
    db.execute(delete(Cupo).where(Cupo.cita_origen_id == "CIT-R-CUPO"))
    db.execute(delete(Cita).where(Cita.paciente_id.in_(pacientes)))
    db.execute(delete(ListaEspera).where(ListaEspera.paciente_id.in_(pacientes)))
    db.execute(delete(Paciente).where(Paciente.paciente_id.like(f"{PREFIJO}%")))


def sembrar_rendimiento(db: Session, n: int = 5000, semilla: int = 20261216) -> int:
    """Inserta la siembra y devuelve el `cupo_id` del cupo creado. No hace commit."""
    rng = random.Random(semilla)
    ids = [f"{PREFIJO}{i:05d}" for i in range(1, n + 1)] + [f"{PREFIJO}-CUPO"]
    db.execute(insert(Paciente), [{"paciente_id": p} for p in ids])
    if db.get(Profesional, PROFESIONAL) is None:
        db.add(Profesional(profesional_id=PROFESIONAL, centro_id=CENTRO))
        db.flush()
    base = date(2026, 12, 16)
    db.execute(
        insert(ListaEspera),
        [
            {
                "paciente_id": ids[i],
                "especialidad_codigo": ESPECIALIDAD,
                "centro_id": CENTRO,
                "prioridad": rng.choices(["Alta", "Media", "Baja"], weights=[2, 5, 3])[0],
                "fecha_ingreso": base - timedelta(days=rng.randint(1, 365)),
                "estado": "activa",
            }
            for i in range(n)
        ],
    )
    citas = []
    for i in range(n):
        k = i // BOXES  # franja dentro del box
        ini = INICIO + timedelta(days=k // 10, minutes=30 * (k % 10))
        citas.append(
            {
                "cita_id": f"CIT-R{i + 1:05d}",
                "centro_id": CENTRO,
                "profesional_id": PROFESIONAL,
                "box": f"BOX-R{i % BOXES:02d}",
                "especialidad_codigo": ESPECIALIDAD,
                "paciente_id": ids[i],
                "fecha_hora": ini,
                "duracion_min": 30,
                "fecha_hora_fin": ini + timedelta(minutes=30),
                "estado": "agendada",
            }
        )
    db.execute(insert(Cita), citas)
    fin = HORA_CUPO + timedelta(minutes=30)
    db.execute(
        insert(Cita),
        [
            {
                "cita_id": "CIT-R-CUPO",
                "centro_id": CENTRO,
                "profesional_id": PROFESIONAL,
                "box": "BOX-R-CUPO",
                "especialidad_codigo": ESPECIALIDAD,
                "paciente_id": ids[-1],
                "fecha_hora": HORA_CUPO,
                "duracion_min": 30,
                "fecha_hora_fin": fin,
                "estado": "cancelada",
            }
        ],
    )
    cupo = Cupo(
        cita_origen_id="CIT-R-CUPO",
        centro_id=CENTRO,
        profesional_id=PROFESIONAL,
        box="BOX-R-CUPO",
        especialidad_codigo=ESPECIALIDAD,
        fecha_hora=HORA_CUPO,
        fecha_hora_fin=fin,
        duracion_min=30,
        estado="disponible",
        liberado_en=HORA_CUPO - timedelta(hours=3),
    )
    db.add(cupo)
    db.flush()
    db.execute(text("ANALYZE lista_espera"))
    db.execute(text("ANALYZE cita"))
    return cupo.cupo_id
