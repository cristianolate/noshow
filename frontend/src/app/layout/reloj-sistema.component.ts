import { Component, computed, inject, signal } from '@angular/core';
import {
  IonButton,
  IonButtons,
  IonContent,
  IonDatetime,
  IonHeader,
  IonIcon,
  IonModal,
  IonTitle,
  IonToolbar,
} from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import { timeOutline } from 'ionicons/icons';

import { RelojService } from '../core/reloj.service';

import { formatearReloj } from './formato-reloj';

/** Muestra `ahora` y, si `editable`, permite fijar la hora o reiniciarla (§11.3). */
@Component({
  selector: 'app-reloj-sistema',
  imports: [IonButton, IonButtons, IonContent, IonDatetime, IonHeader, IonIcon, IonModal, IonTitle, IonToolbar],
  template: `
    @if (reloj(); as r) {
      <span class="reloj-texto" data-testid="reloj-texto">{{ texto() }}</span>
      @if (r.editable) {
        <ion-button fill="clear" size="small" data-testid="cambiar-hora" aria-label="Cambiar hora" (click)="abrir()">
          <ion-icon slot="icon-only" name="time-outline" aria-hidden="true"></ion-icon>
        </ion-button>
        <ion-modal [isOpen]="abierto()" (didDismiss)="abierto.set(false)">
          <ng-template>
            <ion-header>
              <ion-toolbar>
                <ion-title>Hora del sistema</ion-title>
                <ion-buttons slot="end">
                  <ion-button (click)="abierto.set(false)">Cerrar</ion-button>
                </ion-buttons>
              </ion-toolbar>
            </ion-header>
            <ion-content class="ion-padding">
              <ion-datetime
                presentation="date-time"
                [value]="valorLocal()"
                locale="es-CL"
                (ionChange)="elegida = $any($event).detail.value"
              ></ion-datetime>
              <ion-button expand="block" data-testid="fijar-hora" (click)="fijar()">Fijar hora</ion-button>
              <ion-button expand="block" fill="outline" data-testid="reiniciar-hora" (click)="reiniciar()"
                >Reiniciar</ion-button
              >
            </ion-content>
          </ng-template>
        </ion-modal>
      }
    }
  `,
  styles: [':host { display: inline-flex; align-items: center; font-size: 0.9rem; }'],
})
export class RelojSistemaComponent {
  private readonly servicio = inject(RelojService);
  readonly reloj = this.servicio.reloj;
  readonly abierto = signal(false);
  elegida: string | null = null;

  readonly texto = computed(() => {
    const r = this.reloj();
    return r ? formatearReloj(r.ahora, r.modo) : '';
  });
  /** Valor local (sin zona) para `ion-datetime`. */
  readonly valorLocal = computed(() => {
    const r = this.reloj();
    return r ? r.ahora.slice(0, 19) : undefined;
  });

  constructor() {
    addIcons({ timeOutline });
  }

  abrir(): void {
    this.elegida = null;
    this.abierto.set(true);
  }

  fijar(): void {
    const r = this.reloj();
    if (r && this.elegida) {
      const desfase = /([+-]\d{2}:\d{2}|Z)$/.exec(r.ahora)?.[1] ?? '-03:00';
      this.servicio.fijar(`${this.elegida.slice(0, 19)}${desfase}`);
    }
    this.abierto.set(false);
  }

  reiniciar(): void {
    this.servicio.reiniciar();
    this.abierto.set(false);
  }
}
