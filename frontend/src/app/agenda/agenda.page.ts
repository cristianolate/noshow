import type { OnDestroy } from '@angular/core';
import { Component, computed, inject, signal } from '@angular/core';
import { Router } from '@angular/router';
import {
  AlertController,
  IonButton,
  IonChip,
  IonContent,
  IonNote,
  IonSearchbar,
  IonSegment,
  IonSegmentButton,
  IonSelect,
  IonSelectOption,
  ToastController,
  IonIcon,
} from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import {
  checkmarkOutline,
  walkOutline,
  medkitOutline,
  personRemoveOutline,
  closeOutline,
  ellipseOutline,
} from 'ionicons/icons';

import { BarraFiltrosComponent } from '../compartido/barra-filtros.component';
import { ChipsEstadoComponent } from '../compartido/chips-estado.component';
import { EstadoChipComponent } from '../compartido/estado-chip.component';
import type { EstadoVista } from '../compartido/estado-vista.component';
import { EstadoVistaComponent } from '../compartido/estado-vista.component';
import { fechaCl } from '../compartido/formato-fecha';
import { KpiCardComponent } from '../compartido/kpi-card.component';
import { RiesgoBadgeComponent } from '../compartido/riesgo-badge.component';
import { TooltipDirective } from '../compartido/tooltip.directive';
import { ApiService } from '../core/api.service';
import type { Agenda, AgruparPor, Catalogos, Cita, EstadoCita, GrupoAgenda, MotivoCancelacion } from '../core/modelos';
import { RelojService } from '../core/reloj.service';
import { UsuarioService } from '../core/usuario.service';

import type { BotonAccion } from './acciones';
import { avisoTrasTransicion, botonesAccion, horaCl } from './acciones';

export const INTERVALO_AGENDA_MS = 60_000;

const ICONOS_ACCION: Partial<Record<EstadoCita, string>> = {
  confirmada: 'checkmark-outline',
  llego: 'walk-outline',
  atendida: 'medkit-outline',
  no_asistio: 'person-remove-outline',
  cancelada: 'close-outline',
};

@Component({
  selector: 'app-agenda',
  imports: [
    IonIcon,
    TooltipDirective,
    IonContent,
    IonNote,
    IonButton,
    IonChip,
    IonSelect,
    IonSelectOption,
    IonSegment,
    IonSegmentButton,
    IonSearchbar,
    EstadoChipComponent,
    BarraFiltrosComponent,
    ChipsEstadoComponent,
    EstadoVistaComponent,
    RiesgoBadgeComponent,
    KpiCardComponent,
  ],
  template: `
    <ion-content class="ion-padding">
      <app-barra-filtros class="controles" [activos]="filtrosActivos()" (limpiar)="limpiarFiltros()">
        <ion-select
          label="Fecha"
          labelPlacement="floating"
          fill="outline"
          data-testid="selector-fecha"
          [value]="fecha()"
          (ionChange)="cambiarFecha($any($event).detail.value)"
        >
          @for (f of fechasDisponibles(); track f) {
            <ion-select-option [value]="f">{{ fechaCl(f) }}</ion-select-option>
          }
        </ion-select>
        <ion-select
          label="Centro"
          labelPlacement="floating"
          fill="outline"
          data-testid="selector-centro"
          [value]="centro()"
          (ionChange)="cambiarCentro($any($event).detail.value)"
        >
          @for (c of catalogos()?.centros ?? []; track c.centro_id) {
            <ion-select-option [value]="c.centro_id">{{ c.nombre }}</ion-select-option>
          }
        </ion-select>
        <ion-searchbar
          placeholder="Buscar por código de paciente"
          data-testid="buscador"
          (ionInput)="busqueda.set(($any($event).detail.value ?? '').toString())"
        ></ion-searchbar>
      </app-barra-filtros>
      <ion-segment class="agrupacion" [value]="agruparPor()" (ionChange)="cambiarAgrupacion($any($event).detail.value)">
        <ion-segment-button value="profesional">Por profesional</ion-segment-button>
        <ion-segment-button value="box">Por box</ion-segment-button>
      </ion-segment>

      <app-chips-estado
        [conteos]="agenda()?.resumen?.por_estado ?? {}"
        [activos]="estadosActivos()"
        (alternar)="alternarEstado($event)"
      />

      <app-estado-vista
        [estado]="vista()"
        testidError="error"
        testidVacio="agenda-vacia"
        mensajeError="No se pudo cargar la agenda."
        mensajeVacio="Este centro no tiene agenda cargada para esta fecha. Los datos de demostración solo incluyen agenda del centro CEN-01; elige otro centro o fecha para ver citas."
        (reintentar)="reintentar()"
      >
        @if (agenda()) {
          <div class="kpi-grid" data-testid="resumen">
            <app-kpi-card titulo="Total de citas" icono="stats-chart-outline" [valor]="agenda()!.resumen.total" />
            <app-kpi-card
              titulo="Pacientes en riesgo"
              icono="alert-circle-outline"
              tono="danger"
              [valor]="agenda()!.resumen.pacientes_en_riesgo"
            />
            <app-kpi-card
              titulo="Cupos abiertos"
              icono="hourglass-outline"
              tono="success"
              [valor]="agenda()!.resumen.cupos_abiertos"
            />
          </div>

          <div class="lista">
            @for (g of gruposFiltrados(); track g.clave) {
              <div class="grupo" data-testid="grupo">{{ g.etiqueta }}</div>
              @for (c of g.citas; track c.cita_id) {
                <div class="cita" data-testid="cita" [attr.data-cita]="c.cita_id">
                  <div class="cita-datos">
                    <strong class="cita-titulo">
                      {{ hora(c.fecha_hora) }}–{{ hora(c.fecha_hora_fin) }} · {{ c.paciente.paciente_id }}
                      <app-riesgo-badge [riesgo]="c.riesgo_inasistencia" />
                      @if (c.origen === 'recuperada') {
                        <ion-chip color="success" data-testid="recuperada">Recuperada</ion-chip>
                      }
                    </strong>
                    <span class="cita-detalle" [attr.title]="'N231 ' + c.especialidad.codigo">
                      {{ c.especialidad.glosa }} · {{ agruparPor() === 'box' ? c.profesional_id : c.box }}
                      @if (c.tipo_consulta) {
                        · {{ c.tipo_consulta.glosa }}
                      }
                    </span>
                  </div>
                  <div class="cita-acciones">
                    <app-estado-chip [estado]="c.estado" />
                    @if (c.cupo; as cupo) {
                      <ion-chip data-testid="chip-cupo" (click)="irACupo(cupo.cupo_id)"
                        >Cupo: {{ cupo.estado }}</ion-chip
                      >
                    }
                    @for (b of botones(c); track b.destino) {
                      <ion-button
                        class="btn-icono"
                        size="small"
                        [color]="b.color"
                        [attr.data-testid]="'accion-' + b.destino"
                        [appTooltip]="b.etiqueta"
                        [attr.aria-label]="b.etiqueta"
                        (click)="accionar(c, b)"
                      >
                        <ion-icon slot="icon-only" [name]="icono(b.destino)"></ion-icon>
                      </ion-button>
                    }
                  </div>
                </div>
              }
            }
          </div>
          @if (gruposFiltrados().length === 0) {
            <ion-note>Ninguna cita coincide con los filtros.</ion-note>
          }
        }
      </app-estado-vista>
    </ion-content>
  `,
  styles: `
    .controles {
      --filtros-display: grid;
      --filtros-columnas: minmax(0, 1fr);
    }
    @media (min-width: 768px) {
      .controles {
        --filtros-columnas: minmax(150px, 1fr) minmax(150px, 1fr);
      }
    }
    /* Fecha, centro y búsqueda en una sola fila, con «Limpiar» al final. Las pestañas van fuera de la barra para verse también en móvil. */
    @media (min-width: 992px) {
      .controles {
        --filtros-columnas: 180px minmax(180px, 1fr) minmax(220px, 1.2fr) auto;
      }
    }
    .agrupacion {
      max-width: 420px;
      margin-top: 8px;
    }
    .controles ion-searchbar {
      padding: 0;
    }
    .lista {
      background: #fff;
      border-radius: var(--app-radio, 8px);
      box-shadow: var(--app-sombra, 0 1px 4px rgba(0, 0, 0, 0.12));
      overflow: hidden;
    }
    .grupo {
      padding: 6px 16px;
      font-weight: 600;
      font-size: 0.8125rem;
      background: var(--app-primary-soft, #f1eaf6);
      color: var(--ion-color-primary);
    }
    .cita {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px 16px;
      padding: 6px 16px;
      border-bottom: 1px solid rgba(0, 0, 0, 0.08);
    }
    .cita-datos {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .cita-titulo {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 4px;
    }
    .cita-detalle {
      font-size: 0.8125rem;
      color: var(--ion-color-medium-shade, #5c5c5c);
    }
    .cita-acciones {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 4px;
      justify-content: flex-end;
    }
    .cita-acciones ion-chip {
      margin: 0;
    }
    .btn-icono {
      --padding-start: 0;
      --padding-end: 0;
      width: 36px;
      height: 36px;
      margin: 0;
    }
    @media (max-width: 767px) {
      .cita {
        flex-direction: column;
        align-items: stretch;
      }
      .cita-acciones {
        justify-content: flex-start;
      }
    }
  `,
})
export class AgendaPage implements OnDestroy {
  private readonly api = inject(ApiService);
  private readonly router = inject(Router);
  private readonly relojSvc = inject(RelojService);
  private readonly usuarioSvc = inject(UsuarioService);
  private readonly alertas = inject(AlertController);
  private readonly toasts = inject(ToastController);
  private temporizador: ReturnType<typeof setInterval> | null = null;

  protected readonly fechaCl = fechaCl;
  protected readonly hora = horaCl;

  readonly catalogos = signal<Catalogos | null>(null);
  readonly agenda = signal<Agenda | null>(null);
  readonly error = signal(false);
  readonly fecha = signal<string | null>(null);
  readonly centro = signal<string | null>(null);
  readonly agruparPor = signal<AgruparPor>('profesional');
  readonly busqueda = signal('');
  readonly estadosActivos = signal<ReadonlySet<EstadoCita>>(new Set());

  /** `fechas_con_agenda` + fecha de referencia, sin repetidos (§11.4). */
  readonly fechasDisponibles = computed(() => {
    const ref = this.relojSvc.reloj()?.fecha_referencia;
    const todas = new Set([...(this.catalogos()?.fechas_con_agenda ?? []), ...(ref ? [ref] : [])]);
    return [...todas].sort();
  });

  readonly gruposFiltrados = computed<GrupoAgenda[]>(() => {
    const q = this.busqueda().trim().toLowerCase();
    const activos = this.estadosActivos();
    return (this.agenda()?.grupos ?? [])
      .map((g) => ({
        ...g,
        citas: g.citas.filter(
          (c) =>
            (activos.size === 0 || activos.has(c.estado)) &&
            (q === '' || c.paciente.paciente_id.toLowerCase().includes(q)),
        ),
      }))
      .filter((g) => g.citas.length > 0);
  });

  icono(destino: EstadoCita): string {
    return ICONOS_ACCION[destino] ?? 'ellipse-outline';
  }

  constructor() {
    addIcons({ checkmarkOutline, walkOutline, medkitOutline, personRemoveOutline, closeOutline, ellipseOutline });
    this.api.obtenerCatalogos().subscribe({
      next: (cat) => {
        this.catalogos.set(cat);
        this.centro.set(this.usuarioSvc.usuarioActual()?.centro_id ?? cat.centros[0]?.centro_id ?? null);
        this.fecha.set(this.relojSvc.reloj()?.fecha_referencia ?? cat.fechas_con_agenda[0] ?? null);
        this.cargar();
      },
      error: () => this.error.set(true),
    });
    this.temporizador = setInterval(() => this.cargar(), INTERVALO_AGENDA_MS);
  }

  ngOnDestroy(): void {
    if (this.temporizador) clearInterval(this.temporizador);
  }

  cargar(): void {
    const fecha = this.fecha();
    const centro = this.centro();
    if (!fecha || !centro) return;
    this.api.obtenerAgenda({ fecha, centro_id: centro, agrupar_por: this.agruparPor() }).subscribe({
      next: (a) => {
        this.agenda.set(a);
        this.error.set(false);
      },
      error: () => this.error.set(true),
    });
  }

  cambiarFecha(f: string): void {
    this.fecha.set(f);
    this.cargar();
  }
  cambiarCentro(c: string): void {
    this.centro.set(c);
    this.cargar();
  }
  cambiarAgrupacion(a: AgruparPor): void {
    if (a === this.agruparPor()) return;
    this.agruparPor.set(a);
    this.cargar();
  }
  readonly vista = computed<EstadoVista>(() => {
    if (this.error()) return 'error';
    const a = this.agenda();
    if (a === null) return 'cargando';
    return a.resumen.total === 0 ? 'vacio' : 'datos';
  });

  readonly filtrosActivos = computed(() => (this.busqueda().trim() ? 1 : 0) + this.estadosActivos().size);

  limpiarFiltros(): void {
    this.busqueda.set('');
    this.estadosActivos.set(new Set());
  }

  reintentar(): void {
    this.error.set(false);
    this.cargar();
  }

  alternarEstado(e: EstadoCita): void {
    const s = new Set(this.estadosActivos());
    if (!s.delete(e)) s.add(e);
    this.estadosActivos.set(s);
  }

  protected botones(c: Cita): BotonAccion[] {
    return botonesAccion(c, this.relojSvc.reloj()?.ahora ?? null, this.usuarioSvc.usuarioActual()?.rol ?? null);
  }

  protected irACupo(id: number): void {
    void this.router.navigateByUrl(`/cupos/${id}`);
  }

  async accionar(c: Cita, b: BotonAccion): Promise<void> {
    if (b.destino !== 'cancelada') {
      this.transicionar(c, { estado_destino: b.destino });
      return;
    }
    const motivos = this.catalogos()?.motivos_cancelacion ?? [];
    // Ionic no admite radios y textarea en una misma alerta: motivo primero, observación después.
    const alertaMotivo = await this.alertas.create({
      header: 'Cancelar cita',
      subHeader: `${c.cita_id} · ${c.paciente.paciente_id}`,
      inputs: motivos.map((m, i) => ({ type: 'radio' as const, label: m.etiqueta, value: m.valor, checked: i === 0 })),
      buttons: [
        { text: 'Volver', role: 'cancel' },
        { text: 'Siguiente', role: 'confirm' },
      ],
    });
    await alertaMotivo.present();
    const r1 = await alertaMotivo.onDidDismiss();
    if (r1.role !== 'confirm') return;
    const motivo = (r1.data?.values ?? motivos[0]?.valor) as MotivoCancelacion;
    const alertaObs = await this.alertas.create({
      header: 'Observación (opcional)',
      inputs: [{ type: 'textarea' as const, name: 'observacion', placeholder: 'Observación' }],
      buttons: [
        { text: 'Volver', role: 'cancel' },
        { text: 'Cancelar cita', role: 'confirm' },
      ],
    });
    await alertaObs.present();
    const r2 = await alertaObs.onDidDismiss();
    if (r2.role !== 'confirm') return;
    const obs = (r2.data?.values as { observacion?: string } | undefined)?.observacion;
    this.transicionar(c, {
      estado_destino: 'cancelada',
      motivo_cancelacion: motivo,
      observacion: obs || null,
    });
  }

  private transicionar(c: Cita, entrada: Parameters<ApiService['transicionarCita']>[1]): void {
    this.api.transicionarCita(c.cita_id, entrada).subscribe({
      next: (r) => {
        this.cargar();
        this.relojSvc.refrescar();
        const aviso = avisoTrasTransicion(r);
        if (aviso) void this.mostrarAviso(aviso);
      },
      error: () => this.cargar(),
    });
  }

  private async mostrarAviso(aviso: NonNullable<ReturnType<typeof avisoTrasTransicion>>): Promise<void> {
    const cupoId = aviso.cupoId;
    const t = await this.toasts.create({
      message: aviso.mensaje,
      color: aviso.color,
      duration: 8000,
      buttons: cupoId === undefined ? [] : [{ text: 'Ver cupo', handler: () => this.irACupo(cupoId) }],
    });
    await t.present();
  }
}
