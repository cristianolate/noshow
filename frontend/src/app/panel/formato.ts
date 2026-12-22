import type { ChartData } from 'chart.js';

import type { CausaPerdidaItem, ConsultaPanel, SerieDiariaItem } from '../core/modelos';

export const LINEA_BASE = 'línea base ~20 %';

/** Fracción (0–1) a porcentaje con coma decimal de es-CL; `null` se muestra «—» (§12). */
export function porcentaje(valor: number | null | undefined): string {
  if (valor === null || valor === undefined) return '—';
  const pct = valor * 100;
  const txt = new Intl.NumberFormat('es-CL', { maximumFractionDigits: 1 }).format(pct);
  return `${txt} %`;
}

/** Horas a partir de minutos, con una decimal («10,5 h»). */
export function horasDesdeMinutos(minutos: number): string {
  return `${new Intl.NumberFormat('es-CL', { maximumFractionDigits: 1 }).format(minutos / 60)} h`;
}

export interface FiltrosPanelUi {
  desde?: string | null;
  hasta?: string | null;
  centro_id?: string | null;
  especialidad_codigo?: string | null;
}

/** Parámetros de GET /api/panel/* omitiendo vacíos. */
export function construirConsultaPanel(f: FiltrosPanelUi): ConsultaPanel {
  const c: ConsultaPanel = {};
  if (f.desde) c.desde = f.desde;
  if (f.hasta) c.hasta = f.hasta;
  if (f.centro_id) c.centro_id = f.centro_id;
  if (f.especialidad_codigo) c.especialidad_codigo = f.especialidad_codigo;
  return c;
}

/** Colores de los gráficos: los mismos de `theme/variables.scss` (Chart.js no resuelve variables CSS). */
export const PALETA = {
  primario: '#671e75',
  secundario: '#1f66c1',
  terciario: '#0f766e',
  alerta: '#b45309',
} as const;

export function datosSerieDiaria(serie: SerieDiariaItem[]): ChartData<'bar'> {
  return {
    labels: serie.map((s) => s.fecha.slice(8, 10) + '-' + s.fecha.slice(5, 7)),
    datasets: [
      { label: 'Liberados', data: serie.map((s) => s.liberados), backgroundColor: PALETA.secundario },
      { label: 'Recuperados', data: serie.map((s) => s.recuperados), backgroundColor: PALETA.terciario },
      { label: 'Perdidos', data: serie.map((s) => s.perdidos), backgroundColor: PALETA.alerta },
    ],
  };
}

export function datosCausas(causas: CausaPerdidaItem[]): ChartData<'bar'> {
  return {
    labels: causas.map((c) => c.etiqueta),
    datasets: [{ label: 'Cantidad', data: causas.map((c) => c.cantidad), backgroundColor: PALETA.primario }],
  };
}
