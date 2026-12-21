import { inject } from '@angular/core';
import { Router, type CanActivateFn } from '@angular/router';

import { UsuarioService } from './usuario.service';

/** Bloquea rutas sin usuario seleccionado y redirige a `/seleccionar-usuario`. */
export const usuarioGuard: CanActivateFn = () => {
  if (inject(UsuarioService).usuarioActual()) return true;
  return inject(Router).createUrlTree(['/seleccionar-usuario']);
};
