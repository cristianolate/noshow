import { Component, input } from '@angular/core';

/** Globo de ayuda; lo posiciona y lo monta `TooltipDirective`. */
@Component({
  selector: 'app-tooltip',
  template: `{{ texto() }}`,
  styles: [
    `
      :host {
        position: fixed;
        z-index: 20000;
        max-width: 240px;
        padding: 6px 10px;
        border-radius: var(--app-radio);
        background: var(--ion-text-color);
        color: var(--ion-background-color);
        font-size: 0.8125rem;
        line-height: 1.3;
        pointer-events: none;
        box-shadow: var(--app-sombra);
      }
    `,
  ],
  host: { role: 'tooltip' },
})
export class TooltipComponent {
  readonly texto = input.required<string>();
}
