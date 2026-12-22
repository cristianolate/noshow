import { TestBed } from '@angular/core/testing';
import { of } from 'rxjs';

import { routes } from '../app.routes';
import { ApiService } from '../core/api.service';
import type { PaginaAuditoria } from '../core/modelos';

import { AuditoriaPage } from './auditoria.page';
import { construirConsultaAuditoria, etiquetaAccion } from './consulta';

describe('construirConsultaAuditoria', () => {
  it('omite vacíos y agrega paginación', () => {
    expect(construirConsultaAuditoria({ usuario_id: '', accion: '', paciente_id: ' ' }, 1, 50)).toEqual({
      pagina: 1,
      tamano: 50,
    });
  });
  it('incluye filtros informados con usuario numérico', () => {
    expect(
      construirConsultaAuditoria(
        { desde: '2026-12-01', hasta: '2026-12-16', usuario_id: '2', paciente_id: ' PAC-052 ', accion: 'R' },
        3,
        50,
      ),
    ).toEqual({
      desde: '2026-12-01',
      hasta: '2026-12-16',
      usuario_id: 2,
      paciente_id: 'PAC-052',
      accion: 'R',
      pagina: 3,
      tamano: 50,
    });
  });
  it('etiqueta las acciones', () => {
    expect(etiquetaAccion('R')).toBe('Lectura');
    expect(etiquetaAccion('E')).toBe('Ejecución');
  });
});

describe('AuditoriaPage', () => {
  it('consulta con paginación inicial y re-consulta al filtrar', () => {
    const pagina: PaginaAuditoria = { total: 0, pagina: 1, tamano: 50, items: [] };
    const listarAuditoria = vi.fn().mockReturnValue(of(pagina));
    TestBed.configureTestingModule({ providers: [{ provide: ApiService, useValue: { listarAuditoria } }] });
    const f = TestBed.createComponent(AuditoriaPage);
    f.detectChanges();
    expect(listarAuditoria).toHaveBeenCalledWith({ pagina: 1, tamano: 50 });
    f.componentInstance.fijar('accion', 'R');
    expect(listarAuditoria).toHaveBeenLastCalledWith({ accion: 'R', pagina: 1, tamano: 50 });
  });
});

describe('AuditoriaPage, fila de evento (UI-1)', () => {
  it('muestra el nombre del usuario, la fecha dd-mm-aaaa HH:mm y el conteo de entidades', () => {
    const pagina: PaginaAuditoria = {
      total: 2,
      pagina: 1,
      tamano: 50,
      items: [
        {
          id: 1,
          registrado_en: '2026-12-21T23:02:00Z',
          momento_sistema: '2026-12-16T12:00:00-03:00',
          usuario: { usuario_id: 3, nombre: 'María Jefa' },
          accion: 'R',
          interaccion: 'agenda',
          metodo_http: 'GET',
          ruta: '/api/agenda',
          http_status: 200,
          resultado: 0,
          entidades: [
            { tipo: 'Cita', id: 'CIT-1' },
            { tipo: 'Cita', id: 'CIT-2' },
          ],
          entidades_truncadas: false,
        },
        {
          id: 2,
          registrado_en: '2026-12-21T23:03:00Z',
          momento_sistema: '2026-12-16T12:00:00-03:00',
          usuario: null,
          accion: 'R',
          interaccion: 'usuarios',
          metodo_http: 'GET',
          ruta: '/api/usuarios',
          http_status: 200,
          resultado: 0,
          entidades: [],
          entidades_truncadas: false,
        },
      ],
    };
    TestBed.configureTestingModule({
      providers: [{ provide: ApiService, useValue: { listarAuditoria: vi.fn().mockReturnValue(of(pagina)) } }],
    });
    const f = TestBed.createComponent(AuditoriaPage);
    f.detectChanges();
    const filas = f.nativeElement.querySelectorAll('[data-testid="tabla-auditoria"] tbody tr');
    const celdas = (i: number) =>
      [...filas[i].querySelectorAll('td')].map((td) => (td as HTMLElement).textContent?.trim());
    expect(celdas(0)[0]).toBe('21-12-2026 20:02');
    expect(celdas(0)[1]).toBe('María Jefa');
    const det = filas[0].querySelector('details');
    expect(det?.querySelector('summary')?.textContent?.trim()).toBe('2 entidades');
    expect(det?.textContent).toContain('Cita/CIT-2');
    expect(celdas(1)[1]).toBe('—');
    expect(filas[1].querySelector('details')).toBeNull();
  });
});

describe('AuditoriaPage, rediseño (UI-7)', () => {
  function montar() {
    const pagina: PaginaAuditoria = {
      total: 1,
      pagina: 1,
      tamano: 50,
      items: [
        {
          id: 1,
          registrado_en: '2026-12-21T23:02:00Z',
          momento_sistema: '2026-12-16T12:00:00-03:00',
          usuario: { usuario_id: 3, nombre: 'María Jefa' },
          accion: 'R',
          interaccion: 'agenda',
          metodo_http: 'GET',
          ruta: '/api/agenda',
          http_status: 200,
          resultado: 0,
          entidades: [],
          entidades_truncadas: false,
        },
      ],
    };
    const listarAuditoria = vi.fn().mockReturnValue(of(pagina));
    TestBed.configureTestingModule({ providers: [{ provide: ApiService, useValue: { listarAuditoria } }] });
    const f = TestBed.createComponent(AuditoriaPage);
    f.detectChanges();
    return { f, listarAuditoria };
  }

  it('usa barra-filtros y tabla-datos con etiquetas por celda', () => {
    const { f } = montar();
    const el = f.nativeElement as HTMLElement;
    expect(el.querySelector('app-barra-filtros')).not.toBeNull();
    const tabla = el.querySelector('[data-testid="tabla-auditoria"]');
    expect(tabla?.classList.contains('tabla-datos')).toBe(true);
    const etiquetas = Array.from(tabla?.querySelectorAll('tbody tr td') ?? []).map((td) =>
      td.getAttribute('data-label'),
    );
    expect(etiquetas).toEqual(['Registrado', 'Usuario', 'Acción', 'Interacción', 'Ruta', 'Estado', 'Entidades']);
  });

  it('«Limpiar» quita los filtros y vuelve a consultar', () => {
    const { f, listarAuditoria } = montar();
    f.componentInstance.fijar('accion', 'R');
    f.componentInstance.limpiarFiltros();
    expect(listarAuditoria).toHaveBeenLastCalledWith({ pagina: 1, tamano: 50 });
  });
});

describe('ruta /auditoria', () => {
  it('solo jefa (guard de rol)', () => {
    const hijos = routes.find((r) => r.path === '')?.children ?? [];
    const r = hijos.find((x) => x.path === 'auditoria');
    expect(r?.data?.['roles']).toEqual(['jefa']);
    expect(r?.canActivate?.length).toBe(1);
  });
});
