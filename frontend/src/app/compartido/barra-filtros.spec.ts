import { TestBed } from '@angular/core/testing';
import { vi } from 'vitest';

import { BarraFiltrosComponent } from './barra-filtros.component';

describe('BarraFiltrosComponent', () => {
  it('quita el listener de matchMedia al destruirse', () => {
    const quitar = vi.fn();
    const original = window.matchMedia;
    window.matchMedia = vi.fn().mockReturnValue({
      matches: false,
      addEventListener: vi.fn(),
      removeEventListener: quitar,
    });
    try {
      const f = TestBed.createComponent(BarraFiltrosComponent);
      f.detectChanges();
      f.destroy();
      expect(quitar).toHaveBeenCalledWith('change', expect.any(Function));
    } finally {
      window.matchMedia = original;
    }
  });
});
