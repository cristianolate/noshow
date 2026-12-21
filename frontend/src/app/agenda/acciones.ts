import type { Cita, EstadoCita, RolUsuario, TransicionRespuesta } from '../core/modelos';

export interface BotonAccion {
  destino: EstadoCita;
  etiqueta: string;
  color: string;
}

const ETIQUETAS: Partial<Record<EstadoCita, { etiqueta: string; color: string }>> = {
  confirmada: { etiqueta: 'Confirmar', color: 'primary' },
  llego: { etiqueta: 'Llegó', color: 'tertiary' },
  atendida: { etiqueta: 'Atendida', color: 'success' },
  no_asistio: { etiqueta: 'No asistió', color: 'danger' },
  cancelada: { etiqueta: 'Cancelar', color: 'dark' },
};

/**
 * Botones de acción de una cita (§11.4): se generan exclusivamente desde `acciones_permitidas`.
 * La jefa no ve acciones; «No asistió» solo si `ahora >= fecha_hora`.
 */
export function botonesAccion(cita: Cita, ahora: string | null, rol: RolUsuario | null): BotonAccion[] {
  if (rol !== 'secretaria') return [];
  const t = ahora ? Date.parse(ahora) : NaN;
  return cita.acciones_permitidas.flatMap((destino) => {
    const info = ETIQUETAS[destino];
    if (!info) return [];
    if (destino === 'no_asistio' && !(t >= Date.parse(cita.fecha_hora))) return [];
    return [{ destino, ...info }];
  });
}

export interface AvisoTransicion {
  mensaje: string;
  color: 'success' | 'warning';
  /** Si existe, el toast ofrece navegar a `/cupos/{cupoId}`. */
  cupoId?: number;
}

/** Toast posterior a una transición (§11.4); `null` si no corresponde aviso. */
export function avisoTrasTransicion(r: TransicionRespuesta): AvisoTransicion | null {
  if (r.cupo_liberado && r.cupo) {
    return { mensaje: 'Cupo liberado. ¿Ofrecerlo ahora?', color: 'success', cupoId: r.cupo.cupo_id };
  }
  if (r.motivo_no_liberado === 'MENOS_DE_60_MIN') {
    return { mensaje: 'Cancelación con menos de 60 minutos: el cupo no se ofrece.', color: 'warning' };
  }
  return null;
}

/** Hora local de Santiago 'HH:mm' de un instante ISO. */
export function horaCl(iso: string): string {
  return new Intl.DateTimeFormat('es-CL', {
    timeZone: 'America/Santiago',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  }).format(new Date(iso));
}
