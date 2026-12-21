import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';

import type { Reloj } from '../core/modelos';
import { RelojService } from '../core/reloj.service';
import { CLAVE_USUARIO } from '../core/usuario.service';

import { formatearReloj } from './formato-reloj';
import { LayoutComponent } from './layout.component';
import { PIE_FIJO, opcionesMenu } from './menu';

describe('opcionesMenu', () => {
  it('secretaria ve Agenda, Recordatorios, Historial y Cambiar usuario', () => {
    expect(opcionesMenu('secretaria').map((o) => o.titulo)).toEqual([
      'Agenda',
      'Recordatorios',
      'Historial de ofertas',
      'Cambiar usuario',
    ]);
  });
  it('jefa ve Agenda, Historial, Panel, Auditoría y Cambiar usuario', () => {
    expect(opcionesMenu('jefa').map((o) => o.titulo)).toEqual([
      'Agenda',
      'Historial de ofertas',
      'Panel',
      'Auditoría',
      'Cambiar usuario',
    ]);
  });
});

describe('formatearReloj', () => {
  it('formatea en hora de Santiago con día abreviado', () => {
    expect(formatearReloj('2026-12-16T12:00:00-03:00')).toBe('Mié 16-12-2026 12:00 (simulado)');
    expect(formatearReloj('2026-12-16T15:12:00Z')).toBe('Mié 16-12-2026 12:12 (simulado)');
  });
  it('modo real no lleva sufijo', () => {
    expect(formatearReloj('2026-12-16T12:00:00-03:00', 'real')).toBe('Mié 16-12-2026 12:00');
  });
});

describe('LayoutComponent', () => {
  const reloj = (editable: boolean): Reloj => ({
    ahora: '2026-12-16T12:00:00-03:00',
    fecha_referencia: '2026-12-16',
    modo: 'simulado',
    editable,
  });

  function montar(rol: 'secretaria' | 'jefa', editable: boolean) {
    localStorage.setItem(
      CLAVE_USUARIO,
      JSON.stringify({ usuario_id: 1, nombre: 'Usuaria Prueba', rol, centro_id: null }),
    );
    TestBed.configureTestingModule({ providers: [provideRouter([])] });
    TestBed.inject(RelojService).reloj.set(reloj(editable));
    const fx = TestBed.createComponent(LayoutComponent);
    fx.detectChanges();
    return fx.nativeElement as HTMLElement;
  }

  afterEach(() => localStorage.clear());

  it('muestra reloj, pie, usuario y menú del rol', () => {
    const el = montar('jefa', true);
    expect(el.textContent).toContain('Mié 16-12-2026 12:00 (simulado)');
    expect(el.textContent).toContain(PIE_FIJO);
    expect(el.textContent).toContain('Usuaria Prueba');
    expect(el.textContent).toContain('Panel');
    expect(el.textContent).not.toContain('Recordatorios');
    expect(el.querySelector('[data-testid="cambiar-hora"]')).not.toBeNull();
  });

  it('con editable=false oculta el botón de cambiar hora', () => {
    const el = montar('secretaria', false);
    expect(el.querySelector('[data-testid="cambiar-hora"]')).toBeNull();
    expect(el.textContent).toContain('Recordatorios');
  });
});
