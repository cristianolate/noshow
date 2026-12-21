import type { CupoDetalle, EstadoCupo, RolUsuario } from '../core/modelos';

const ESTADOS_CERRADOS: EstadoCupo[] = ['recuperado', 'expirado'];

/** Un cupo cerrado ya no admite ofertas ni respuestas (§8.4). */
export function cupoCerrado(estado: EstadoCupo): boolean {
  return ESTADOS_CERRADOS.includes(estado);
}

/** El cupo venció si su hora de inicio ya pasó respecto del reloj del sistema. */
export function cupoVencido(cupo: Pick<CupoDetalle, 'fecha_hora'>, ahora: string | null): boolean {
  return ahora !== null && Date.parse(cupo.fecha_hora) <= Date.parse(ahora);
}

/**
 * «Ofrecer a {PAC}» (§11.5): solo secretaria, con cupo disponible, sin oferta pendiente,
 * no vencido y con al menos un candidato.
 */
export function puedeOfrecer(
  cupo: Pick<CupoDetalle, 'estado' | 'oferta_pendiente' | 'fecha_hora'>,
  rol: RolUsuario | null,
  ahora: string | null,
  hayCandidato: boolean,
): boolean {
  return (
    rol === 'secretaria' &&
    hayCandidato &&
    cupo.estado === 'disponible' &&
    cupo.oferta_pendiente === null &&
    !cupoVencido(cupo, ahora)
  );
}

/** Botones Aceptó / Rechazó / No contestó: solo secretaria y con oferta pendiente en un cupo abierto. */
export function puedeResponder(
  cupo: Pick<CupoDetalle, 'estado' | 'oferta_pendiente'>,
  rol: RolUsuario | null,
): boolean {
  return rol === 'secretaria' && cupo.oferta_pendiente !== null && !cupoCerrado(cupo.estado);
}

/** Cuenta regresiva hasta la hora del cupo: «2 h 05 min», «45 min» o «Vencido». */
export function cuentaRegresiva(fechaHora: string, ahora: string | null): string {
  if (ahora === null) return '';
  const min = Math.floor((Date.parse(fechaHora) - Date.parse(ahora)) / 60_000);
  if (min <= 0) return 'Vencido';
  const h = Math.floor(min / 60);
  const m = min % 60;
  return h > 0 ? `${h} h ${String(m).padStart(2, '0')} min` : `${m} min`;
}
