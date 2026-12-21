import { Component, input } from '@angular/core';
import { IonCol, IonGrid, IonRow } from '@ionic/angular/standalone';

import type { Oferta, RespuestaOferta } from '../core/modelos';

import { fechaHoraCl } from './formato-fecha';

const RESPUESTAS: Record<RespuestaOferta, string> = {
  pendiente: 'Pendiente',
  acepta: 'Aceptó',
  rechaza: 'Rechazó',
  no_contesta: 'No contestó',
  expirada: 'Expirada',
};

/** Tabla de ofertas reutilizada en Cupo, Historial y Panel (§11.9). */
@Component({
  selector: 'app-tabla-ofertas',
  imports: [IonCol, IonGrid, IonRow],
  template: `
    <ion-grid data-testid="tabla-ofertas">
      <ion-row class="cabecera">
        <ion-col size="1">#</ion-col>
        <ion-col>Paciente</ion-col>
        <ion-col>Ofrecida</ion-col>
        <ion-col>Respuesta</ion-col>
        <ion-col>Respondida</ion-col>
        <ion-col>Observación</ion-col>
      </ion-row>
      @for (o of ofertas(); track o.oferta_id) {
        <ion-row data-testid="fila-oferta">
          <ion-col size="1">{{ o.orden_en_cupo }}</ion-col>
          <ion-col>{{ o.paciente_id }}</ion-col>
          <ion-col>{{ fechaHora(o.ofrecida_en) }} · {{ o.ofrecida_por.nombre }}</ion-col>
          <ion-col>{{ respuesta(o.respuesta) }}</ion-col>
          <ion-col>
            @if (o.respondida_en) {
              {{ fechaHora(o.respondida_en) }} · {{ o.respondida_por?.nombre }}
            } @else {
              —
            }
          </ion-col>
          <ion-col>{{ o.observacion ?? '' }}</ion-col>
        </ion-row>
      } @empty {
        <ion-row><ion-col>Sin ofertas.</ion-col></ion-row>
      }
    </ion-grid>
  `,
  styles: '.cabecera { font-weight: 600; }',
})
export class TablaOfertasComponent {
  readonly ofertas = input.required<Oferta[]>();
  protected readonly fechaHora = fechaHoraCl;
  protected respuesta(r: RespuestaOferta): string {
    return RESPUESTAS[r];
  }
}
