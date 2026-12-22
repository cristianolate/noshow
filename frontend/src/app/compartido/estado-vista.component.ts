import { Component, input, output } from '@angular/core';
import { IonButton, IonSpinner } from '@ionic/angular/standalone';

export type EstadoVista = 'cargando' | 'vacio' | 'error' | 'datos';

/** Estados de una vista de datos: cargando, vacío (con sugerencia), error con «Reintentar» y datos (contenido proyectado). */
@Component({
  selector: 'app-estado-vista',
  imports: [IonButton, IonSpinner],
  template: `
    @switch (estado()) {
      @case ('cargando') {
        <div class="centro" data-testid="estado-cargando"><ion-spinner aria-label="Cargando" /></div>
      }
      @case ('vacio') {
        <p class="centro" [attr.data-testid]="testidVacio()">{{ mensajeVacio() }}</p>
      }
      @case ('error') {
        <div class="centro" role="alert">
          <p [attr.data-testid]="testidError()">{{ mensajeError() }}</p>
          <ion-button size="small" fill="outline" data-testid="reintentar" (click)="reintentar.emit()"
            >Reintentar</ion-button
          >
        </div>
      }
      @default {
        <ng-content />
      }
    }
  `,
  styles: '.centro { text-align: center; padding: 16px; }',
})
export class EstadoVistaComponent {
  readonly estado = input.required<EstadoVista>();
  readonly mensajeVacio = input(
    'No hay datos para los filtros elegidos. Prueba ampliar el rango o limpiar los filtros.',
  );
  readonly mensajeError = input('No se pudieron cargar los datos.');
  readonly testidVacio = input('estado-vacio');
  readonly testidError = input('estado-error');
  readonly reintentar = output<void>();
}
