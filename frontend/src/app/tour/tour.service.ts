import { Injectable, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import type { Driver } from 'driver.js';
import { driver } from 'driver.js';

import type { RolUsuario } from '../core/modelos';

import { pasosTour } from './pasos';

const ESPERA_RENDER_MS = 400;

/** Tour guiado con Driver.js por rol (K5). No modifica datos: solo navega y resalta. */
@Injectable({ providedIn: 'root' })
export class TourService {
  private readonly router = inject(Router);
  private instancia: Driver | null = null;
  readonly activo = signal(false);

  async iniciar(rol: RolUsuario): Promise<void> {
    this.cerrar();
    const pasos = pasosTour(rol);
    await this.irA(pasos[0].ruta);
    const mover = async (delta: number, accion: () => void): Promise<void> => {
      const d = this.instancia;
      const idx = d?.getActiveIndex() ?? 0;
      const destino = pasos[idx + delta];
      if (destino && destino.ruta !== pasos[idx].ruta) await this.irA(destino.ruta);
      accion();
    };
    this.instancia = driver({
      showProgress: true,
      allowClose: true,
      nextBtnText: 'Siguiente',
      prevBtnText: 'Anterior',
      doneBtnText: 'Terminar',
      progressText: '{{current}} de {{total}}',
      steps: pasos.map((p) => ({
        // Sin elemento (p. ej. otra fecha) Driver.js muestra el paso centrado.
        element: () => (p.selector ? document.querySelector<HTMLElement>(p.selector) : null) as Element,
        popover: { title: p.titulo, description: p.descripcion },
      })),
      onNextClick: () => void mover(1, () => this.instancia?.moveNext()),
      onPrevClick: () => void mover(-1, () => this.instancia?.movePrevious()),
      onDestroyed: () => {
        this.instancia = null;
        this.activo.set(false);
      },
    });
    this.activo.set(true);
    this.instancia.drive();
  }

  cerrar(): void {
    const d = this.instancia;
    this.instancia = null;
    this.activo.set(false);
    d?.destroy();
  }

  private async irA(ruta: string): Promise<void> {
    if (!this.router.url.startsWith(ruta)) {
      await this.router.navigateByUrl(ruta);
      await new Promise((r) => setTimeout(r, ESPERA_RENDER_MS));
    }
  }
}
