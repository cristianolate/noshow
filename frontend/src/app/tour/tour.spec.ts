import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import { CLAVE_USUARIO } from '../core/usuario.service';
import { LayoutComponent } from '../layout/layout.component';

import { pasosTour } from './pasos';
import { TourService } from './tour.service';

describe('pasosTour', () => {
  it('secretaria: agenda → cancelar CIT-0068 → cupo → ofrecer', () => {
    const p = pasosTour('secretaria');
    const texto = p.map((x) => `${x.titulo} ${x.descripcion}`).join(' ');
    expect(texto).toContain('CIT-0068');
    expect(p.some((x) => x.selector?.includes('chip-cupo'))).toBe(true);
    expect(p.some((x) => x.selector?.includes('ofrecer'))).toBe(true);
    expect(p[0].ruta).toBe('/agenda');
  });
  it('jefa: recorre panel e historial', () => {
    const p = pasosTour('jefa');
    expect(p[0].ruta).toBe('/panel');
    expect(p.some((x) => x.ruta === '/historial')).toBe(true);
  });
  it('todos los pasos tienen título y descripción en español', () => {
    for (const rol of ['secretaria', 'jefa'] as const) {
      for (const x of pasosTour(rol)) {
        expect(x.titulo.length).toBeGreaterThan(0);
        expect(x.descripcion.length).toBeGreaterThan(0);
      }
    }
  });
});

describe('TourService y botón «Ver tour»', () => {
  afterEach(() => {
    localStorage.clear();
    document.querySelectorAll('.driver-popover, .driver-overlay').forEach((e) => e.remove());
  });

  it('el layout muestra el botón y el tour se puede abrir, cerrar y repetir', async () => {
    localStorage.setItem(
      CLAVE_USUARIO,
      JSON.stringify({ usuario_id: 1, nombre: 'U', rol: 'jefa', centro_id: null }),
    );
    TestBed.configureTestingModule({ providers: [
        provideRouter([
          { path: 'panel', children: [] },
          { path: 'historial', children: [] },
        ]),
      ] });
    const fx = TestBed.createComponent(LayoutComponent);
    fx.detectChanges();
    expect(fx.nativeElement.querySelector('[data-testid="ver-tour"]')).not.toBeNull();

    const tour = TestBed.inject(TourService);
    await tour.iniciar('jefa');
    expect(tour.activo()).toBe(true);
    tour.cerrar();
    expect(tour.activo()).toBe(false);
    expect(document.querySelector('.driver-popover')).toBeNull();
    await tour.iniciar('jefa');
    expect(tour.activo()).toBe(true);
    tour.cerrar();
  });
});
