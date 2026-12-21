import { Component, input } from '@angular/core';
import { IonCard, IonCardContent, IonCardHeader, IonCardSubtitle, IonCardTitle } from '@ionic/angular/standalone';

@Component({
  selector: 'app-kpi-card',
  imports: [IonCard, IonCardContent, IonCardHeader, IonCardSubtitle, IonCardTitle],
  template: `
    <ion-card data-testid="kpi-card">
      <ion-card-header>
        <ion-card-subtitle>{{ titulo() }}</ion-card-subtitle>
        <ion-card-title data-testid="kpi-valor">{{ valor() }}</ion-card-title>
      </ion-card-header>
      @if (detalle()) {
        <ion-card-content>{{ detalle() }}</ion-card-content>
      }
    </ion-card>
  `,
})
export class KpiCardComponent {
  readonly titulo = input.required<string>();
  readonly valor = input.required<string | number>();
  readonly detalle = input<string>();
}
