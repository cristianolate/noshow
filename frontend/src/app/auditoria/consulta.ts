import type { AccionAuditoria, ConsultaAuditoria } from '../core/modelos';

export interface FiltrosAuditoria {
  desde?: string | null;
  hasta?: string | null;
  usuario_id?: string | null;
  paciente_id?: string | null;
  accion?: AccionAuditoria | '' | null;
}

export const TAMANO_PAGINA = 50;

export const ACCIONES: { valor: AccionAuditoria; etiqueta: string }[] = [
  { valor: 'C', etiqueta: 'Creación' },
  { valor: 'R', etiqueta: 'Lectura' },
  { valor: 'U', etiqueta: 'Actualización' },
  { valor: 'D', etiqueta: 'Eliminación' },
  { valor: 'E', etiqueta: 'Ejecución' },
];

export function etiquetaAccion(a: AccionAuditoria): string {
  return ACCIONES.find((x) => x.valor === a)?.etiqueta ?? a;
}

/** Parámetros de GET /api/auditoria (§10.12): omite vacíos. */
export function construirConsultaAuditoria(f: FiltrosAuditoria, pagina: number, tamano: number): ConsultaAuditoria {
  const c: ConsultaAuditoria = {};
  if (f.desde) c.desde = f.desde;
  if (f.hasta) c.hasta = f.hasta;
  const usuario = Number(f.usuario_id?.trim());
  if (f.usuario_id?.trim() && Number.isInteger(usuario)) c.usuario_id = usuario;
  const paciente = f.paciente_id?.trim();
  if (paciente) c.paciente_id = paciente;
  if (f.accion) c.accion = f.accion;
  c.pagina = pagina;
  c.tamano = tamano;
  return c;
}
