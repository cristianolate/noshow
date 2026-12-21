import type { OnDestroy } from '@angular/core';
import { Injectable, inject, signal } from '@angular/core';

import { ApiService } from './api.service';
import type { Reloj } from './modelos';

export const INTERVALO_RELOJ_MS = 60_000;

/** Reloj del sistema: consulta `/api/sistema/reloj` al iniciar y cada 60 s (§11.2). */
@Injectable({ providedIn: 'root' })
export class RelojService implements OnDestroy {
  private readonly api = inject(ApiService);
  private temporizador: ReturnType<typeof setInterval> | null = null;
  readonly reloj = signal<Reloj | null>(null);

  iniciar(): void {
    if (this.temporizador) return;
    this.refrescar();
    this.temporizador = setInterval(() => this.refrescar(), INTERVALO_RELOJ_MS);
  }

  detener(): void {
    if (this.temporizador) clearInterval(this.temporizador);
    this.temporizador = null;
  }

  refrescar(): void {
    this.api.obtenerReloj().subscribe({ next: (r) => this.reloj.set(r), error: () => undefined });
  }

  fijar(ahora: string): void {
    this.api.fijarReloj({ ahora }).subscribe({ next: (r) => this.reloj.set(r), error: () => undefined });
  }

  reiniciar(): void {
    this.api.reiniciarReloj().subscribe({ next: (r) => this.reloj.set(r), error: () => undefined });
  }

  ngOnDestroy(): void {
    this.detener();
  }
}
