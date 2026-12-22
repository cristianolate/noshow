import { TestBed } from '@angular/core/testing';

import type { EstadoCita, Oferta } from '../core/modelos';

import { BarraFiltrosComponent } from './barra-filtros.component';
import { ChipsEstadoComponent } from './chips-estado.component';
import { EstadoChipComponent, ESTADOS_CITA, infoEstado } from './estado-chip.component';
import { EstadoVistaComponent } from './estado-vista.component';
import { FiltroFechasComponent } from './filtro-fechas.component';
import { KpiCardComponent } from './kpi-card.component';
import { RiesgoBadgeComponent, textoRiesgo } from './riesgo-badge.component';
import { TablaOfertasComponent } from './tabla-ofertas.component';

describe('estado-chip (§14.6)', () => {
  const esperado: Record<EstadoCita, [string, string]> = {
    agendada: ['Agendada', 'medium'],
    confirmada: ['Confirmada', 'primary'],
    llego: ['Llegó', 'tertiary'],
    atendida: ['Atendida', 'success'],
    cancelada: ['Cancelada', 'dark'],
    no_asistio: ['No asistió', 'danger'],
  };
  it('mapea etiqueta y color de los 6 estados', () => {
    expect(ESTADOS_CITA.length).toBe(6);
    for (const e of ESTADOS_CITA) {
      expect([infoEstado(e).etiqueta, infoEstado(e).color]).toEqual(esperado[e]);
    }
  });
  it('renderiza la etiqueta y el color', async () => {
    const f = TestBed.createComponent(EstadoChipComponent);
    f.componentRef.setInput('estado', 'no_asistio');
    await f.whenStable();
    const chip = f.nativeElement.querySelector('ion-chip') as HTMLElement;
    expect(chip.textContent?.trim()).toBe('No asistió');
    expect((chip as HTMLIonChipElement).color).toBe('danger');
  });
});

describe('riesgo-badge', () => {
  const riesgo = {
    en_riesgo: true,
    inasistencias_90d: 2,
    fechas: ['2026-10-05', '2026-11-20'],
    fecha_referencia: '2026-12-16',
  };
  it('texto del tooltip con fechas dd-mm-aaaa', () => {
    expect(textoRiesgo(riesgo)).toBe('2 inasistencias en 90 días: 05-10-2026, 20-11-2026');
    expect(textoRiesgo({ ...riesgo, inasistencias_90d: 1, fechas: ['2026-10-05'] })).toBe(
      '1 inasistencia en 90 días: 05-10-2026',
    );
  });
  it('solo se muestra si en_riesgo', async () => {
    const f = TestBed.createComponent(RiesgoBadgeComponent);
    f.componentRef.setInput('riesgo', { ...riesgo, en_riesgo: false });
    await f.whenStable();
    expect(f.nativeElement.querySelector('[data-testid="riesgo-badge"]')).toBeNull();
    f.componentRef.setInput('riesgo', riesgo);
    await f.whenStable();
    const el = f.nativeElement.querySelector('[data-testid="riesgo-badge"]') as HTMLElement;
    expect(el.getAttribute('title')).toBe('2 inasistencias en 90 días: 05-10-2026, 20-11-2026');
  });
});

describe('tabla-ofertas', () => {
  const oferta: Oferta = {
    oferta_id: 1,
    cupo_id: 3,
    paciente_id: 'PAC-001',
    lista_espera_id: 5,
    orden_en_cupo: 1,
    prioridad: 'Alta',
    fecha_ingreso: '2026-01-10',
    motivo: 'Prioridad Alta',
    ofrecida_en: '2026-12-16T13:00:00Z',
    ofrecida_por: { usuario_id: 1, nombre: 'Carolina Muñoz' },
    respuesta: 'rechaza',
    respondida_en: '2026-12-16T13:05:00Z',
    respondida_por: { usuario_id: 1, nombre: 'Carolina Muñoz' },
    observacion: 'No puede',
  };
  it('renderiza una fila por oferta y mensaje vacío', async () => {
    const f = TestBed.createComponent(TablaOfertasComponent);
    f.componentRef.setInput('ofertas', [oferta, { ...oferta, oferta_id: 2, orden_en_cupo: 2 }]);
    await f.whenStable();
    expect(f.nativeElement.querySelectorAll('[data-testid="fila-oferta"]').length).toBe(2);
    expect(f.nativeElement.textContent).toContain('PAC-001');
    expect(f.nativeElement.textContent).toContain('16-12-2026 10:00');
    f.componentRef.setInput('ofertas', []);
    await f.whenStable();
    expect(f.nativeElement.textContent).toContain('Sin ofertas');
  });
});

describe('kpi-card y filtro-fechas', () => {
  it('kpi-card muestra título y valor', async () => {
    const f = TestBed.createComponent(KpiCardComponent);
    f.componentRef.setInput('titulo', 'Cupos recuperados');
    f.componentRef.setInput('valor', 12);
    await f.whenStable();
    expect(f.nativeElement.textContent).toContain('Cupos recuperados');
    expect(f.nativeElement.textContent).toContain('12');
  });
  it('filtro-fechas emite el rango', async () => {
    const f = TestBed.createComponent(FiltroFechasComponent);
    const emitidos: unknown[] = [];
    f.componentInstance.cambio.subscribe((v) => emitidos.push(v));
    f.componentInstance.fijarDesde('2026-12-01');
    f.componentInstance.fijarHasta('2026-12-16');
    expect(emitidos.at(-1)).toEqual({ desde: '2026-12-01', hasta: '2026-12-16' });
  });
});

describe('chips-estado', () => {
  it('muestra contador, aria-pressed y emite al alternar', async () => {
    const f = TestBed.createComponent(ChipsEstadoComponent);
    f.componentRef.setInput('conteos', { atendida: 39, agendada: 2 });
    f.componentRef.setInput('activos', new Set<EstadoCita>(['atendida']));
    await f.whenStable();
    const el = f.nativeElement as HTMLElement;
    expect(el.querySelector('[data-testid="filtro-estados"]')).not.toBeNull();
    const at = el.querySelector('[data-testid="filtro-atendida"]') as HTMLElement;
    expect(at.textContent?.trim()).toBe('Atendida 39');
    expect(at.getAttribute('aria-pressed')).toBe('true');
    const ag = el.querySelector('[data-testid="filtro-agendada"]') as HTMLElement;
    expect(ag.getAttribute('aria-pressed')).toBe('false');
    expect((el.querySelector('[data-testid="filtro-llego"]') as HTMLElement).textContent?.trim()).toBe('Llegó 0');
    const emitidos: EstadoCita[] = [];
    f.componentInstance.alternar.subscribe((e) => emitidos.push(e));
    ag.click();
    expect(emitidos).toEqual(['agendada']);
  });
});

describe('barra-filtros', () => {
  it('desktop: una fila con «Limpiar»', async () => {
    const f = TestBed.createComponent(BarraFiltrosComponent);
    f.componentInstance.movil.set(false);
    let limpiados = 0;
    f.componentInstance.limpiar.subscribe(() => limpiados++);
    await f.whenStable();
    const el = f.nativeElement as HTMLElement;
    expect(el.querySelector('[data-testid="barra-filtros"]')).not.toBeNull();
    expect(el.querySelector('[data-testid="abrir-filtros"]')).toBeNull();
    (el.querySelector('[data-testid="limpiar-filtros"]') as HTMLElement).click();
    expect(limpiados).toBe(1);
  });
  it('móvil: botón «Filtros (n)»', async () => {
    const f = TestBed.createComponent(BarraFiltrosComponent);
    f.componentInstance.movil.set(true);
    f.componentRef.setInput('activos', 2);
    await f.whenStable();
    const el = f.nativeElement as HTMLElement;
    expect(el.querySelector('[data-testid="barra-filtros"]')).toBeNull();
    expect(el.querySelector('[data-testid="abrir-filtros"]')?.textContent).toContain('Filtros (2)');
    (el.querySelector('[data-testid="abrir-filtros"]') as HTMLElement).click();
    expect(f.componentInstance.abierto()).toBe(true);
  });
});

describe('estado-vista', () => {
  it('cargando, vacío, error con Reintentar', async () => {
    const f = TestBed.createComponent(EstadoVistaComponent);
    const el = f.nativeElement as HTMLElement;
    f.componentRef.setInput('estado', 'cargando');
    await f.whenStable();
    expect(el.querySelector('[data-testid="estado-cargando"]')).not.toBeNull();
    f.componentRef.setInput('estado', 'vacio');
    await f.whenStable();
    expect(el.querySelector('[data-testid="estado-vacio"]')).not.toBeNull();
    f.componentRef.setInput('estado', 'error');
    await f.whenStable();
    let n = 0;
    f.componentInstance.reintentar.subscribe(() => n++);
    (el.querySelector('[data-testid="reintentar"]') as HTMLElement).click();
    expect(n).toBe(1);
  });
});
