import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { IonContent, IonNote, IonSelect, IonSelectOption } from '@ionic/angular/standalone';
import type { ChartConfiguration, ChartData } from 'chart.js';
import { BaseChartDirective, provideCharts, withDefaultRegisterables } from 'ng2-charts';

import type { RangoFechas } from '../compartido/filtro-fechas.component';
import { FiltroFechasComponent } from '../compartido/filtro-fechas.component';
import { KpiCardComponent } from '../compartido/kpi-card.component';
import { TablaOfertasComponent } from '../compartido/tabla-ofertas.component';
import { ApiService } from '../core/api.service';
import type { Catalogos, Oferta, PanelResumen, SerieDiariaItem } from '../core/modelos';

import type { FiltrosPanelUi } from './formato';
import { construirConsultaPanel, datosCausas, datosSerieDiaria, LINEA_BASE, porcentaje } from './formato';

/** §11.8 / §12 Panel de la jefa (HU5). Solo rol jefa (guard en la ruta). */
@Component({
  selector: 'app-panel',
  imports: [
    IonContent,
    IonSelect,
    IonSelectOption,
    IonNote,
    RouterLink,
    BaseChartDirective,
    FiltroFechasComponent,
    KpiCardComponent,
    TablaOfertasComponent,
  ],
  providers: [provideCharts(withDefaultRegisterables())],
  template: `
    <ion-content class="ion-padding">
      <h1>Panel de la jefa</h1>
      <div class="filtros">
        <app-filtro-fechas (cambio)="cambiarFechas($event)" />
        <ion-select
          label="Centro"
          labelPlacement="floating"
          fill="outline"
          data-testid="filtro-centro"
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
          (ionChange)="fijar('especialidad_codigo', $any($event).detail.value)"
        >
          <ion-select-option value="">Todas</ion-select-option>
          @for (e of catalogos()?.especialidades ?? []; track e.codigo) {
            <ion-select-option [value]="e.codigo">{{ e.glosa }}</ion-select-option>
          }
        </ion-select>
      </div>

      @if (resumen(); as r) {
        <div class="kpis">
          <app-kpi-card titulo="Cupos liberados" [valor]="r.kpis.cupos_liberados" />
          <app-kpi-card titulo="Cupos recuperados" [valor]="r.kpis.cupos_recuperados" />
          <app-kpi-card titulo="Tasa de recuperación" [valor]="pct(r.kpis.tasa_recuperacion)" />
          <app-kpi-card titulo="Horas perdidas" [valor]="r.kpis.horas_perdidas" />
          <app-kpi-card titulo="Tasa de pérdida" [valor]="pct(r.kpis.tasa_perdida)" [detalle]="lineaBase" />
          @if (r.kpis.cancelaciones_sin_registro !== undefined) {
            <app-kpi-card titulo="Cancelaciones sin registro" [valor]="r.kpis.cancelaciones_sin_registro" />
          }
        </div>

        <h2>Cupos por día</h2>
        <div class="grafico">
          <canvas
            baseChart
            data-testid="grafico-dias"
            role="img"
            aria-label="Gráfico de barras: cupos liberados y recuperados por día"
            type="bar"
            [data]="datosDias()"
            [options]="opcionesBarras"
          ></canvas>
        </div>

        <h2>¿Por qué se pierden?</h2>
        <div class="grafico">
          <canvas
            baseChart
            data-testid="grafico-causas"
            role="img"
            aria-label="Gráfico de barras horizontales: causas por las que se pierden los cupos"
            type="bar"
            [data]="datosCausas()"
            [options]="opcionesHorizontal"
          ></canvas>
        </div>

        <h2>Motivos de cancelación</h2>
        <table data-testid="tabla-motivos">
          <thead>
            <tr>
              <th>Motivo</th>
              <th>Cantidad</th>
            </tr>
          </thead>
          <tbody>
            @for (m of r.motivos_cancelacion; track m.motivo) {
              <tr>
                <td>{{ m.etiqueta }}</td>
                <td>{{ m.cantidad }}</td>
              </tr>
            }
          </tbody>
        </table>

        <h2>Por especialidad</h2>
        <table data-testid="tabla-especialidades">
          <thead>
            <tr>
              <th>Especialidad</th>
              <th>Citas</th>
              <th>No asistió</th>
              <th>Liberados</th>
              <th>Recuperados</th>
              <th>Tasa</th>
            </tr>
          </thead>
          <tbody>
            @for (e of r.por_especialidad; track e.especialidad.codigo) {
              <tr data-testid="fila-especialidad">
                <td>{{ e.especialidad.glosa }}</td>
                <td>{{ e.citas_programadas }}</td>
                <td>{{ e.no_asistio }}</td>
                <td>{{ e.cupos_liberados }}</td>
                <td>{{ e.cupos_recuperados }}</td>
                <td>{{ pct(e.tasa_recuperacion) }}</td>
              </tr>
            }
          </tbody>
        </table>

        <h2>Embudo de ofertas</h2>
        <ul data-testid="embudo" class="embudo">
          <li>Total: {{ r.ofertas.total }}</li>
          <li>Aceptan: {{ r.ofertas.acepta }}</li>
          <li>Rechazan: {{ r.ofertas.rechaza }}</li>
          <li>No contestan: {{ r.ofertas.no_contesta }}</li>
          <li>Expiradas: {{ r.ofertas.expirada }}</li>
          <li>Pendientes: {{ r.ofertas.pendiente }}</li>
        </ul>
      }

      <h2>Últimas ofertas</h2>
      <app-tabla-ofertas [ofertas]="ultimas()" />
      <ion-note><a routerLink="/historial" data-testid="ver-historial">Ver historial completo</a></ion-note>
    </ion-content>
  `,
  styles: `
    .filtros,
    .kpis {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 12px;
    }
    .grafico {
      max-width: 720px;
    }
    table {
      border-collapse: collapse;
    }
    td,
    th {
      padding: 4px 12px;
      text-align: left;
    }
  `,
})
export class PanelPage {
  private readonly api = inject(ApiService);

  protected readonly lineaBase = LINEA_BASE;
  readonly catalogos = signal<Catalogos | null>(null);
  readonly filtros = signal<FiltrosPanelUi>({});
  readonly resumen = signal<PanelResumen | null>(null);
  readonly serie = signal<SerieDiariaItem[]>([]);
  readonly ultimas = signal<Oferta[]>([]);

  protected readonly opcionesBarras: ChartConfiguration<'bar'>['options'] = { responsive: true };
  protected readonly opcionesHorizontal: ChartConfiguration<'bar'>['options'] = {
    responsive: true,
    indexAxis: 'y',
  };

  constructor() {
    this.api.obtenerCatalogos().subscribe((c) => this.catalogos.set(c));
    this.api.listarOfertas({ pagina: 1, tamano: 20 }).subscribe((p) => this.ultimas.set(p.items));
    this.cargar();
  }

  protected pct(v: number | null): string {
    return porcentaje(v);
  }
  protected datosDias(): ChartData<'bar'> {
    return datosSerieDiaria(this.serie());
  }
  protected datosCausas(): ChartData<'bar'> {
    return datosCausas(this.resumen()?.causas_perdida ?? []);
  }

  cambiarFechas(r: RangoFechas): void {
    this.filtros.update((f) => ({ ...f, desde: r.desde, hasta: r.hasta }));
    this.cargar();
  }
  fijar(campo: 'centro_id' | 'especialidad_codigo', valor: string | null | undefined): void {
    this.filtros.update((f) => ({ ...f, [campo]: valor ?? '' }));
    this.cargar();
  }

  private cargar(): void {
    const q = construirConsultaPanel(this.filtros());
    this.api.obtenerPanelResumen(q).subscribe((r) => this.resumen.set(r));
    this.api.obtenerPanelSerieDiaria(q).subscribe((s) => this.serie.set(s));
  }
}
