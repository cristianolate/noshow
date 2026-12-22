import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { routes } from '../app.routes';
import { ApiService } from '../core/api.service';
import type { PanelResumen, SerieDiariaItem } from '../core/modelos';

import {
  PALETA,
  construirConsultaPanel,
  datosCausas,
  datosSerieDiaria,
  horasDesdeMinutos,
  porcentaje,
} from './formato';
import { PanelPage } from './panel.page';

function resumen(tasaRec: number | null, tasaPer: number | null, recuperados = 1): PanelResumen {
  return {
    filtros: { desde: '2026-12-15', hasta: '2026-12-17', centro_id: null, especialidad_codigo: null },
    kpis: {
      citas_programadas: 150,
      citas_recuperadas: recuperados,
      atendidas: 60,
      cancelaciones: 12,
      cancelaciones_con_cupo: 7,
      cancelaciones_tardias: 5,
      cancelaciones_sin_registro: 3,
      no_asistio: 14,
      cupos_liberados: 7,
      cupos_recuperados: recuperados,
      cupos_perdidos: 2,
      cupos_en_curso: 1,
      tasa_recuperacion: tasaRec,
      horas_perdidas: 21,
      minutos_perdidos: 630,
      tasa_perdida: tasaPer,
    },
    causas_perdida: [{ causa: 'no_asistio', etiqueta: 'No asistió', cantidad: 14, minutos: 420 }],
    motivos_cancelacion: [{ motivo: 'enfermedad', etiqueta: 'Enfermedad', cantidad: 4 }],
    ofertas: {
      total: 15,
      acepta: 4,
      rechaza: 6,
      no_contesta: 4,
      expirada: 0,
      pendiente: 1,
      promedio_ofertas_por_cupo_recuperado: 2.25,
    },
    por_especialidad: [
      {
        especialidad: { codigo: '101', glosa: 'Cardiología' },
        citas_programadas: 30,
        no_asistio: 3,
        cupos_liberados: 2,
        cupos_recuperados: 1,
        tasa_recuperacion: 0.5,
      },
    ],
  } as unknown as PanelResumen;
}

const SERIE: SerieDiariaItem[] = [
  { fecha: '2026-12-16', liberados: 3, recuperados: 2, perdidos: 1, no_asistio: 5 },
  { fecha: '2026-12-17', liberados: 0, recuperados: 0, perdidos: 0, no_asistio: 0 },
];

function montar(res: PanelResumen) {
  const obtenerPanelResumen = vi.fn().mockReturnValue(of(res));
  const obtenerPanelSerieDiaria = vi.fn().mockReturnValue(of(SERIE));
  TestBed.configureTestingModule({
    providers: [
      provideRouter([]),
      {
        provide: ApiService,
        useValue: {
          obtenerPanelResumen,
          obtenerPanelSerieDiaria,
          obtenerCatalogos: () => of({ centros: [], especialidades: [] }),
          listarOfertas: () => of({ total: 0, pagina: 1, tamano: 20, items: [] }),
        },
      },
    ],
  });
  const f = TestBed.createComponent(PanelPage);
  f.detectChanges();
  return { f, obtenerPanelResumen, obtenerPanelSerieDiaria };
}

describe('formato del panel', () => {
  it('porcentajes con coma y null como «—»', () => {
    expect(porcentaje(0.571)).toBe('57,1 %');
    expect(porcentaje(0.14)).toBe('14 %');
    expect(porcentaje(0)).toBe('0 %');
    expect(porcentaje(null)).toBe('—');
    expect(horasDesdeMinutos(630)).toBe('10,5 h');
  });

  it('construye la consulta omitiendo vacíos', () => {
    expect(
      construirConsultaPanel({ desde: '2026-12-15', hasta: null, centro_id: '', especialidad_codigo: '101' }),
    ).toEqual({
      desde: '2026-12-15',
      especialidad_codigo: '101',
    });
  });

  it('datos de gráficos: series liberados/recuperados/perdidos y causas', () => {
    const d = datosSerieDiaria(SERIE);
    expect(d.labels).toEqual(['16-12', '17-12']);
    expect(d.datasets.map((x) => x.label)).toEqual(['Liberados', 'Recuperados', 'Perdidos']);
    expect(d.datasets[1].data).toEqual([2, 0]);
    expect(datosCausas(resumen(0, 0).causas_perdida).datasets[0].data).toEqual([14]);
  });

  it('los gráficos usan la paleta del tema y no colores propios de Ionic', () => {
    const d = datosSerieDiaria(SERIE);
    expect(d.datasets.map((x) => x.backgroundColor)).toEqual([PALETA.secundario, PALETA.terciario, PALETA.alerta]);
    expect(datosCausas(resumen(0, 0).causas_perdida).datasets[0].backgroundColor).toBe(PALETA.primario);
  });
});

describe('PanelPage', () => {
  it('muestra KPI, línea base, tabla por especialidad y gráficos', () => {
    const { f } = montar(resumen(0.571, 0.14, 1));
    const el = f.nativeElement as HTMLElement;
    const valores = Array.from(el.querySelectorAll('[data-testid="kpi-valor"]')).map((x) => x.textContent?.trim());
    expect(valores).toEqual(['7', '1', '57,1 %', '21', '14 %', '3']);
    expect(el.querySelector('.kpi-grid')?.querySelectorAll('[data-testid="kpi-card"]').length).toBe(6);
    expect(el.querySelector('.graficos')).not.toBeNull();
    expect(el.textContent).toContain('línea base ~20 %');
    expect(el.querySelectorAll('[data-testid="fila-especialidad"]').length).toBe(1);
    expect(el.querySelector('[data-testid="grafico-dias"]')).not.toBeNull();
    expect(el.querySelector('[data-testid="grafico-causas"]')).not.toBeNull();
    for (const id of ['grafico-dias', 'grafico-causas']) {
      const c = el.querySelector(`[data-testid='${id}']`);
      expect(c?.getAttribute('role')).toBe('img');
      expect(c?.getAttribute('aria-label')).toBeTruthy();
    }
    expect(el.querySelector('[data-testid="ver-historial"]')?.getAttribute('href')).toBe('/historial');
  });

  it('tasas null se muestran «—»', () => {
    const { f } = montar(resumen(null, null, 0));
    const valores = Array.from((f.nativeElement as HTMLElement).querySelectorAll('[data-testid="kpi-valor"]')).map(
      (x) => x.textContent?.trim(),
    );
    expect(valores[2]).toBe('—');
    expect(valores[4]).toBe('—');
  });

  it('al cambiar filtros recalcula con la nueva consulta', () => {
    const { f, obtenerPanelResumen, obtenerPanelSerieDiaria } = montar(resumen(0.5, 0.1));
    f.componentInstance.cambiarFechas({ desde: '2026-12-16', hasta: '2026-12-17' });
    f.componentInstance.fijar('especialidad_codigo', '101');
    expect(obtenerPanelResumen).toHaveBeenLastCalledWith({
      desde: '2026-12-16',
      hasta: '2026-12-17',
      especialidad_codigo: '101',
    });
    expect(obtenerPanelSerieDiaria).toHaveBeenCalledTimes(3);
  });
});

describe('ruta /panel', () => {
  it('solo jefa (guard de rol)', () => {
    const hijos = routes.find((r) => r.path === '')?.children ?? [];
    const r = hijos.find((x) => x.path === 'panel');
    expect(r?.data?.['roles']).toEqual(['jefa']);
    expect(r?.canActivate?.length).toBe(1);
  });
});
