import type { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';

import { UsuarioService } from './usuario.service';

/** Añade `X-Usuario-Id` solo si hay usuario seleccionado (§10.2). */
export const usuarioInterceptor: HttpInterceptorFn = (req, next) => {
  const usuario = inject(UsuarioService).usuarioActual();
  if (!usuario) return next(req);
  return next(req.clone({ setHeaders: { 'X-Usuario-Id': String(usuario.usuario_id) } }));
};
