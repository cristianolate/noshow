import { Component, computed, input } from '@angular/core';
import { IonChip } from '@ionic/angular/standalone';

import type { EstadoCita } from '../core/modelos';

export interface InfoEstado {
  etiqueta: string;
  color: string;
}

const MAPA: Record<EstadoCita, InfoEstado> = {
  agendada: { etiqueta: 'Agendada', color: 'medium' },
  confirmada: { etiqueta: 'Confirmada', color: 'primary' },
  llego: { etiqueta: 'Llegó', color: 'tertiary' },
  atendida: { etiqueta: 'Atendida', color: 'success' },
  cancelada: { etiqueta: 'Cancelada', color: 'dark' },
  no_asistio: { etiqueta: 'No asistió', color: 'danger' },
};

export const ESTADOS_CITA = Object.keys(MAPA) as EstadoCita[];

/** Etiqueta es-CL y color Ionic del estado de la cita (§11.4). */
export function infoEstado(estado: EstadoCita): InfoEstado {
  return MAPA[estado];
}

@Component({
  selector: 'app-estado-chip',
  imports: [IonChip],
  styles: 'ion-chip.informativo { cursor: default; pointer-events: none; }',
  template: `<ion-chip class="informativo" [color]="info().color" data-testid="estado-chip">{{
    info().etiqueta
  }}</ion-chip>`,
})
export class EstadoChipComponent {
  readonly estado = input.required<EstadoCita>();
  protected readonly info = computed(() => infoEstado(this.estado()));
}
