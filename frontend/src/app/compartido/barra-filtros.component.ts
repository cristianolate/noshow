import { NgTemplateOutlet } from '@angular/common';
import { Component, DestroyRef, inject, input, output, signal } from '@angular/core';
import { IonButton, IonModal } from '@ionic/angular/standalone';

const CONSULTA_MOVIL = '(max-width: 767px)';

/**
 * Barra de filtros: contenido proyectado en una fila desde 768 px; en móvil, botón «Filtros (n)»
 * que abre un modal con los mismos controles. «Limpiar» emite `limpiar`.
 */
@Component({
  selector: 'app-barra-filtros',
  imports: [NgTemplateOutlet, IonButton, IonModal],
  template: `
    <ng-template #contenido><ng-content /></ng-template>
    @if (movil()) {
      <div class="movil">
        <ion-button fill="outline" size="small" data-testid="abrir-filtros" (click)="abierto.set(true)">
          Filtros ({{ activos() }})
        </ion-button>
        @if (activos() > 0) {
          <ion-button fill="clear" size="small" data-testid="limpiar-filtros" (click)="limpiar.emit()"
            >Limpiar</ion-button
          >
        }
      </div>
      <ion-modal [isOpen]="abierto()" aria-labelledby="titulo-filtros" (didDismiss)="abierto.set(false)">
        <ng-template>
          <div class="modal-filtros" data-testid="modal-filtros">
            <h2 id="titulo-filtros">Filtros</h2>
            <div class="campos">
              <ng-container *ngTemplateOutlet="contenido" />
            </div>
            <div class="pie">
              <ion-button fill="clear" data-testid="limpiar-filtros-modal" (click)="limpiar.emit()">Limpiar</ion-button>
              <ion-button data-testid="aplicar-filtros" (click)="abierto.set(false)">Listo</ion-button>
            </div>
          </div>
        </ng-template>
      </ion-modal>
    } @else {
      <div class="fila" data-testid="barra-filtros">
        <ng-container *ngTemplateOutlet="contenido" />
        <ion-button fill="clear" size="small" data-testid="limpiar-filtros" (click)="limpiar.emit()"
          >Limpiar</ion-button
        >
      </div>
    }
  `,
  styles: `
    :host {
      display: block;
    }
    /* La página puede fijar --filtros-display: grid y --filtros-columnas para ordenar los controles. */
    .fila {
      display: var(--filtros-display, flex);
      grid-template-columns: var(--filtros-columnas, none);
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }
    .movil {
      display: flex;
      gap: 8px;
      align-items: center;
    }
    .modal-filtros {
      padding: 16px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .modal-filtros h2 {
      margin: 0;
    }
    .campos {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .pie {
      display: flex;
      justify-content: space-between;
    }
  `,
})
export class BarraFiltrosComponent {
  /** Cantidad de filtros activos (se muestra en «Filtros (n)»). */
  readonly activos = input(0);
  readonly limpiar = output<void>();
  readonly abierto = signal(false);
  readonly movil = signal(this.esMovil());

  constructor() {
    if (typeof window !== 'undefined' && window.matchMedia) {
      const mq = window.matchMedia(CONSULTA_MOVIL);
      const alCambiar = (e: MediaQueryListEvent): void => this.movil.set(e.matches);
      mq.addEventListener?.('change', alCambiar);
      inject(DestroyRef).onDestroy(() => mq.removeEventListener?.('change', alCambiar));
    }
  }

  private esMovil(): boolean {
    return typeof window !== 'undefined' && !!window.matchMedia && window.matchMedia(CONSULTA_MOVIL).matches;
  }
}
