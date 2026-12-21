import { TestBed } from '@angular/core/testing';
import { Router, UrlTree, provideRouter } from '@angular/router';

import { routes } from './app.routes';
import { usuarioGuard } from './core/usuario.guard';
import { CLAVE_USUARIO } from './core/usuario.service';
import { LayoutComponent } from './layout/layout.component';

describe('rutas (§11.1)', () => {
  it('el padre LayoutComponent exige usuario seleccionado', () => {
    const layout = routes.find((r) => r.component === LayoutComponent);
    expect(layout?.canActivate).toContain(usuarioGuard);
  });
  it('sin usuario redirige a /seleccionar-usuario', () => {
    localStorage.removeItem(CLAVE_USUARIO);
    TestBed.configureTestingModule({ providers: [provideRouter(routes)] });
    const r = TestBed.runInInjectionContext(() => usuarioGuard({} as never, {} as never));
    expect(r instanceof UrlTree).toBe(true);
    expect(TestBed.inject(Router).serializeUrl(r as UrlTree)).toBe('/seleccionar-usuario');
  });
});
