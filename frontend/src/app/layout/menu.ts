import type { RolUsuario } from '../core/modelos';

export interface OpcionMenu {
  titulo: string;
  ruta: string;
  icono: string;
  roles: RolUsuario[];
}

export const PIE_FIJO = 'Datos 100 % ficticios · Prototipo sin autenticación real · API FHIR R4: /api/fhir/metadata';

const OPCIONES: OpcionMenu[] = [
  { titulo: 'Agenda', ruta: '/agenda', icono: 'calendar-outline', roles: ['secretaria', 'jefa'] },
  { titulo: 'Recordatorios', ruta: '/recordatorios', icono: 'notifications-outline', roles: ['secretaria'] },
  { titulo: 'Historial de ofertas', ruta: '/historial', icono: 'time-outline', roles: ['secretaria', 'jefa'] },
  { titulo: 'Panel', ruta: '/panel', icono: 'stats-chart-outline', roles: ['jefa'] },
  { titulo: 'Auditoría', ruta: '/auditoria', icono: 'shield-checkmark-outline', roles: ['jefa'] },
  {
    titulo: 'Cambiar usuario',
    ruta: '/seleccionar-usuario',
    icono: 'swap-horizontal-outline',
    roles: ['secretaria', 'jefa'],
  },
];

/** Opciones del menú lateral visibles para el rol (§11.3). */
export function opcionesMenu(rol: RolUsuario): OpcionMenu[] {
  return OPCIONES.filter((o) => o.roles.includes(rol));
}
