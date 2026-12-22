import { TestBed } from '@angular/core/testing';
import { Router, provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { redirigirComodin } from '../app.routes';
import { ApiService } from '../core/api.service';
import type { Usuario } from '../core/modelos';
import { CLAVE_USUARIO, UsuarioService } from '../core/usuario.service';

import { SeleccionarUsuarioPage, rutaPorRol } from './seleccionar-usuario.page';

const secretaria: Usuario = { usuario_id: 1, nombre: 'Sec Demo', rol: 'secretaria', centro_id: 'C1' };
const jefa: Usuario = { usuario_id: 2, nombre: 'Jefa Demo', rol: 'jefa', centro_id: null };

describe('rutaPorRol', () => {
  it('secretaria va a /agenda y jefa a /panel', () => {
    expect(rutaPorRol('secretaria')).toBe('/agenda');
    expect(rutaPorRol('jefa')).toBe('/panel');
  });
});

describe('SeleccionarUsuarioPage', () => {
  beforeEach(() => {
    localStorage.removeItem(CLAVE_USUARIO);
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        { provide: ApiService, useValue: { listarUsuarios: () => of([secretaria, jefa]) } },
      ],
    });
  });

  it('al elegir guarda el usuario y redirige según el rol', () => {
    const nav = vi.spyOn(TestBed.inject(Router), 'navigateByUrl').mockResolvedValue(true);
    const fixture = TestBed.createComponent(SeleccionarUsuarioPage);
    fixture.detectChanges();
    fixture.componentInstance.elegir(jefa);
    expect(TestBed.inject(UsuarioService).usuarioActual()).toEqual(jefa);
    expect(nav).toHaveBeenCalledWith('/panel');
    fixture.componentInstance.elegir(secretaria);
    expect(nav).toHaveBeenCalledWith('/agenda');
  });
});

describe('SeleccionarUsuarioPage, tarjetas (UI-7)', () => {
  it('muestra una tarjeta por usuario con ícono, nombre y rol', () => {
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        { provide: ApiService, useValue: { listarUsuarios: () => of([secretaria, jefa]) } },
      ],
    });
    const f = TestBed.createComponent(SeleccionarUsuarioPage);
    f.detectChanges();
    const el = f.nativeElement as HTMLElement;
    const tarjetas = el.querySelectorAll('[data-testid="usuario-opcion"]');
    expect(tarjetas.length).toBe(2);
    expect(tarjetas[0].querySelector('ion-icon')).not.toBeNull();
    expect(tarjetas[0].textContent).toContain('Sec Demo');
    expect(tarjetas[0].textContent).toContain('Secretaria');
    expect(tarjetas[1].textContent).toContain('Jefa');
    expect(el.querySelector('.lista-usuarios')).not.toBeNull();
  });
});

describe('redirigirComodin', () => {
  beforeEach(() => {
    localStorage.removeItem(CLAVE_USUARIO);
    TestBed.configureTestingModule({});
  });
  it('sin usuario va a /seleccionar-usuario; con usuario a /agenda', () => {
    expect(TestBed.runInInjectionContext(() => redirigirComodin())).toBe('/seleccionar-usuario');
    TestBed.inject(UsuarioService).seleccionar(secretaria);
    expect(TestBed.runInInjectionContext(() => redirigirComodin())).toBe('/agenda');
  });
});
