"""Modelos ORM (un archivo por agregado). Importarlos aquí registra la metadata."""

from app.modelos.auditoria import EventoAuditoria
from app.modelos.base import Base
from app.modelos.catalogo import CatalogoN231, Especialidad
from app.modelos.centro import Centro
from app.modelos.cita import Cita, HistorialEstadoCita
from app.modelos.configuracion import Configuracion
from app.modelos.cupo import Cupo
from app.modelos.historial_asistencia import HistorialAsistencia
from app.modelos.lista_espera import ListaEspera
from app.modelos.oferta import Oferta
from app.modelos.paciente import Paciente
from app.modelos.profesional import Profesional
from app.modelos.recordatorio import Recordatorio
from app.modelos.usuario import Usuario

__all__ = [
    "Base",
    "CatalogoN231",
    "Centro",
    "Cita",
    "Configuracion",
    "Cupo",
    "Especialidad",
    "EventoAuditoria",
    "HistorialAsistencia",
    "HistorialEstadoCita",
    "ListaEspera",
    "Oferta",
    "Paciente",
    "Profesional",
    "Recordatorio",
    "Usuario",
]
