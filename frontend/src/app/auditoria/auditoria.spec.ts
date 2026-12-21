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

describe('ruta /auditoria', () => {
  it('solo jefa (guard de rol)', () => {
    const hijos = routes.find((r) => r.path === '')?.children ?? [];
    const r = hijos.find((x) => x.path === 'auditoria');
    expect(r?.data?.['roles']).toEqual(['jefa']);
    expect(r?.canActivate?.length).toBe(1);
  });
});
