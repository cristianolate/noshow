import { Component, computed, inject, signal } from '@angular/core';
import {
  IonButton,
  IonContent,
  IonInput,
  IonNote,
  IonSelect,
  IonSelectOption,
  IonSpinner,
  ToastController,
  IonIcon,
} from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import { chevronBackOutline, chevronForwardOutline, downloadOutline } from 'ionicons/icons';

import { BarraFiltrosComponent } from '../compartido/barra-filtros.component';
import type { RangoFechas } from '../compartido/filtro-fechas.component';
import { FiltroFechasComponent } from '../compartido/filtro-fechas.component';
import { TablaOfertasComponent } from '../compartido/tabla-ofertas.component';
import { TooltipDirective } from '../compartido/tooltip.directive';
import { ApiService } from '../core/api.service';
import type { Catalogos, PaginaOfertas, RespuestaOferta } from '../core/modelos';

import type { FiltrosHistorial } from './consulta';
import { asegurarBom, construirConsulta, nombreExportacion, TAMANO_PAGINA, totalPaginas } from './consulta';

const RESPUESTAS: { valor: RespuestaOferta; etiqueta: string }[] = [
  { valor: 'pendiente', etiqueta: 'Pendiente' },
  { valor: 'acepta', etiqueta: 'Aceptó' },
  { valor: 'rechaza', etiqueta: 'Rechazó' },
  { valor: 'no_contesta', etiqueta: 'No contestó' },
  { valor: 'expirada', etiqueta: 'Expirada' },
];

/** §11.7 Historial de ofertas (HU5). */
@Component({
  selector: 'app-historial',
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
    BarraFiltrosComponent,
    FiltroFechasComponent,
    TablaOfertasComponent,
  ],
  template: `
    <ion-content class="ion-padding">
      <app-barra-filtros class="controles" [activos]="filtrosActivos()" (limpiar)="limpiarFiltros()">
        @for (k of [claveFechas()]; track k) {
          <app-filtro-fechas (cambio)="cambiarFechas($event)" />
        }
        <ion-select
          label="Centro"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-centro"
          [value]="filtros().centro_id"
          (ionChange)="fijar('centro_id', $any($event).detail.value)"
        >
          <ion-select-option value="">Todos</ion-select-option>
          @for (c of catalogos()?.centros ?? []; track c.centro_id) {
            <ion-select-option [value]="c.centro_id">{{ c.nombre }}</ion-select-option>
          }
        </ion-select>
        <ion-select
          label="Especialidad"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-especialidad"
          [value]="filtros().especialidad_codigo"
          (ionChange)="fijar('especialidad_codigo', $any($event).detail.value)"
        >
          <ion-select-option value="">Todas</ion-select-option>
          @for (e of catalogos()?.especialidades ?? []; track e.codigo) {
            <ion-select-option [value]="e.codigo">{{ e.glosa }}</ion-select-option>
          }
        </ion-select>
        <ion-select
          label="Respuesta"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-respuesta"
          [value]="filtros().respuesta"
          (ionChange)="fijar('respuesta', $any($event).detail.value)"
        >
          <ion-select-option value="">Todas</ion-select-option>
          @for (r of respuestas; track r.valor) {
            <ion-select-option [value]="r.valor">{{ r.etiqueta }}</ion-select-option>
          }
        </ion-select>
        <ion-input
          label="Paciente"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-paciente"
          placeholder="PAC-001"
          [value]="filtros().paciente_id"
          (ionInput)="fijar('paciente_id', $any($event).detail.value)"
        ></ion-input>
      </app-barra-filtros>

      <div class="resumen" data-testid="resumen-resultados">
        <ion-note data-testid="total-resultados">{{ total() }} ofertas</ion-note>
        <ion-button data-testid="exportar-csv" fill="outline" size="small" (click)="exportar()"
          ><ion-icon slot="start" name="download-outline"></ion-icon>Exportar CSV</ion-button
        >
      </div>

      @if (cargando()) {
        <ion-spinner />
      }
      <app-tabla-ofertas [ofertas]="items()" />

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
        <ion-note data-testid="info-pagina">Página {{ pagina() }} de {{ paginas() }} · {{ total() }} ofertas</ion-note>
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
    .controles {
      margin-bottom: 12px;
    }
    .resumen,
    .paginacion {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 12px;
    }
    .paginacion {
      justify-content: center;
      margin-top: 12px;
      margin-bottom: 72px;
    }
  `,
})
export class HistorialPage {
  private readonly api = inject(ApiService);
  private readonly toast = inject(ToastController);

  protected readonly respuestas = RESPUESTAS;
  readonly catalogos = signal<Catalogos | null>(null);
  readonly filtros = signal<FiltrosHistorial>({});
  readonly pagina = signal(1);
  readonly datos = signal<PaginaOfertas | null>(null);
  readonly cargando = signal(false);
  readonly items = computed(() => this.datos()?.items ?? []);
  readonly total = computed(() => this.datos()?.total ?? 0);
  readonly claveFechas = signal(0);
  readonly filtrosActivos = computed(() => Object.values(this.filtros()).filter((v) => !!v).length);
  readonly paginas = computed(() => totalPaginas(this.total(), TAMANO_PAGINA));

  constructor() {
    addIcons({ chevronBackOutline, chevronForwardOutline, downloadOutline });
    this.api.obtenerCatalogos().subscribe((c) => this.catalogos.set(c));
    this.cargar();
  }

  cambiarFechas(r: RangoFechas): void {
    this.filtros.update((f) => ({ ...f, desde: r.desde, hasta: r.hasta }));
    this.reiniciar();
  }
  fijar(campo: keyof FiltrosHistorial, valor: string | null | undefined): void {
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
    this.api.listarOfertas(construirConsulta(this.filtros(), this.pagina(), TAMANO_PAGINA)).subscribe({
      next: (d) => {
        this.datos.set(d);
        this.cargando.set(false);
      },
      error: () => this.cargando.set(false),
    });
  }

  exportar(): void {
    this.api.exportarOfertasCsv(construirConsulta(this.filtros(), 1, TAMANO_PAGINA, false)).subscribe({
      next: (csv) => {
        const url = URL.createObjectURL(new Blob([asegurarBom(csv)], { type: 'text/csv;charset=utf-8' }));
        const a = document.createElement('a');
        a.href = url;
        a.download = nombreExportacion();
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        void this.toast.create({ message: 'CSV exportado.', duration: 2500 }).then((t) => t.present());
      },
    });
  }
}
