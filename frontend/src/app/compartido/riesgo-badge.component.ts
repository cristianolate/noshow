import { Component, input } from '@angular/core';
import { IonIcon } from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import { warning } from 'ionicons/icons';

import type { RiesgoInasistencia } from '../core/modelos';

import { fechaCl } from './formato-fecha';

/** «2 inasistencias en 90 días: 05-10-2026, 20-11-2026» */
export function textoRiesgo(r: RiesgoInasistencia): string {
  const n = r.inasistencias_90d;
  return `${n} ${n === 1 ? 'inasistencia' : 'inasistencias'} en 90 días: ${r.fechas.map(fechaCl).join(', ')}`;
}

@Component({
  selector: 'app-riesgo-badge',
  imports: [IonIcon],
  template: `
    @if (riesgo(); as r) {
      @if (r.en_riesgo) {
        <span data-testid="riesgo-badge" [attr.title]="texto(r)">
          <ion-icon
            name="warning"
            color="warning"
            style="color: #fb923c"
            aria-label="Riesgo de inasistencia"
          ></ion-icon>
        </span>
      }
    }
  `,
})
export class RiesgoBadgeComponent {
  readonly riesgo = input<RiesgoInasistencia | null | undefined>();
  protected readonly texto = textoRiesgo;
  constructor() {
    addIcons({ warning });
  }
}
