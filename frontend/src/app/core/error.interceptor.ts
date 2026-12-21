import { HttpErrorResponse, type HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { Router } from '@angular/router';
import { ToastController } from '@ionic/angular/standalone';
import { catchError, throwError } from 'rxjs';

import type { ErrorApi } from './modelos';
import { UsuarioService } from './usuario.service';

export const MENSAJE_ERROR_GENERICO = 'No se pudo completar la operación. Intenta nuevamente.';

/** Muestra un toast `danger` de 4 s con `error.mensaje`; con 401 limpia el usuario y redirige (§11.2). */
export const errorInterceptor: HttpInterceptorFn = (req, next) => {
  const toasts = inject(ToastController);
  const usuarios = inject(UsuarioService);
  const router = inject(Router);
  return next(req).pipe(
    catchError((err: unknown) => {
      if (err instanceof HttpErrorResponse) {
        const mensaje = (err.error as Partial<ErrorApi> | null)?.error?.mensaje ?? MENSAJE_ERROR_GENERICO;
        void toasts.create({ message: mensaje, color: 'danger', duration: 4000 }).then((t) => t.present());
        if (err.status === 401) {
          usuarios.limpiar();
          void router.navigate(['/seleccionar-usuario']);
        }
      }
      return throwError(() => err);
    }),
  );
};
