import { Component, input, output, signal } from '@angular/core';
import { IonInput } from '@ionic/angular/standalone';

export interface RangoFechas {
  desde: string | null;
  hasta: string | null;
}

/** Rango de fechas (AAAA-MM-DD) para Historial y Panel. */
@Component({
  selector: 'app-filtro-fechas',
  imports: [IonInput],
  template: `
    <ion-input
      type="date"
      label="Desde"
      labelPlacement="floating"
      fill="outline"
      data-testid="fecha-desde"
      [value]="desde()"
      (ionInput)="fijarDesde($any($event).detail.value)"
    ></ion-input>
    <ion-input
      type="date"
      label="Hasta"
      labelPlacement="floating"
      fill="outline"
      data-testid="fecha-hasta"
      [value]="hasta()"
      (ionInput)="fijarHasta($any($event).detail.value)"
    ></ion-input>
  `,
  styles: ':host { display: flex; gap: 12px; flex-wrap: nowrap; } ion-input { flex: 1 1 0; min-width: 0; }',
})
export class FiltroFechasComponent {
  readonly valorInicial = input<RangoFechas>({ desde: null, hasta: null });
  readonly cambio = output<RangoFechas>();
  protected readonly desde = signal<string | null>(null);
  protected readonly hasta = signal<string | null>(null);

  fijarDesde(v: string | null | undefined): void {
    this.desde.set(v || null);
    this.emitir();
  }
  fijarHasta(v: string | null | undefined): void {
    this.hasta.set(v || null);
    this.emitir();
  }
  private emitir(): void {
    this.cambio.emit({ desde: this.desde(), hasta: this.hasta() });
  }
}
