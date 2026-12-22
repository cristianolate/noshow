import { ApplicationRef } from '@angular/core';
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

  afterEach(() => {
    localStorage.clear();
    vi.restoreAllMocks();
  });

  const boton = (el: HTMLElement) => el.querySelector('[data-testid="alternar-menu-lateral"]') as HTMLElement;

  it('el botón alterna Colapsar/Expandir con aria-expanded', () => {
    localStorage.setItem('noshow.menu', 'expandido');
    const el = montar('jefa', true);
    expect(boton(el).getAttribute('aria-label')).toBe('Colapsar menú');
    expect(boton(el).getAttribute('aria-expanded')).toBe('true');
    boton(el).click();
    TestBed.inject(ApplicationRef).tick();
    expect(boton(el).getAttribute('aria-label')).toBe('Expandir menú');
    expect(boton(el).getAttribute('aria-expanded')).toBe('false');
    expect(el.querySelector('ion-split-pane')?.classList.contains('colapsado')).toBe(true);
  });

  it('persiste la preferencia en localStorage (noshow.menu)', () => {
    localStorage.setItem('noshow.menu', 'expandido');
    const el = montar('jefa', true);
    boton(el).click();
    expect(localStorage.getItem('noshow.menu')).toBe('colapsado');
    boton(el).click();
    expect(localStorage.getItem('noshow.menu')).toBe('expandido');
  });

  it('recuerda el estado al recargar', () => {
    localStorage.setItem('noshow.menu', 'colapsado');
    const el = montar('jefa', true);
    expect(el.querySelector('ion-split-pane')?.classList.contains('colapsado')).toBe(true);
    expect(boton(el).getAttribute('aria-expanded')).toBe('false');
  });

  it('si localStorage falla, el menú sigue funcionando', () => {
    const original = Storage.prototype.setItem;
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(function (this: Storage, k: string, v: string) {
      if (k === 'noshow.menu') throw new Error('cuota');
      original.call(this, k, v);
    });
    const el = montar('jefa', true);
    expect(() => boton(el).click()).not.toThrow();
    expect(boton(el).getAttribute('aria-label')).toBeTruthy();
  });

  it('si leer localStorage falla, usa el valor por defecto', () => {
    const original = Storage.prototype.getItem;
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(function (this: Storage, k: string) {
      if (k === 'noshow.menu') throw new Error('bloqueado');
      return original.call(this, k);
    });
    const el = montar('jefa', true);
    expect(boton(el)).not.toBeNull();
  });

  it('ofrece usuario y tour en la barra y un botón de avatar para móvil', () => {
    const el = montar('jefa', true);
    expect(el.querySelector('[data-testid="usuario"]')?.textContent).toContain('Usuaria Prueba');
    expect(el.querySelector('[data-testid="ver-tour"]')).not.toBeNull();
    expect(el.querySelector('[data-testid="avatar-usuario"]')).not.toBeNull();
  });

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
