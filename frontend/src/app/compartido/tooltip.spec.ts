import { Component } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { describe, expect, it } from 'vitest';

import { TooltipDirective } from './tooltip.directive';

@Component({ template: `<button appTooltip="Ayuda">x</button>`, imports: [TooltipDirective] })
class HostComponent {}

describe('TooltipDirective', () => {
  it('muestra el texto al pasar el mouse y lo quita al salir', () => {
    const f = TestBed.createComponent(HostComponent);
    f.detectChanges();
    const b = f.nativeElement.querySelector('button') as HTMLElement;
    b.dispatchEvent(new Event('mouseenter'));
    expect(document.body.querySelector('app-tooltip')?.textContent).toContain('Ayuda');
    b.dispatchEvent(new Event('mouseleave'));
    expect(document.body.querySelector('app-tooltip')).toBeNull();
  });
});
