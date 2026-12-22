import type { Page, Route } from '@playwright/test';

/** Datos 100 % ficticios para las pruebas E2E con la API mockeada (`page.route`). */

export const SECRETARIA = { usuario_id: 1, nombre: 'Secretaria Demo', rol: 'secretaria', centro_id: 'CEN-01' };
export const JEFA = { usuario_id: 2, nombre: 'Jefa Demo', rol: 'jefa', centro_id: null };

const ESPECIALIDAD = { codigo: '1101', glosa: 'Cardiología' };
const SIN_RIESGO = { en_riesgo: false, inasistencias_90d: 0, fechas: [], fecha_referencia: '2026-12-16' };
const EN_RIESGO = {
  en_riesgo: true,
  inasistencias_90d: 2,
  fechas: ['2026-10-05', '2026-11-20'],
  fecha_referencia: '2026-12-16',
};

const ESTADOS_ACCIONES: Record<string, string[]> = {
  agendada: ['confirmada', 'cancelada'],
  confirmada: ['llego', 'cancelada'],
  llego: ['atendida'],
  atendida: [],
  cancelada: [],
  no_asistio: [],
};

function cita(n: number, estado: string, extra: Record<string, unknown> = {}) {
  const id = `CIT-${String(n).padStart(4, '0')}`;
  const hora = String(8 + (n % 8)).padStart(2, '0');
  return {
    cita_id: id,
    fecha_hora: `2026-12-16T${hora}:00:00`,
    fecha_hora_fin: `2026-12-16T${hora}:30:00`,
    duracion_min: 30,
    profesional_id: 'PRO-001',
    box: `BOX-${(n % 3) + 1}`,
    centro_id: 'CEN-01',
    especialidad: ESPECIALIDAD,
    tipo_consulta: { codigo: '01', glosa: 'Control' },
    paciente: { paciente_id: `PAC-${String(n).padStart(3, '0')}`, tipo_identificador: null },
    estado,
    origen: 'importada',
    riesgo_inasistencia: n % 4 === 0 ? EN_RIESGO : SIN_RIESGO,
    acciones_permitidas: ESTADOS_ACCIONES[estado] ?? [],
    cupo: null,
    ...extra,
  };
}

const ESTADOS_AGENDA = [
  'agendada',
  'confirmada',
  'llego',
  'atendida',
  'cancelada',
  'no_asistio',
  'agendada',
  'confirmada',
];
const CITAS = ESTADOS_AGENDA.map((e, i) =>
  cita(68 + i, e, e === 'cancelada' ? { cupo: { cupo_id: 7, estado: 'disponible' } } : {}),
);

const AGENDA = {
  fecha: '2026-12-16',
  centro_id: 'CEN-01',
  agrupado_por: 'profesional',
  ahora: '2026-12-16T12:00:00',
  fecha_referencia: '2026-12-16',
  resumen: {
    total: CITAS.length,
    por_estado: { agendada: 2, confirmada: 2, llego: 1, atendida: 1, cancelada: 1, no_asistio: 1 },
    cupos_abiertos: 1,
    pacientes_en_riesgo: 2,
  },
  grupos: [
    { clave: 'PRO-001', etiqueta: 'PRO-001', citas: CITAS.slice(0, 4) },
    { clave: 'PRO-002', etiqueta: 'PRO-002', citas: CITAS.slice(4) },
  ],
};

const CATALOGOS = {
  centros: [
    {
      centro_id: 'CEN-01',
      nombre: 'Centro Ficticio Norte',
      codigo_deis: '000001',
      region: { codigo: '13', glosa: 'Metropolitana' },
      comuna: { codigo: '13101', glosa: 'Santiago' },
    },
  ],
  especialidades: [ESPECIALIDAD, { codigo: '1102', glosa: 'Dermatología' }],
  estados_cita: ['agendada', 'confirmada', 'llego', 'atendida', 'cancelada', 'no_asistio'].map((valor) => ({
    valor,
    etiqueta: valor,
  })),
  motivos_cancelacion: [
    { valor: 'paciente_avisa', etiqueta: 'Paciente avisa' },
    { valor: 'otro', etiqueta: 'Otro' },
  ],
  fechas_con_agenda: ['2026-12-16', '2026-12-17'],
};

const CUPO = {
  cupo_id: 7,
  cita_origen_id: 'CIT-0072',
  fecha_hora: '2026-12-16T15:00:00',
  duracion_min: 30,
  profesional_id: 'PRO-001',
  box: 'BOX-2',
  especialidad: ESPECIALIDAD,
  estado: 'disponible',
  ofertas_realizadas: 0,
  oferta_pendiente: null,
};

const CANDIDATOS = ['PAC-014', 'PAC-022', 'PAC-031'].map((paciente_id, i) => ({
  posicion: i + 1,
  lista_espera_id: 100 + i,
  paciente_id,
  prioridad: ['Alta', 'Media', 'Baja'][i],
  fecha_ingreso: '2026-11-0' + (i + 1),
  dias_en_espera: 40 - i * 5,
  riesgo_inasistencia: i === 1 ? EN_RIESGO : SIN_RIESGO,
  motivo: 'Prioridad alta y más días en espera',
}));

const USUARIO_REF = { usuario_id: 1, nombre: 'Secretaria Demo' };

const OFERTAS = Array.from({ length: 6 }, (_, i) => ({
  oferta_id: i + 1,
  cupo_id: 7,
  paciente_id: `PAC-0${10 + i}`,
  lista_espera_id: 100 + i,
  orden_en_cupo: 1,
  prioridad: 'Alta',
  fecha_ingreso: '2026-11-01',
  motivo: 'Prioridad alta y más días en espera',
  ofrecida_en: '2026-12-15T10:00:00',
  ofrecida_por: USUARIO_REF,
  respuesta: ['acepta', 'rechaza', 'no_contesta'][i % 3],
  respondida_en: '2026-12-15T10:05:00',
  respondida_por: USUARIO_REF,
  observacion: null,
  cupo: {
    fecha_hora: '2026-12-16T15:00:00',
    profesional_id: 'PRO-001',
    box: 'BOX-2',
    especialidad: ESPECIALIDAD,
  },
}));

const KPIS = {
  citas_programadas: 120,
  citas_recuperadas: 9,
  atendidas: 80,
  cancelaciones: 18,
  cancelaciones_con_cupo: 12,
  cancelaciones_tardias: 3,
  cancelaciones_sin_registro: 3,
  no_asistio: 10,
  cupos_liberados: 20,
  cupos_recuperados: 9,
  cupos_perdidos: 7,
  cupos_en_curso: 4,
  tasa_recuperacion: 0.45,
  horas_perdidas: 3,
  minutos_perdidos: 210,
  tasa_perdida: 0.35,
};

const PANEL = {
  filtros: { desde: '2026-12-01', hasta: '2026-12-16', centro_id: null, especialidad_codigo: null },
  kpis: KPIS,
  causas_perdida: [
    { causa: 'no_asistio', etiqueta: 'No asistió', cantidad: 4, minutos: 120 },
    { causa: 'cancelacion_tardia', etiqueta: 'Cancelación tardía', cantidad: 3, minutos: 90 },
  ],
  motivos_cancelacion: [
    { motivo: 'paciente_avisa', etiqueta: 'Paciente avisa', cantidad: 8 },
    { motivo: 'otro', etiqueta: 'Otro', cantidad: 4 },
  ],
  ofertas: {
    total: 20,
    acepta: 9,
    rechaza: 5,
    no_contesta: 4,
    expirada: 1,
    pendiente: 1,
    promedio_ofertas_por_cupo_recuperado: 1.8,
  },
  por_especialidad: [
    {
      especialidad: ESPECIALIDAD,
      citas_programadas: 60,
      no_asistio: 5,
      cupos_liberados: 10,
      cupos_recuperados: 5,
      tasa_recuperacion: 0.5,
    },
    {
      especialidad: { codigo: '1102', glosa: 'Dermatología' },
      citas_programadas: 60,
      no_asistio: 5,
      cupos_liberados: 10,
      cupos_recuperados: 4,
      tasa_recuperacion: 0.4,
    },
  ],
};

const SERIE = Array.from({ length: 10 }, (_, i) => ({
  fecha: `2026-12-${String(i + 1).padStart(2, '0')}`,
  liberados: 2 + (i % 3),
  recuperados: 1 + (i % 2),
  perdidos: i % 2,
  no_asistio: i % 3,
}));

const RECORDATORIOS = CITAS.slice(0, 5).map((c, i) => ({
  ...c,
  estado: 'agendada',
  acciones_permitidas: ['confirmada', 'cancelada'],
  prioridad_recordatorio: 10 - i,
  motivo: 'Paciente con inasistencias previas',
  ultimo_recordatorio:
    i === 1 ? { resultado: 'no_contesta', registrado_en: '2026-12-16T09:00:00', usuario: USUARIO_REF } : null,
}));

const AUDITORIA = Array.from({ length: 8 }, (_, i) => ({
  id: i + 1,
  registrado_en: '2026-12-16T10:0' + i + ':00',
  momento_sistema: '2026-12-16T10:0' + i + ':00',
  usuario: USUARIO_REF,
  accion: ['C', 'R', 'U', 'E'][i % 4],
  interaccion: 'Consulta de agenda',
  metodo_http: 'GET',
  ruta: '/api/agenda',
  http_status: 200,
  resultado: 0,
  entidades: [
    { tipo: 'Cita', id: 'CIT-0068' },
    { tipo: 'Cita', id: 'CIT-0069' },
  ],
  entidades_truncadas: false,
}));

function json(route: Route, cuerpo: unknown): Promise<void> {
  return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(cuerpo) });
}

/** Responde toda la API con los fixtures; las escrituras devuelven 200 sin efecto. */
export async function mockearApi(page: Page): Promise<void> {
  await page.route('**/api/**', (route) => {
    const url = new URL(route.request().url());
    const ruta = url.pathname.replace(/^.*\/api/, '');
    const metodo = route.request().method();
    if (metodo !== 'GET') return json(route, {});
    if (ruta === '/usuarios') return json(route, [SECRETARIA, JEFA]);
    if (ruta === '/sistema/reloj')
      return json(route, {
        ahora: '2026-12-16T12:00:00',
        fecha_referencia: '2026-12-16',
        modo: 'simulado',
        editable: true,
      });
    if (ruta === '/catalogos') return json(route, CATALOGOS);
    if (ruta === '/agenda') return json(route, AGENDA);
    if (ruta === '/cupos') return json(route, [CUPO]);
    if (ruta === '/cupos/7') return json(route, { ...CUPO, ofertas: [], cita_recuperada: null });
    if (ruta === '/cupos/7/candidatos')
      return json(route, {
        cupo: CUPO,
        criterio_orden: 'Prioridad, luego fecha de ingreso',
        total_elegibles: 3,
        candidatos: CANDIDATOS,
        excluidos: [],
      });
    if (ruta === '/ofertas') return json(route, { total: OFERTAS.length, pagina: 1, tamano: 20, items: OFERTAS });
    if (ruta === '/ofertas/export.csv') return route.fulfill({ status: 200, contentType: 'text/csv', body: 'a,b\n' });
    if (ruta === '/panel/resumen') return json(route, PANEL);
    if (ruta === '/panel/serie-diaria') return json(route, SERIE);
    if (ruta === '/recordatorios') return json(route, RECORDATORIOS);
    if (ruta === '/auditoria') return json(route, { total: AUDITORIA.length, pagina: 1, tamano: 20, items: AUDITORIA });
    return route.fulfill({ status: 404, contentType: 'application/json', body: '{}' });
  });
}

/** Deja al usuario ya «seleccionado» y, si se pide, fija la preferencia del menú. */
export async function iniciarSesion(
  page: Page,
  usuario: typeof SECRETARIA | typeof JEFA | null,
  menu?: 'colapsado' | 'expandido',
): Promise<void> {
  await page.addInitScript(
    ([u, m]) => {
      if (u) localStorage.setItem('noshow.usuario', u);
      if (m) localStorage.setItem('noshow.menu', m);
    },
    [usuario ? JSON.stringify(usuario) : null, menu ?? null] as const,
  );
  await mockearApi(page);
}
