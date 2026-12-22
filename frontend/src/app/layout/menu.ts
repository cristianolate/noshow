import type { RolUsuario } from '../core/modelos';

export interface OpcionMenu {
  titulo: string;
  /** Título de la barra superior cuando difiere del texto del menú. */
  tituloPagina?: string;
  ruta: string;
  icono: string;
  roles: RolUsuario[];
}

export const PIE_FIJO = 'Datos 100 % ficticios · Prototipo sin autenticación real · API FHIR R4: /api/fhir/metadata';

const OPCIONES: OpcionMenu[] = [
  { titulo: 'Agenda', ruta: '/agenda', icono: 'calendar-outline', roles: ['secretaria', 'jefa'] },
  {
    titulo: 'Recordatorios',
    tituloPagina: 'Recordatorios priorizados',
    ruta: '/recordatorios',
    icono: 'notifications-outline',
    roles: ['secretaria'],
  },
  { titulo: 'Historial de ofertas', ruta: '/historial', icono: 'time-outline', roles: ['secretaria', 'jefa'] },
  { titulo: 'Panel', tituloPagina: 'Panel de la jefa', ruta: '/panel', icono: 'stats-chart-outline', roles: ['jefa'] },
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

export const CLAVE_MENU = 'noshow.menu';
/** Desde este ancho el menú parte expandido; entre 768 y 991 px parte solo con íconos (§23). */
export const ANCHO_MENU_EXPANDIDO = 992;

/** Lee la preferencia del menú; `null` si no hay o `localStorage` falla. */
export function leerPreferenciaMenu(): 'colapsado' | 'expandido' | null {
  try {
    const v = localStorage.getItem(CLAVE_MENU);
    return v === 'colapsado' || v === 'expandido' ? v : null;
  } catch {
    return null;
  }
}

export function guardarPreferenciaMenu(estado: 'colapsado' | 'expandido'): void {
  try {
    localStorage.setItem(CLAVE_MENU, estado);
  } catch {
    /* sin almacenamiento: el menú sigue funcionando, solo no se recuerda */
  }
}

/** Estado inicial: la preferencia guardada o, si no hay, según el ancho de la ventana. */
export function menuColapsadoInicial(ancho: number = globalThis.innerWidth ?? ANCHO_MENU_EXPANDIDO): boolean {
  const pref = leerPreferenciaMenu();
  if (pref) return pref === 'colapsado';
  return ancho < ANCHO_MENU_EXPANDIDO;
}
