import type { RolUsuario } from '../core/modelos';

/** Paso del tour guiado (K5, D27). `selector` apunta a un elemento real; si no existe, el paso se muestra centrado. */
export interface PasoTour {
  ruta: string;
  selector?: string;
  titulo: string;
  descripcion: string;
}

const SECRETARIA: PasoTour[] = [
  {
    ruta: '/agenda',
    selector: '[data-testid="selector-fecha"]',
    titulo: 'Agenda del día',
    descripcion:
      'Elige la fecha y el centro. Con el reloj en 16-12 12:00, selecciona el 17-12 para ver las citas de mañana.',
  },
  {
    ruta: '/agenda',
    selector: '[data-cita="CIT-0068"]',
    titulo: 'Cancelar una cita',
    descripcion:
      'El 17-12 a las 10:00 está CIT-0068 (Cardiología). Pulsa «Cancelar», elige el motivo y confirma: la cita libera un cupo.',
  },
  {
    ruta: '/agenda',
    selector: '[data-testid="chip-cupo"]',
    titulo: 'Cupo liberado',
    descripcion: 'La cita cancelada muestra el chip «Cupo: disponible». Púlsalo para abrir el cupo.',
  },
  {
    ruta: '/agenda',
    selector: '[data-testid="tabla-candidatos"]',
    titulo: 'A quién ofrecer',
    descripcion:
      'En el cupo verás los candidatos ordenados con su motivo. PAC-022 rechaza y PAC-014 acepta: se crea una cita recuperada (REC).',
  },
  {
    ruta: '/agenda',
    selector: '[data-testid="ofrecer"]',
    titulo: 'Ofrecer el cupo',
    descripcion:
      'Pulsa «Ofrecer a …», registra la respuesta (Aceptó, Rechazó o No contestó) y el cupo pasa al siguiente.',
  },
  {
    ruta: '/historial',
    selector: '[data-testid="exportar-csv"]',
    titulo: 'Historial de ofertas',
    descripcion: 'Aquí queda cada oferta con su respuesta. Puedes filtrar y exportar el CSV.',
  },
];

const JEFA: PasoTour[] = [
  {
    ruta: '/panel',
    selector: '[data-testid="grafico-dias"]',
    titulo: 'Panel de la jefa',
    descripcion: 'Indicadores de cupos recuperados por día. Puedes filtrar por fechas, centro y especialidad.',
  },
  {
    ruta: '/panel',
    selector: '[data-testid="embudo"]',
    titulo: 'Embudo de recuperación',
    descripcion: 'Del cupo liberado a la cita recuperada, paso a paso.',
  },
  {
    ruta: '/panel',
    selector: '[data-testid="ver-historial"]',
    titulo: 'Ir al historial',
    descripcion: 'Desde el panel puedes abrir el historial completo de ofertas.',
  },
  {
    ruta: '/historial',
    selector: '[data-testid="filtro-respuesta"]',
    titulo: 'Historial de ofertas',
    descripcion: 'Filtra por centro, especialidad, respuesta o paciente, y revisa cada oferta.',
  },
  {
    ruta: '/historial',
    selector: '[data-testid="exportar-csv"]',
    titulo: 'Exportar',
    descripcion: 'Descarga el historial filtrado en CSV.',
  },
];

export function pasosTour(rol: RolUsuario): PasoTour[] {
  return rol === 'jefa' ? JEFA : SECRETARIA;
}
