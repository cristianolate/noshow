import type { ComponentRef, OnDestroy } from '@angular/core';
import {
  ApplicationRef,
  createComponent,
  Directive,
  ElementRef,
  EnvironmentInjector,
  inject,
  input,
} from '@angular/core';

import { TooltipComponent } from './tooltip.component';

/** Muestra un tooltip al pasar el mouse o enfocar el elemento: `<ion-button appTooltip="Texto">`. */
@Directive({
  selector: '[appTooltip]',
  host: {
    '(mouseenter)': 'mostrar()',
    '(mouseleave)': 'ocultar()',
    '(focusin)': 'mostrar()',
    '(focusout)': 'ocultar()',
    '(click)': 'ocultar()',
    '(keydown.escape)': 'ocultar()',
  },
})
export class TooltipDirective implements OnDestroy {
  readonly appTooltip = input.required<string>();
  /** Lado donde aparece el globo. */
  readonly posicion = input<'abajo' | 'derecha'>('abajo');

  private readonly el = inject<ElementRef<HTMLElement>>(ElementRef);
  private readonly app = inject(ApplicationRef);
  private readonly injector = inject(EnvironmentInjector);
  private ref: ComponentRef<TooltipComponent> | null = null;

  mostrar(): void {
    const texto = this.appTooltip();
    if (!texto || this.ref) return;
    const ref = createComponent(TooltipComponent, { environmentInjector: this.injector });
    ref.setInput('texto', texto);
    this.app.attachView(ref.hostView);
    document.body.appendChild(ref.location.nativeElement);
    ref.changeDetectorRef.detectChanges();
    this.ref = ref;

    const r = this.el.nativeElement.getBoundingClientRect();
    const t = ref.location.nativeElement as HTMLElement;
    const ancho = t.offsetWidth;
    let left: number;
    let top: number;
    if (this.posicion() === 'derecha') {
      left = r.right + 8;
      top = r.top + (r.height - t.offsetHeight) / 2;
    } else {
      left = r.left + (r.width - ancho) / 2;
      top = r.bottom + 6;
    }
    left = Math.max(4, Math.min(left, window.innerWidth - ancho - 4));
    top = Math.max(4, Math.min(top, window.innerHeight - t.offsetHeight - 4));
    t.style.left = `${left}px`;
    t.style.top = `${top}px`;
  }

  ocultar(): void {
    if (!this.ref) return;
    this.app.detachView(this.ref.hostView);
    this.ref.destroy();
    this.ref = null;
  }

  ngOnDestroy(): void {
    this.ocultar();
  }
}
