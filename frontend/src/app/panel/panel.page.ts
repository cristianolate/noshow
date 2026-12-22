import { Component, inject, signal } from '@angular/core';
import { RouterLink } from '@angular/router';
import { IonButton, IonContent, IonIcon, IonSelect, IonSelectOption } from '@ionic/angular/standalone';
import type { ChartConfiguration, ChartData } from 'chart.js';
import { addIcons } from 'ionicons';
import { listOutline } from 'ionicons/icons';
import { BaseChartDirective, provideCharts, withDefaultRegisterables } from 'ng2-charts';

import type { RangoFechas } from '../compartido/filtro-fechas.component';
import { FiltroFechasComponent } from '../compartido/filtro-fechas.component';
import { KpiCardComponent } from '../compartido/kpi-card.component';
import { TablaOfertasComponent } from '../compartido/tabla-ofertas.component';
import { TooltipDirective } from '../compartido/tooltip.directive';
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
    IonButton,
    IonIcon,
    TooltipDirective,
    RouterLink,
    BaseChartDirective,
    FiltroFechasComponent,
    KpiCardComponent,
    TablaOfertasComponent,
  ],
  providers: [provideCharts(withDefaultRegisterables())],
  template: `
    <ion-content class="ion-padding">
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
          <app-kpi-card
            titulo="Cupos liberados"
            icono="alert-circle-outline"
            tono="warning"
            [valor]="r.kpis.cupos_liberados"
          />
          <app-kpi-card
            titulo="Cupos recuperados"
            icono="checkmark-circle-outline"
            tono="success"
            [valor]="r.kpis.cupos_recuperados"
          />
          <app-kpi-card
            titulo="Tasa de recuperación"
            icono="trending-up-outline"
            tono="tertiary"
            [valor]="pct(r.kpis.tasa_recuperacion)"
          />
          <app-kpi-card
            titulo="Horas perdidas"
            icono="hourglass-outline"
            tono="danger"
            [valor]="r.kpis.horas_perdidas"
          />
          <app-kpi-card
            titulo="Tasa de pérdida"
            icono="trending-down-outline"
            tono="danger"
            [valor]="pct(r.kpis.tasa_perdida)"
            [detalle]="lineaBase"
          />
          <app-kpi-card
            titulo="Cancelaciones sin registro"
            icono="remove-circle-outline"
            tono="primary"
            [valor]="r.kpis.cancelaciones_sin_registro"
          />
        </div>

        <div class="fila graficos">
          <section class="panel-card">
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
          </section>
          <section class="panel-card">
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
          </section>
        </div>

        <div class="fila tablas">
          <section class="panel-card">
            <h2>Motivos de cancelación</h2>
            <div class="tabla-scroll">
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
            </div>
          </section>
          <section class="panel-card">
            <h2>Embudo de ofertas</h2>
            <ul data-testid="embudo" class="embudo">
              <li>Total: {{ r.ofertas.total }}</li>
              <li>Aceptan: {{ r.ofertas.acepta }}</li>
              <li>Rechazan: {{ r.ofertas.rechaza }}</li>
              <li>No contestan: {{ r.ofertas.no_contesta }}</li>
              <li>Expiradas: {{ r.ofertas.expirada }}</li>
              <li>Pendientes: {{ r.ofertas.pendiente }}</li>
            </ul>
          </section>
        </div>

        <section class="panel-card">
          <h2>Por especialidad</h2>
          <div class="tabla-scroll">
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
          </div>
        </section>
      }

      <section class="panel-card">
        <div class="cabecera">
          <h2>Últimas ofertas</h2>
          <ion-button
            routerLink="/historial"
            fill="outline"
            data-testid="ver-historial"
            appTooltip="Ver historial completo"
            aria-label="Ver historial completo"
          >
            <ion-icon slot="icon-only" name="list-outline"></ion-icon>
          </ion-button>
        </div>
        <app-tabla-ofertas [ofertas]="ultimas()" />
      </section>
    </ion-content>
  `,
  styles: `
    .filtros {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      align-items: flex-start;
      margin-bottom: 16px;
    }
    .filtros app-filtro-fechas {
      flex: 0 1 380px;
    }
    .filtros ion-select {
      flex: 1 1 220px;
      max-width: 320px;
    }
    .kpis {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
      gap: 16px;
      margin-bottom: 16px;
    }
    .fila {
      display: grid;
      gap: 16px;
      margin-bottom: 16px;
    }
    .graficos {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
    .tablas {
      grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    }
    @media (max-width: 900px) {
      .graficos,
      .tablas {
        grid-template-columns: minmax(0, 1fr);
      }
    }
    .panel-card {
      background: #fff;
      border-radius: var(--app-radio, 8px);
      box-shadow: var(--app-sombra, 0 1px 4px rgba(0, 0, 0, 0.12));
      padding: 16px 18px;
      margin-bottom: 16px;
      min-width: 0;
    }
    .fila .panel-card {
      margin-bottom: 0;
    }
    .panel-card h2 {
      margin: 0 0 12px;
      font-size: 1.05rem;
    }
    .cabecera {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 8px;
    }
    .cabecera h2 {
      margin: 0;
    }
    .grafico {
      position: relative;
      height: 300px;
    }
    .tabla-scroll {
      overflow-x: auto;
    }
    table {
      width: 100%;
      border-collapse: collapse;
    }
    th {
      font-size: 0.75rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--ion-color-medium-shade, #5c5c5c);
      border-bottom: 2px solid var(--app-primary-soft, #f1eaf6);
    }
    td,
    th {
      padding: 8px 12px;
      text-align: left;
    }
    td {
      border-bottom: 1px solid #eee;
    }
    tbody tr:nth-child(even) {
      background: #faf8fc;
    }
    tbody tr:hover {
      background: var(--app-primary-soft, #f1eaf6);
    }
    td:not(:first-child),
    th:not(:first-child) {
      text-align: right;
    }
    .embudo {
      list-style: none;
      margin: 0;
      padding: 0;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
      gap: 10px;
    }
    .embudo li {
      padding: 10px 12px;
      border-radius: var(--app-radio, 8px);
      background: var(--app-primary-soft, #f1eaf6);
      font-size: 0.875rem;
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

  protected readonly opcionesBarras: ChartConfiguration<'bar'>['options'] = {
    responsive: true,
    maintainAspectRatio: false,
  };
  protected readonly opcionesHorizontal: ChartConfiguration<'bar'>['options'] = {
    responsive: true,
    maintainAspectRatio: false,
    indexAxis: 'y',
  };

  constructor() {
    addIcons({ listOutline });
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
