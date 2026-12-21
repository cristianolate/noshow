import { TestBed } from '@angular/core/testing';
import { of } from 'rxjs';

import { ApiService } from '../core/api.service';
import type { Catalogos, PaginaOfertas } from '../core/modelos';

import { asegurarBom, construirConsulta, totalPaginas } from './consulta';
import { HistorialPage } from './historial.page';

describe('construirConsulta (filtros del historial)', () => {
  it('omite filtros vacíos y agrega paginación', () => {
    const c = construirConsulta(
      { desde: '2026-12-01', hasta: null, centro_id: '', especialidad_codigo: null, respuesta: '', paciente_id: '  ' },
      2,
      50,
    );
    expect(c).toEqual({ desde: '2026-12-01', pagina: 2, tamano: 50 });
  });
  it('incluye todos los filtros informados y recorta el paciente', () => {
    const c = construirConsulta(
      {
        desde: '2026-12-01',
        hasta: '2026-12-16',
        centro_id: 'CEN-01',
        especialidad_codigo: '101',
        respuesta: 'acepta',
        paciente_id: ' PAC-022 ',
      },
      1,
      50,
    );
    expect(c).toEqual({
      desde: '2026-12-01',
      hasta: '2026-12-16',
      centro_id: 'CEN-01',
      especialidad_codigo: '101',
      respuesta: 'acepta',
      paciente_id: 'PAC-022',
      pagina: 1,
      tamano: 50,
    });
  });
  it('el CSV no lleva paginación', () => {
    const c = construirConsulta({ respuesta: 'rechaza' }, 3, 50, false);
    expect(c).toEqual({ respuesta: 'rechaza' });
  });
  it('asegura el BOM sin duplicarlo', () => {
    expect(asegurarBom('a;b')).toBe('\uFEFFa;b');
    expect(asegurarBom('\uFEFFa;b')).toBe('\uFEFFa;b');
  });
  it('calcula el total de páginas', () => {
    expect(totalPaginas(0, 50)).toBe(1);
    expect(totalPaginas(123, 50)).toBe(3);
  });
});

describe('HistorialPage', () => {
  it('consulta ofertas con paginación inicial', () => {
    const cat = { centros: [], especialidades: [] } as unknown as Catalogos;
    const pagina: PaginaOfertas = { total: 0, pagina: 1, tamano: 50, items: [] };
    const listarOfertas = vi.fn().mockReturnValue(of(pagina));
    TestBed.configureTestingModule({
      providers: [{ provide: ApiService, useValue: { obtenerCatalogos: () => of(cat), listarOfertas } }],
    });
    const f = TestBed.createComponent(HistorialPage);
    f.detectChanges();
    expect(listarOfertas).toHaveBeenCalledWith({ pagina: 1, tamano: 50 });
  });
});
