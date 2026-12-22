import { Component, input } from '@angular/core';

/**
 * Tarjeta contenedora de una tabla (`table.tabla-datos`): título, acciones opcionales
 * (`<ng-container acciones>`) y desplazamiento horizontal. Misma apariencia en Panel y Auditoría.
 */
@Component({
  selector: 'app-tarjeta-tabla',
  template: `
    <section class="tarjeta">
      @if (titulo()) {
        <div class="cabecera">
          <h2>{{ titulo() }}</h2>
          <ng-content select="[acciones]" />
        </div>
      }
      <div class="contenido"><ng-content /></div>
    </section>
  `,
  styles: `
    :host {
      display: block;
      min-width: 0;
    }
    .tarjeta {
      background: #fff;
      border-radius: var(--app-radio, 8px);
      box-shadow: var(--app-sombra, 0 1px 4px rgba(0, 0, 0, 0.12));
      padding: 16px 18px;
    }
    .cabecera {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 12px;
    }
    h2 {
      margin: 0;
      font-size: 1.05rem;
    }
    .contenido {
      overflow-x: auto;
    }
  `,
})
export class TarjetaTablaComponent {
  readonly titulo = input<string>('');
}
