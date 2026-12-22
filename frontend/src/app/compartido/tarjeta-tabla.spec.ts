import { Component } from '@angular/core';
import { TestBed } from '@angular/core/testing';

import { TarjetaTablaComponent } from './tarjeta-tabla.component';

@Component({
  template: `<app-tarjeta-tabla titulo="Eventos"
    ><table class="tabla-datos">
      <tr>
        <td>x</td>
      </tr>
    </table></app-tarjeta-tabla
  >`,
  imports: [TarjetaTablaComponent],
})
class HostComponent {}

describe('TarjetaTablaComponent', () => {
  it('muestra el título y proyecta la tabla', () => {
    const f = TestBed.createComponent(HostComponent);
    f.detectChanges();
    const el = f.nativeElement as HTMLElement;
    expect(el.querySelector('h2')?.textContent).toContain('Eventos');
    expect(el.querySelector('table.tabla-datos')).not.toBeNull();
  });
});
