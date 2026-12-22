import { Component, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import { IonContent, IonIcon, IonSpinner } from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import { chevronForwardOutline, personCircleOutline, shieldCheckmarkOutline } from 'ionicons/icons';

import { ApiService } from '../core/api.service';
import type { RolUsuario, Usuario } from '../core/modelos';
import { UsuarioService } from '../core/usuario.service';

/** Ruta de inicio según el rol (§11.1): secretaria a la agenda, jefa al panel. */
export function rutaPorRol(rol: RolUsuario): string {
  return rol === 'jefa' ? '/panel' : '/agenda';
}

@Component({
  selector: 'app-seleccionar-usuario',
  imports: [IonContent, IonIcon, IonSpinner],
  template: `
    <ion-content class="ion-padding">
      <div class="centro">
        <h1>Seleccionar usuario</h1>
        <p>Elige con qué usuario de demostración quieres ingresar.</p>
        @if (error()) {
          <p data-testid="error">No se pudo cargar la lista de usuarios.</p>
        } @else if (usuarios() === null) {
          <ion-spinner />
        } @else {
          <ul class="lista-usuarios">
            @for (u of usuarios(); track u.usuario_id) {
              <li>
                <button type="button" class="tarjeta-usuario" data-testid="usuario-opcion" (click)="elegir(u)">
                  <span class="icono"
                    ><ion-icon
                      [name]="u.rol === 'jefa' ? 'shield-checkmark-outline' : 'person-circle-outline'"
                      aria-hidden="true"
                    ></ion-icon
                  ></span>
                  <span class="datos">
                    <strong>{{ u.nombre }}</strong>
                    <span class="rol">{{ u.rol === 'jefa' ? 'Jefa' : 'Secretaria' }}</span>
                  </span>
                  <ion-icon name="chevron-forward-outline" aria-hidden="true"></ion-icon>
                </button>
              </li>
            }
          </ul>
        }
      </div>
    </ion-content>
  `,
  styles: `
    .centro {
      max-width: 480px;
      margin: 0 auto;
      text-align: center;
    }
    .lista-usuarios {
      list-style: none;
      margin: 16px 0 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 12px;
      text-align: left;
    }
    .tarjeta-usuario {
      display: flex;
      align-items: center;
      gap: 16px;
      width: 100%;
      min-height: 72px;
      padding: 12px 16px;
      background: #fff;
      border: 0;
      border-radius: var(--app-radio, 8px);
      box-shadow: var(--app-sombra, 0 1px 4px rgba(0, 0, 0, 0.12));
      font: inherit;
      color: var(--ion-text-color);
      cursor: pointer;
    }
    .tarjeta-usuario:hover {
      background: var(--app-primary-soft, #f1eaf6);
    }
    .tarjeta-usuario:focus-visible {
      outline: 2px solid var(--app-accent, #307fe2);
      outline-offset: 2px;
    }
    .icono {
      display: grid;
      place-items: center;
      flex: none;
      width: 48px;
      height: 48px;
      border-radius: 50%;
      background: var(--app-primary-soft, #f1eaf6);
      color: var(--ion-color-primary);
      font-size: 26px;
    }
    .datos {
      display: flex;
      flex-direction: column;
      flex: 1;
      min-width: 0;
    }
    .rol {
      font-size: 0.8125rem;
      color: var(--ion-color-medium-shade, #5c5c5c);
    }
  `,
})
export class SeleccionarUsuarioPage {
  private readonly router = inject(Router);
  private readonly usuarioSvc = inject(UsuarioService);

  readonly usuarios = signal<Usuario[] | null>(null);
  readonly error = signal(false);

  constructor() {
    addIcons({ chevronForwardOutline, personCircleOutline, shieldCheckmarkOutline });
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
