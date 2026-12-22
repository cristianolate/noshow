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

import { BarraFiltrosComponent } from '../compartido/barra-filtros.component';
import type { RangoFechas } from '../compartido/filtro-fechas.component';
import { FiltroFechasComponent } from '../compartido/filtro-fechas.component';
import { fechaHoraCl } from '../compartido/formato-fecha';
import { TarjetaTablaComponent } from '../compartido/tarjeta-tabla.component';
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
    TarjetaTablaComponent,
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
    BarraFiltrosComponent,
  ],
  template: `
    <ion-content class="ion-padding">
      <app-barra-filtros class="filtros" [activos]="filtrosActivos()" (limpiar)="limpiarFiltros()">
        @for (k of [claveFechas()]; track k) {
          <app-filtro-fechas (cambio)="cambiarFechas($event)" />
        }
        <ion-input
          label="Usuario (id)"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-usuario"
          [value]="filtros().usuario_id"
          inputmode="numeric"
          (ionInput)="fijar('usuario_id', $any($event).detail.value)"
        ></ion-input>
        <ion-input
          label="Paciente"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-paciente"
          placeholder="PAC-001"
          [value]="filtros().paciente_id"
          (ionInput)="fijar('paciente_id', $any($event).detail.value)"
        ></ion-input>
        <ion-select
          label="Acción"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-accion"
          [value]="filtros().accion"
          (ionChange)="fijar('accion', $any($event).detail.value)"
        >
          <ion-select-option value="">Todas</ion-select-option>
          @for (a of acciones; track a.valor) {
            <ion-select-option [value]="a.valor">{{ a.etiqueta }}</ion-select-option>
          }
        </ion-select>
      </app-barra-filtros>

      @if (cargando()) {
        <ion-spinner />
      }
      <app-tarjeta-tabla titulo="Eventos registrados">
        <table class="tabla-datos" data-testid="tabla-auditoria">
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
                <td data-label="Registrado">{{ fechaHora(e.registrado_en) }}</td>
                <td data-label="Usuario">{{ e.usuario?.nombre ?? '—' }}</td>
                <td data-label="Acción">{{ etiqueta(e.accion) }}</td>
                <td data-label="Interacción">{{ e.interaccion }}</td>
                <td data-label="Ruta">{{ e.metodo_http }} {{ e.ruta }}</td>
                <td data-label="Estado">{{ e.http_status }}</td>
                <td data-label="Entidades">
                  @if (e.entidades.length > 0) {
                    <details>
                      <summary>{{ textoEntidades(e.entidades.length, e.entidades_truncadas) }}</summary>
                      <ul class="entidades" data-testid="lista-entidades">
                        @for (en of e.entidades; track $index) {
                          <li>{{ en.tipo }}/{{ en.id }}</li>
                        }
                        @if (e.entidades_truncadas) {
                          <li>…</li>
                        }
                      </ul>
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
      </app-tarjeta-tabla>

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
    .filtros {
      margin-bottom: 12px;
    }
    .paginacion {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      align-items: center;
      justify-content: center;
      margin: 12px 0 72px;
    }
    table {
      font-size: 0.85rem;
    }
    /* Con poco ancho la tarjeta se desplaza en horizontal en vez de aplastar las columnas. */
    @media (min-width: 768px) {
      table {
        min-width: 860px;
      }
    }
    /* El detalle de entidades tiene ancho fijo y altura acotada: la columna no crece aunque haya muchas. */
    details {
      width: 240px;
      max-width: 100%;
    }
    @media (max-width: 767px) {
      details {
        width: 100%;
      }
    }
    summary {
      cursor: pointer;
    }
    .entidades {
      list-style: none;
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      max-height: 160px;
      overflow-y: auto;
      margin: 6px 0 0;
      padding: 6px;
      background: var(--app-primary-soft, #f1eaf6);
      border-radius: var(--app-radio, 8px);
    }
    .entidades li {
      padding: 2px 8px;
      background: #fff;
      border-radius: 999px;
      font-size: 0.75rem;
      overflow-wrap: anywhere;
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
  readonly claveFechas = signal(0);
  readonly filtrosActivos = computed(() => Object.values(this.filtros()).filter((v) => !!v).length);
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
  limpiarFiltros(): void {
    this.filtros.set({});
    this.claveFechas.update((k) => k + 1);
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
