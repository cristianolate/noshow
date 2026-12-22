import { HttpErrorResponse } from '@angular/common/http';
import { Component, computed, inject, signal } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import {
  IonButton,
  IonChip,
  IonContent,
  IonNote,
  IonSpinner,
  IonTextarea,
  IonToggle,
  ToastController,
  IonIcon,
} from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import { checkmarkCircleOutline, closeCircleOutline, callOutline, sendOutline } from 'ionicons/icons';

import { fechaHoraCl } from '../compartido/formato-fecha';
import { RiesgoBadgeComponent } from '../compartido/riesgo-badge.component';
import { TablaOfertasComponent } from '../compartido/tabla-ofertas.component';
import { TooltipDirective } from '../compartido/tooltip.directive';
import { ApiService } from '../core/api.service';
import type { CandidatosRespuesta, CodigoError, CupoDetalle, ErrorApi, RespuestaOfertaEnviable } from '../core/modelos';
import { RelojService } from '../core/reloj.service';
import { UsuarioService } from '../core/usuario.service';

import { cuentaRegresiva, puedeOfrecer, puedeResponder } from './visibilidad';

const MOTIVOS: Record<string, string> = {
  TIENE_CITA_A_ESA_HORA: 'Ya tiene una cita a esa hora',
  YA_OFRECIDO_EN_ESTE_CUPO: 'Ya se le ofreció este cupo',
  OFERTA_PENDIENTE_EN_CUPO_SIMULTANEO: 'Tiene una oferta pendiente en otro cupo simultáneo',
};

/** Códigos 409 al aceptar: la UI indica registrar «Rechazó» con observación (§10.9). */
const CONFLICTOS_ACEPTAR: CodigoError[] = ['PACIENTE_CON_CITA_A_ESA_HORA', 'BOX_OCUPADO', 'LISTA_ESPERA_NO_ACTIVA'];

@Component({
  selector: 'app-cupo',
  imports: [
    IonIcon,
    TooltipDirective,
    IonContent,
    IonButton,
    IonChip,
    IonNote,
    IonSpinner,
    IonTextarea,
    IonToggle,
    RiesgoBadgeComponent,
    TablaOfertasComponent,
  ],
  template: `
    <ion-content class="ion-padding">
      @if (error()) {
        <p data-testid="error">No se pudo cargar el cupo.</p>
      } @else if (cupo(); as k) {
        <section class="tarjeta cabecera" data-testid="cabecera">
          <div>
            <h2>{{ k.especialidad.glosa }} · {{ fechaHora(k.fecha_hora) }}</h2>
            <p>
              {{ k.duracion_min }} min · {{ k.profesional_id }} · {{ k.box }} · cita de origen {{ k.cita_origen_id }}
            </p>
          </div>
          <div class="cabecera-chips">
            <ion-chip data-testid="estado-cupo">Cupo: {{ k.estado }}</ion-chip>
            <ion-chip data-testid="cuenta-regresiva" color="medium">{{ cuenta() }}</ion-chip>
          </div>
        </section>

        @if (k.cita_recuperada; as rec) {
          <div class="banner" data-testid="banner-recuperado">
            Cupo recuperado: cita {{ rec.cita_id }} creada para {{ rec.paciente.paciente_id }}
          </div>
        }
        @if (conflicto(); as msg) {
          <div class="banner-error" data-testid="aviso-conflicto">{{ msg }}</div>
        }

        @if (k.oferta_pendiente; as p) {
          <section class="tarjeta" data-testid="oferta-en-curso">
            <h3>Oferta en curso</h3>
            @if (ofertaPendiente(); as o) {
              <p>{{ o.paciente_id }} · {{ o.motivo }} · ofrecida {{ fechaHora(o.ofrecida_en) }}</p>
            } @else {
              <p>{{ p.paciente_id }}</p>
            }
            @if (puedeResponder()) {
              <ion-textarea
                label="Observación (opcional)"
                labelPlacement="floating"
                fill="outline"
                data-testid="observacion"
                [value]="observacion()"
                (ionInput)="observacion.set(($any($event).detail.value ?? '').toString())"
              ></ion-textarea>
              <div class="respuestas">
                <ion-button
                  class="btn-resp"
                  color="success"
                  data-testid="resp-acepta"
                  appTooltip="Aceptó"
                  aria-label="Aceptó"
                  (click)="responder('acepta')"
                  ><ion-icon slot="start" name="checkmark-circle-outline"></ion-icon
                  ><span class="txt">Aceptó</span></ion-button
                >
                <ion-button
                  class="btn-resp"
                  color="danger"
                  data-testid="resp-rechaza"
                  appTooltip="Rechazó"
                  aria-label="Rechazó"
                  (click)="responder('rechaza')"
                  ><ion-icon slot="start" name="close-circle-outline"></ion-icon
                  ><span class="txt">Rechazó</span></ion-button
                >
                <ion-button
                  class="btn-resp"
                  color="medium"
                  data-testid="resp-no-contesta"
                  appTooltip="No contestó"
                  aria-label="No contestó"
                  (click)="responder('no_contesta')"
                  ><ion-icon slot="start" name="call-outline"></ion-icon
                  ><span class="txt">No contestó</span></ion-button
                >
              </div>
            }
          </section>
        }

        <section class="tarjeta" data-testid="a-quien-ofrecer">
          <h3>A quién ofrecer</h3>
          @if (candidatos(); as c) {
            <p data-testid="criterio-orden">{{ c.criterio_orden }}</p>
            @if (c.candidatos.length === 0) {
              <ion-note data-testid="sin-candidatos">No hay candidatos elegibles.</ion-note>
            } @else {
              <table class="candidatos" data-testid="tabla-candidatos">
                <thead>
                  <tr>
                    <th>#</th>
                    <th>Paciente</th>
                    <th>Prioridad</th>
                    <th>Ingreso</th>
                    <th>Días en espera</th>
                    <th>Riesgo</th>
                    <th>Motivo</th>
                  </tr>
                </thead>
                <tbody>
                  @for (f of c.candidatos; track f.lista_espera_id) {
                    <tr data-testid="fila-candidato" [class.destacada]="f.posicion === 1">
                      <td data-etiqueta="#">{{ f.posicion }}</td>
                      <td data-etiqueta="Paciente">{{ f.paciente_id }}</td>
                      <td data-etiqueta="Prioridad">{{ f.prioridad }}</td>
                      <td data-etiqueta="Ingreso">{{ fechaIngreso(f.fecha_ingreso) }}</td>
                      <td data-etiqueta="Días en espera">{{ f.dias_en_espera }}</td>
                      <td data-etiqueta="Riesgo"><app-riesgo-badge [riesgo]="f.riesgo_inasistencia" /></td>
                      <td data-etiqueta="Motivo">{{ f.motivo }}</td>
                    </tr>
                  }
                </tbody>
              </table>
            }
            <ion-toggle
              data-testid="toggle-excluidos"
              [checked]="verExcluidos()"
              (ionChange)="verExcluidos.set($any($event).detail.checked)"
              >Ver excluidos y por qué</ion-toggle
            >
            @if (verExcluidos()) {
              <ul data-testid="lista-excluidos">
                @for (x of c.excluidos; track x.lista_espera_id) {
                  <li>{{ x.paciente_id }} ({{ x.prioridad }}): {{ motivo(x.motivo_exclusion) }}</li>
                } @empty {
                  <li>Sin excluidos.</li>
                }
              </ul>
            }
          }
          @if (puedeOfrecer(); as pac) {
            <ion-button
              class="btn-ofrecer"
              color="primary"
              data-testid="ofrecer"
              [appTooltip]="'Ofrecer a ' + pac"
              [attr.aria-label]="'Ofrecer a ' + pac"
              (click)="ofrecer()"
              ><ion-icon slot="start" name="send-outline"></ion-icon>Ofrecer a {{ pac }}</ion-button
            >
          }
        </section>

        <section class="tarjeta">
          <h3>Línea de tiempo de ofertas</h3>
          <app-tabla-ofertas [ofertas]="k.ofertas" />
        </section>
      } @else {
        <ion-spinner />
      }
    </ion-content>
  `,
  styles: `
    .tarjeta {
      background: #fff;
      border-radius: var(--app-radio, 8px);
      box-shadow: var(--app-sombra, 0 1px 4px rgba(0, 0, 0, 0.12));
      padding: 12px 16px;
      margin-bottom: 12px;
    }
    .tarjeta h2,
    .tarjeta h3,
    .tarjeta p {
      margin: 0 0 4px;
    }
    .cabecera {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }
    .banner {
      background: var(--ion-color-success);
      color: #000;
      padding: 12px;
      border-radius: var(--app-radio, 8px);
      margin: 8px 0;
    }
    .banner-error {
      background: #fff3cd;
      color: #000;
      padding: 12px;
      border-radius: var(--app-radio, 8px);
      margin: 8px 0;
    }
    .respuestas {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    .btn-resp {
      --padding-start: 0;
      --padding-end: 0;
      width: 44px;
      height: 44px;
      margin: 0;
    }
    .btn-resp .txt {
      display: none;
    }
    .btn-ofrecer {
      margin: 8px 0 0;
    }
    @media (max-width: 767px) {
      .respuestas {
        flex-direction: column;
      }
      .btn-resp {
        --padding-start: 12px;
        --padding-end: 12px;
        width: 100%;
      }
      .btn-resp .txt {
        display: inline;
      }
      .btn-ofrecer {
        width: 100%;
      }
    }
    table.candidatos {
      width: 100%;
      border-collapse: collapse;
    }
    th,
    td {
      padding: 6px 8px;
      text-align: left;
    }
    tr.destacada {
      background: var(--app-primary-soft, #f1eaf6);
      font-weight: 600;
    }
    @media (max-width: 767px) {
      table.candidatos thead {
        position: absolute;
        left: -9999px;
      }
      table.candidatos,
      table.candidatos tbody,
      table.candidatos tr,
      table.candidatos td {
        display: block;
      }
      table.candidatos tr {
        border: 1px solid rgba(0, 0, 0, 0.12);
        border-radius: var(--app-radio, 8px);
        padding: 4px 8px;
        margin-bottom: 8px;
      }
      table.candidatos tr.destacada {
        border: 2px solid var(--ion-color-primary);
      }
      table.candidatos td {
        display: flex;
        justify-content: space-between;
        gap: 12px;
        padding: 4px 0;
      }
      table.candidatos td::before {
        content: attr(data-etiqueta);
        font-weight: 400;
        color: var(--ion-color-medium-shade, #5c5c5c);
      }
    }
  `,
})
export class CupoPage {
  private readonly api = inject(ApiService);
  private readonly ruta = inject(ActivatedRoute);
  private readonly relojSvc = inject(RelojService);
  private readonly usuarioSvc = inject(UsuarioService);
  private readonly toasts = inject(ToastController);

  protected readonly fechaHora = fechaHoraCl;
  protected readonly fechaIngreso = (f: string): string => f.slice(0, 10).split('-').reverse().join('-');

  readonly cupo = signal<CupoDetalle | null>(null);
  readonly candidatos = signal<CandidatosRespuesta | null>(null);
  readonly error = signal(false);
  readonly observacion = signal('');
  readonly verExcluidos = signal(false);
  readonly conflicto = signal<string | null>(null);

  private get cupoId(): number {
    return Number(this.ruta.snapshot.paramMap.get('id'));
  }
  private readonly ahora = computed(() => this.relojSvc.reloj()?.ahora ?? null);
  private readonly rol = computed(() => this.usuarioSvc.usuarioActual()?.rol ?? null);

  readonly cuenta = computed(() => {
    const k = this.cupo();
    return k ? cuentaRegresiva(k.fecha_hora, this.ahora()) : '';
  });
  readonly ofertaPendiente = computed(() => {
    const k = this.cupo();
    return k?.ofertas.find((o) => o.respuesta === 'pendiente') ?? null;
  });
  /** Paciente de la fila 1 si «Ofrecer» corresponde; `null` si el botón debe ocultarse. */
  readonly puedeOfrecer = computed(() => {
    const k = this.cupo();
    const primero = this.candidatos()?.candidatos[0];
    if (!k || !primero || !puedeOfrecer(k, this.rol(), this.ahora(), true)) return null;
    return primero.paciente_id;
  });
  readonly puedeResponder = computed(() => {
    const k = this.cupo();
    return k !== null && puedeResponder(k, this.rol());
  });

  constructor() {
    addIcons({ checkmarkCircleOutline, closeCircleOutline, callOutline, sendOutline });
    this.cargar();
  }

  protected motivo(m: string): string {
    return MOTIVOS[m] ?? m;
  }

  cargar(): void {
    const id = this.cupoId;
    this.api.obtenerCupo(id).subscribe({
      next: (k) => {
        this.cupo.set(k);
        this.error.set(false);
      },
      error: () => this.error.set(true),
    });
    this.api.obtenerCandidatos(id, { incluir_excluidos: true }).subscribe({
      next: (c) => this.candidatos.set(c),
      error: () => this.candidatos.set(null),
    });
  }

  ofrecer(): void {
    this.conflicto.set(null);
    this.api.ofrecerCupo(this.cupoId).subscribe({
      next: () => this.cargar(),
      error: () => this.cargar(),
    });
  }

  responder(respuesta: RespuestaOfertaEnviable): void {
    const pendiente = this.cupo()?.oferta_pendiente;
    if (!pendiente) return;
    this.conflicto.set(null);
    const obs = this.observacion().trim();
    this.api.responderOferta(pendiente.oferta_id, { respuesta, observacion: obs || null }).subscribe({
      next: (r) => {
        this.observacion.set('');
        this.cargar();
        this.relojSvc.refrescar();
        if (r.siguiente_oferta) void this.avisar(`Se pasó a ${r.siguiente_oferta.paciente_id}`);
      },
      error: (e: unknown) => {
        const codigo =
          e instanceof HttpErrorResponse ? (e.error as Partial<ErrorApi> | null)?.error?.codigo : undefined;
        if (codigo && CONFLICTOS_ACEPTAR.includes(codigo)) {
          this.conflicto.set(
            'No se puede registrar la aceptación. Registra «Rechazó» con una observación que explique el motivo.',
          );
        }
        this.cargar();
      },
    });
  }

  private async avisar(mensaje: string): Promise<void> {
    const t = await this.toasts.create({ message: mensaje, color: 'success', duration: 5000 });
    await t.present();
  }
}
