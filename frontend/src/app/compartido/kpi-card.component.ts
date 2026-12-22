import { Component, input } from '@angular/core';
import { IonIcon } from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import {
  alertCircleOutline,
  checkmarkCircleOutline,
  hourglassOutline,
  removeCircleOutline,
  statsChartOutline,
  trendingDownOutline,
  trendingUpOutline,
} from 'ionicons/icons';

/** Tarjeta de indicador: ícono en círculo tintado, valor grande y acento de color según el tono. */
@Component({
  selector: 'app-kpi-card',
  imports: [IonIcon],
  template: `
    <div class="kpi" [class]="'kpi tono-' + tono()" data-testid="kpi-card">
      @if (icono()) {
        <span class="kpi-icono"><ion-icon [name]="icono()!" aria-hidden="true"></ion-icon></span>
      }
      <div class="kpi-texto">
        <span class="kpi-titulo">{{ titulo() }}</span>
        <strong class="kpi-valor" data-testid="kpi-valor">{{ valor() }}</strong>
        @if (detalle()) {
          <span class="kpi-detalle">{{ detalle() }}</span>
        }
      </div>
    </div>
  `,
  styles: `
    :host {
      display: block;
      min-width: 0;
    }
    .kpi {
      --tono: var(--ion-color-primary);
      --tono-suave: var(--app-primary-soft, #f1eaf6);
      display: flex;
      align-items: center;
      gap: 14px;
      height: 100%;
      padding: 16px 18px;
      background: #fff;
      border-radius: var(--app-radio, 8px);
      border-left: 4px solid var(--tono);
      box-shadow: var(--app-sombra, 0 1px 4px rgba(0, 0, 0, 0.12));
      transition:
        box-shadow 200ms ease,
        transform 200ms ease;
    }
    .kpi:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 16px rgba(0, 0, 0, 0.14);
    }
    .tono-success {
      --tono: var(--ion-color-success);
      --tono-suave: #e3f4e8;
    }
    .tono-danger {
      --tono: var(--ion-color-danger);
      --tono-suave: #fbe7e7;
    }
    .tono-warning {
      --tono: #b45309;
      --tono-suave: #fdf0dc;
    }
    .tono-tertiary {
      --tono: var(--ion-color-tertiary);
      --tono-suave: #dff3f1;
    }
    .kpi-icono {
      flex: none;
      display: grid;
      place-items: center;
      width: 48px;
      height: 48px;
      border-radius: 50%;
      background: var(--tono-suave);
      color: var(--tono);
      font-size: 26px;
    }
    .kpi-texto {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .kpi-titulo {
      font-size: 0.8125rem;
      color: var(--ion-color-medium-shade, #5c5c5c);
    }
    .kpi-valor {
      font-family: var(--app-fuente-titulo, inherit);
      font-size: 1.9rem;
      line-height: 1.15;
      color: var(--ion-text-color);
    }
    .kpi-detalle {
      font-size: 0.75rem;
      color: var(--ion-color-medium-shade, #5c5c5c);
    }
  `,
})
export class KpiCardComponent {
  readonly titulo = input.required<string>();
  readonly valor = input.required<string | number>();
  readonly detalle = input<string>();
  readonly icono = input<string>();
  readonly tono = input<'primary' | 'success' | 'danger' | 'warning' | 'tertiary'>('primary');

  constructor() {
    addIcons({
      alertCircleOutline,
      checkmarkCircleOutline,
      hourglassOutline,
      removeCircleOutline,
      statsChartOutline,
      trendingDownOutline,
      trendingUpOutline,
    });
  }
}
