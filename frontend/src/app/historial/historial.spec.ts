import { TestBed } from '@angular/core/testing';
import { of } from 'rxjs';

import { ApiService } from '../core/api.service';
import type { Catalogos, PaginaOfertas } from '../core/modelos';

import { asegurarBom, construirConsulta, nombreExportacion, totalPaginas } from './consulta';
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

describe('HistorialPage (rediseño)', () => {
  function montar() {
    const cat = { centros: [], especialidades: [] } as unknown as Catalogos;
    const pagina: PaginaOfertas = { total: 7, pagina: 1, tamano: 50, items: [] };
    const listarOfertas = vi.fn().mockReturnValue(of(pagina));
    TestBed.configureTestingModule({
      providers: [{ provide: ApiService, useValue: { obtenerCatalogos: () => of(cat), listarOfertas } }],
    });
    const f = TestBed.createComponent(HistorialPage);
    f.detectChanges();
    return { f, el: f.nativeElement as HTMLElement, listarOfertas };
  }
  it('usa barra-filtros y deja «Exportar CSV» junto al total', () => {
    const { el } = montar();
    expect(el.querySelector('app-barra-filtros')).not.toBeNull();
    const resumen = el.querySelector('[data-testid="resumen-resultados"]') as HTMLElement;
    expect(resumen.textContent).toContain('7');
    expect(resumen.querySelector('[data-testid="exportar-csv"]')).not.toBeNull();
    expect(el.querySelector('app-barra-filtros [data-testid="exportar-csv"]')).toBeNull();
  });
  it('limpiar filtros reinicia la consulta', () => {
    const { f, listarOfertas } = montar();
    f.componentInstance.fijar('respuesta', 'acepta');
    f.componentInstance.limpiarFiltros();
    expect(listarOfertas).toHaveBeenLastCalledWith({ pagina: 1, tamano: 50 });
    expect(f.componentInstance.filtrosActivos()).toBe(0);
  });
});

describe('exportación CSV', () => {
  it('nombra el archivo con la fecha del sistema', () => {
    expect(nombreExportacion(new Date(2026, 11, 5))).toBe('ofertas_2026-12-05.csv');
  });
  it('el Blob empieza con BOM y el enlace se agrega y quita del body', async () => {
    const cat = { centros: [], especialidades: [] } as unknown as Catalogos;
    const pagina: PaginaOfertas = { total: 0, pagina: 1, tamano: 50, items: [] };
    const exportarOfertasCsv = vi.fn().mockReturnValue(of('a;b'));
    TestBed.configureTestingModule({
      providers: [
        {
          provide: ApiService,
          useValue: { obtenerCatalogos: () => of(cat), listarOfertas: () => of(pagina), exportarOfertasCsv },
        },
      ],
    });
    let blob: Blob | undefined;
    URL.createObjectURL = vi.fn((b: Blob) => {
      blob = b;
      return 'blob:x';
    });
    URL.revokeObjectURL = vi.fn();
    let enDom = false;
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function (this: HTMLAnchorElement) {
      enDom = document.body.contains(this);
      expect(this.download).toMatch(/^ofertas_\d{4}-\d{2}-\d{2}\.csv$/);
    });
    const f = TestBed.createComponent(HistorialPage);
    f.detectChanges();
    f.componentInstance.exportar();
    expect(click).toHaveBeenCalled();
    expect(enDom).toBe(true);
    expect(document.body.querySelector('a[download]')).toBeNull();
    const buf = await new Promise<ArrayBuffer>((ok) => {
      const lector = new FileReader();
      lector.onload = () => ok(lector.result as ArrayBuffer);
      lector.readAsArrayBuffer(blob!);
    });
    const bytes = new Uint8Array(buf);
    expect([...bytes.slice(0, 3)]).toEqual([0xef, 0xbb, 0xbf]);
    click.mockRestore();
  });
});
