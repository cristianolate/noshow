import { Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { IonContent, IonItem, IonLabel, IonList, IonNote, IonSpinner } from '@ionic/angular/standalone';

import { ApiService } from '../core/api.service';
import type { RolUsuario, Usuario } from '../core/modelos';
import { UsuarioService } from '../core/usuario.service';

/** Ruta de inicio según el rol (§11.1): secretaria a la agenda, jefa al panel. */
export function rutaPorRol(rol: RolUsuario): string {
  return rol === 'jefa' ? '/panel' : '/agenda';
}

@Component({
  selector: 'app-seleccionar-usuario',
  imports: [IonContent, IonList, IonItem, IonLabel, IonNote, IonSpinner],
  template: `
    <ion-content class="ion-padding">
      <h1>Seleccionar usuario</h1>
      <p>Elige con qué usuario de demostración quieres ingresar.</p>
      @if (error()) {
        <p data-testid="error">No se pudo cargar la lista de usuarios.</p>
      } @else if (usuarios() === null) {
        <ion-spinner />
      } @else {
        <ion-list>
          @for (u of usuarios(); track u.usuario_id) {
            <ion-item button detail data-testid="usuario-opcion" (click)="elegir(u)">
              <ion-label>{{ u.nombre }}</ion-label>
              <ion-note slot="end">{{ u.rol === 'jefa' ? 'Jefa' : 'Secretaria' }}</ion-note>
            </ion-item>
          }
        </ion-list>
      }
    </ion-content>
  `,
})
export class SeleccionarUsuarioPage {
  private readonly router = inject(Router);
  private readonly usuarioSvc = inject(UsuarioService);

  readonly usuarios = signal<Usuario[] | null>(null);
  readonly error = signal(false);

  constructor() {
    inject(ApiService)
      .listarUsuarios()
      .subscribe({
        next: (lista) => this.usuarios.set(lista),
        error: () => this.error.set(true),
      });
  }

  elegir(usuario: Usuario): void {
    this.usuarioSvc.seleccionar(usuario);
    void this.router.navigateByUrl(rutaPorRol(usuario.rol));
  }
}
