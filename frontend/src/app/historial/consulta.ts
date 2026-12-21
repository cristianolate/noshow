import type { ConsultaOfertas, RespuestaOferta } from '../core/modelos';

export interface FiltrosHistorial {
  desde?: string | null;
  hasta?: string | null;
  centro_id?: string | null;
  especialidad_codigo?: string | null;
  respuesta?: RespuestaOferta | '' | null;
  paciente_id?: string | null;
}

export const TAMANO_PAGINA = 50;

/** Parámetros de GET /api/ofertas (§10.10): omite vacíos; sin paginación para el CSV. */
export function construirConsulta(
  f: FiltrosHistorial,
  pagina: number,
  tamano: number,
  paginar = true,
): ConsultaOfertas {
  const c: ConsultaOfertas = {};
  if (f.desde) c.desde = f.desde;
  if (f.hasta) c.hasta = f.hasta;
  if (f.centro_id) c.centro_id = f.centro_id;
  if (f.especialidad_codigo) c.especialidad_codigo = f.especialidad_codigo;
  if (f.respuesta) c.respuesta = f.respuesta;
  const paciente = f.paciente_id?.trim();
  if (paciente) c.paciente_id = paciente;
  if (paginar) {
    c.pagina = pagina;
    c.tamano = tamano;
  }
  return c;
}

/** XHR de texto descarta el BOM; el archivo descargado debe llevarlo (§10.10). */
export function asegurarBom(csv: string): string {
  return csv.startsWith('\uFEFF') ? csv : '\uFEFF' + csv;
}

export function totalPaginas(total: number, tamano: number): number {
  return Math.max(1, Math.ceil(total / tamano));
}

/** Nombre del CSV exportado: `ofertas_AAAA-MM-DD.csv` con la fecha local del sistema. */
export function nombreExportacion(ahora: Date = new Date()): string {
  const dos = (n: number) => String(n).padStart(2, '0');
  return `ofertas_${ahora.getFullYear()}-${dos(ahora.getMonth() + 1)}-${dos(ahora.getDate())}.csv`;
}
