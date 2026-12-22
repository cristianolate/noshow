import { Component, input, output } from '@angular/core';
import { IonChip } from '@ionic/angular/standalone';

import type { EstadoCita } from '../core/modelos';

import { ESTADOS_CITA, infoEstado } from './estado-chip.component';

/** Chips de filtro por estado con contador (texto + número, no solo color). `aria-pressed` indica el filtro activo. */
@Component({
  selector: 'app-chips-estado',
  imports: [IonChip],
  template: `
    <div class="chips" data-testid="filtro-estados" role="group" aria-label="Filtrar por estado">
      @for (e of estados; track e) {
        <ion-chip
          [outline]="!activos().has(e)"
          [color]="info(e).color"
          [attr.data-testid]="'filtro-' + e"
          [attr.aria-pressed]="activos().has(e)"
          role="button"
          tabindex="0"
          (click)="alternar.emit(e)"
          (keydown.enter)="alternar.emit(e)"
          (keydown.space)="alternar.emit(e); $event.preventDefault()"
          >{{ info(e).etiqueta }} {{ conteos()[e] ?? 0 }}</ion-chip
        >
      }
    </div>
  `,
  styles: `
    .chips {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin: 4px 0 8px;
    }
    ion-chip {
      cursor: pointer;
      min-height: 32px;
    }
  `,
})
export class ChipsEstadoComponent {
  readonly conteos = input<Partial<Record<EstadoCita, number>>>({});
  readonly activos = input<ReadonlySet<EstadoCita>>(new Set());
  readonly alternar = output<EstadoCita>();
  protected readonly estados = ESTADOS_CITA;
  protected readonly info = infoEstado;
}
