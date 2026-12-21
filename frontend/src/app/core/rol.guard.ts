import { inject } from '@angular/core';
import { Router, type CanActivateFn } from '@angular/router';

import type { RolUsuario } from './modelos';
import { UsuarioService } from './usuario.service';

/** Exige usuario y que su rol esté en `route.data['roles']`; si no, redirige a `/agenda` (o a selección sin usuario). */
export const rolGuard: CanActivateFn = (route) => {
  const router = inject(Router);
  const usuario = inject(UsuarioService).usuarioActual();
  if (!usuario) return router.createUrlTree(['/seleccionar-usuario']);
  const roles = (route.data['roles'] ?? []) as RolUsuario[];
  return roles.includes(usuario.rol) ? true : router.createUrlTree(['/agenda']);
};
