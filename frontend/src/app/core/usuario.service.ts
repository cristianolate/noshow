import { Injectable, signal } from '@angular/core';

import type { Usuario } from './modelos';

export const CLAVE_USUARIO = 'noshow.usuario';

/** Usuario actual sin login real (§10.2): se guarda en `localStorage` bajo `noshow.usuario`. */
@Injectable({ providedIn: 'root' })
export class UsuarioService {
  readonly usuarioActual = signal<Usuario | null>(this.leer());

  seleccionar(usuario: Usuario): void {
    localStorage.setItem(CLAVE_USUARIO, JSON.stringify(usuario));
    this.usuarioActual.set(usuario);
  }

  limpiar(): void {
    localStorage.removeItem(CLAVE_USUARIO);
    this.usuarioActual.set(null);
  }

  private leer(): Usuario | null {
    try {
      const crudo = localStorage.getItem(CLAVE_USUARIO);
      if (!crudo) return null;
      const u = JSON.parse(crudo) as Usuario;
      return typeof u?.usuario_id === 'number' && (u.rol === 'secretaria' || u.rol === 'jefa') ? u : null;
    } catch {
      return null;
    }
  }
}
