import { Component, computed, inject, signal } from '@angular/core';
import {
  IonButton,
  IonContent,
  IonInput,
  IonNote,
  IonSelect,
  IonSelectOption,
  IonSpinner,
  IonIcon,
} from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import { chevronBackOutline, chevronForwardOutline } from 'ionicons/icons';

import type { RangoFechas } from '../compartido/filtro-fechas.component';
import { FiltroFechasComponent } from '../compartido/filtro-fechas.component';
import { fechaHoraCl } from '../compartido/formato-fecha';
import { TooltipDirective } from '../compartido/tooltip.directive';
import { ApiService } from '../core/api.service';
import type { PaginaAuditoria } from '../core/modelos';

import type { FiltrosAuditoria } from './consulta';
import { ACCIONES, construirConsultaAuditoria, etiquetaAccion, TAMANO_PAGINA } from './consulta';

/** «45 entidades»; con `+` si el backend truncó la lista. */
export function textoEntidades(n: number, truncadas: boolean): string {
  return `${n}${truncadas ? '+' : ''} ${n === 1 ? 'entidad' : 'entidades'}`;
}

/** §10.12 / §11.1 Registro de auditoría (solo jefa). */
@Component({
  selector: 'app-auditoria',
  imports: [
    IonIcon,
    TooltipDirective,
    IonContent,
    IonSelect,
    IonSelectOption,
    IonInput,
    IonButton,
    IonNote,
    IonSpinner,
    FiltroFechasComponent,
  ],
  template: `
    <ion-content class="ion-padding">
      <div class="filtros">
        <app-filtro-fechas (cambio)="cambiarFechas($event)" />
        <ion-input
          label="Usuario (id)"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-usuario"
          inputmode="numeric"
          (ionInput)="fijar('usuario_id', $any($event).detail.value)"
        ></ion-input>
        <ion-input
          label="Paciente"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-paciente"
          placeholder="PAC-001"
          (ionInput)="fijar('paciente_id', $any($event).detail.value)"
        ></ion-input>
        <ion-select
          label="Acción"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-accion"
          (ionChange)="fijar('accion', $any($event).detail.value)"
        >
          <ion-select-option value="">Todas</ion-select-option>
          @for (a of acciones; track a.valor) {
            <ion-select-option [value]="a.valor">{{ a.etiqueta }}</ion-select-option>
          }
        </ion-select>
      </div>

      @if (cargando()) {
        <ion-spinner />
      }
      <table data-testid="tabla-auditoria">
        <thead>
          <tr>
            <th>Registrado</th>
            <th>Usuario</th>
            <th>Acción</th>
            <th>Interacción</th>
            <th>Ruta</th>
            <th>Estado</th>
            <th>Entidades</th>
          </tr>
        </thead>
        <tbody>
          @for (e of items(); track e.id) {
            <tr>
              <td>{{ fechaHora(e.registrado_en) }}</td>
              <td>{{ e.usuario?.nombre ?? '—' }}</td>
              <td>{{ etiqueta(e.accion) }}</td>
              <td>{{ e.interaccion }}</td>
              <td>{{ e.metodo_http }} {{ e.ruta }}</td>
              <td>{{ e.http_status }}</td>
              <td>
                @if (e.entidades.length > 0) {
                  <details>
                    <summary>{{ textoEntidades(e.entidades.length, e.entidades_truncadas) }}</summary>
                    @for (en of e.entidades; track $index) {
                      <span>{{ en.tipo }}/{{ en.id }} </span>
                    }
                    @if (e.entidades_truncadas) {
                      <span>…</span>
                    }
                  </details>
                } @else {
                  —
                }
              </td>
            </tr>
          } @empty {
            <tr>
              <td colspan="7">Sin eventos para los filtros elegidos.</td>
            </tr>
          }
        </tbody>
      </table>

      <div class="paginacion">
        <ion-button
          data-testid="pagina-anterior"
          size="small"
          appTooltip="Página anterior"
          aria-label="Página anterior"
          [disabled]="pagina() <= 1"
          (click)="irA(pagina() - 1)"
          ><ion-icon slot="icon-only" name="chevron-back-outline"></ion-icon
        ></ion-button>
        <ion-note data-testid="info-pagina">Página {{ pagina() }} de {{ paginas() }} · {{ total() }} eventos</ion-note>
        <ion-button
          data-testid="pagina-siguiente"
          size="small"
          appTooltip="Página siguiente"
          aria-label="Página siguiente"
          [disabled]="pagina() >= paginas()"
          (click)="irA(pagina() + 1)"
          ><ion-icon slot="icon-only" name="chevron-forward-outline"></ion-icon
        ></ion-button>
      </div>
    </ion-content>
  `,
  styles: `
    .filtros,
    .paginacion {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      align-items: center;
      margin-bottom: 12px;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.85rem;
    }
    th,
    td {
      text-align: left;
      padding: 4px 8px;
      border-bottom: 1px solid var(--ion-color-light-shade);
    }
  `,
})
export class AuditoriaPage {
  private readonly api = inject(ApiService);

  protected readonly acciones = ACCIONES;
  protected readonly etiqueta = etiquetaAccion;
  protected readonly fechaHora = fechaHoraCl;
  protected readonly textoEntidades = textoEntidades;
  readonly filtros = signal<FiltrosAuditoria>({});
  readonly pagina = signal(1);
  readonly datos = signal<PaginaAuditoria | null>(null);
  readonly cargando = signal(false);
  readonly items = computed(() => this.datos()?.items ?? []);
  readonly total = computed(() => this.datos()?.total ?? 0);
  readonly paginas = computed(() => Math.max(1, Math.ceil(this.total() / TAMANO_PAGINA)));

  constructor() {
    addIcons({ chevronBackOutline, chevronForwardOutline });
    this.cargar();
  }

  cambiarFechas(r: RangoFechas): void {
    this.filtros.update((f) => ({ ...f, desde: r.desde, hasta: r.hasta }));
    this.reiniciar();
  }
  fijar(campo: keyof FiltrosAuditoria, valor: string | null | undefined): void {
    this.filtros.update((f) => ({ ...f, [campo]: valor ?? '' }));
    this.reiniciar();
  }
  irA(pagina: number): void {
    this.pagina.set(Math.min(Math.max(1, pagina), this.paginas()));
    this.cargar();
  }

  private reiniciar(): void {
    this.pagina.set(1);
    this.cargar();
  }
  private cargar(): void {
    this.cargando.set(true);
    this.api.listarAuditoria(construirConsultaAuditoria(this.filtros(), this.pagina(), TAMANO_PAGINA)).subscribe({
      next: (d) => {
        this.datos.set(d);
        this.cargando.set(false);
      },
      error: () => this.cargando.set(false),
    });
  }
}
