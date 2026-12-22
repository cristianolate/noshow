import { Component, inject, signal } from '@angular/core';
import { IonButton, IonContent, IonInput, IonNote, IonSpinner, IonIcon } from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import { checkmarkCircleOutline, callOutline, chatbubbleEllipsesOutline } from 'ionicons/icons';

import { fechaCl, fechaHoraCl } from '../compartido/formato-fecha';
import { RiesgoBadgeComponent } from '../compartido/riesgo-badge.component';
import { TooltipDirective } from '../compartido/tooltip.directive';
import { ApiService } from '../core/api.service';
import type { RecordatorioItem, ResultadoRecordatorio, UltimoRecordatorio } from '../core/modelos';

export const LEYENDA_ORDEN =
  'Orden: primero pacientes con riesgo de inasistencia, luego por cantidad de inasistencias recientes y hora de la cita. No se envían mensajes reales.';

const ETIQUETA: Record<ResultadoRecordatorio, string> = {
  confirma: 'Confirmó',
  no_contesta: 'No contestó',
  mensaje_dejado: 'Dejó mensaje',
};

export function textoUltimo(u: UltimoRecordatorio | null): string {
  return u ? `${ETIQUETA[u.resultado]} · ${fechaHoraCl(u.registrado_en)} · ${u.usuario.nombre}` : 'Sin intentos';
}

/** §13 Recordatorios priorizados (S2). Solo secretaria (guard en la ruta). */
@Component({
  selector: 'app-recordatorios',
  imports: [IonIcon, TooltipDirective, IonContent, IonButton, IonInput, IonNote, IonSpinner, RiesgoBadgeComponent],
  template: `
    <ion-content class="ion-padding">
      <p data-testid="leyenda-orden">{{ leyenda }}</p>
      <ion-input
        label="Fecha"
        labelPlacement="floating"
        fill="outline"
        type="date"
        data-testid="filtro-fecha"
        [value]="fecha()"
        (ionChange)="cambiarFecha($any($event).detail.value)"
      ></ion-input>
      @if (cargando()) {
        <ion-spinner />
      }
      @if (!cargando() && items().length === 0) {
        <ion-note data-testid="sin-citas"
          >No hay citas agendadas para {{ fecha() ? fechaCl(fecha()) : 'esta fecha' }}. Elige otra fecha.</ion-note
        >
      }
      @for (it of items(); track it.cita_id) {
        <div class="fila" data-testid="recordatorio-fila" [attr.data-cita]="it.cita_id">
          <span class="prio" data-testid="prioridad">{{ it.prioridad_recordatorio }}</span>
          <app-riesgo-badge [riesgo]="it.riesgo_inasistencia" />
          <div class="datos">
            <strong
              ><span data-testid="hora">{{ hora(it.fecha_hora) }}</span> · {{ it.paciente.paciente_id }}</strong
            >
            <span>{{ it.especialidad.glosa }}</span>
            <ion-note data-testid="motivo">{{ it.motivo }}</ion-note>
            <ion-note data-testid="ultimo-intento">Último intento: {{ textoUltimo(it.ultimo_recordatorio) }}</ion-note>
          </div>
          <div class="acciones">
            <ion-button
              data-testid="btn-confirmo"
              class="primaria"
              size="small"
              fill="solid"
              aria-label="Confirmó"
              (click)="registrar(it, 'confirma')"
              ><ion-icon slot="start" name="checkmark-circle-outline"></ion-icon>Confirmó</ion-button
            >
            <ion-button
              data-testid="btn-no-contesto"
              size="small"
              appTooltip="No contestó"
              aria-label="No contestó"
              fill="outline"
              (click)="registrar(it, 'no_contesta')"
              ><ion-icon slot="icon-only" name="call-outline"></ion-icon
            ></ion-button>
            <ion-button
              data-testid="btn-mensaje"
              size="small"
              appTooltip="Dejé mensaje"
              aria-label="Dejé mensaje"
              fill="outline"
              (click)="registrar(it, 'mensaje_dejado')"
              ><ion-icon slot="icon-only" name="chatbubble-ellipses-outline"></ion-icon
            ></ion-button>
          </div>
        </div>
      }
    </ion-content>
  `,
  styles: `
    .fila {
      display: flex;
      gap: 12px;
      align-items: center;
      flex-wrap: wrap;
      padding: 12px 0;
      border-bottom: 1px solid var(--ion-color-light-shade, #ddd);
    }
    .prio {
      font-weight: 700;
      min-width: 2ch;
    }
    .datos {
      display: flex;
      flex-direction: column;
      flex: 1;
      min-width: 200px;
    }
    .acciones {
      display: flex;
      gap: 6px;
      align-items: center;
    }
    @media (max-width: 767px) {
      .acciones {
        width: 100%;
      }
      .primaria {
        flex: 1;
      }
    }
  `,
})
export class RecordatoriosPage {
  private readonly api = inject(ApiService);

  protected readonly leyenda = LEYENDA_ORDEN;
  protected readonly fechaCl = fechaCl;
  protected readonly textoUltimo = textoUltimo;
  readonly fecha = signal('');
  readonly items = signal<RecordatorioItem[]>([]);
  readonly cargando = signal(false);

  constructor() {
    addIcons({ checkmarkCircleOutline, callOutline, chatbubbleEllipsesOutline });
    this.cargar();
  }

  protected hora(iso: string): string {
    return fechaHoraCl(iso);
  }

  cambiarFecha(valor: string | null | undefined): void {
    this.fecha.set(valor ?? '');
    this.cargar();
  }

  registrar(it: RecordatorioItem, resultado: ResultadoRecordatorio): void {
    this.api.registrarRecordatorio({ cita_id: it.cita_id, resultado }).subscribe({
      next: (r) => {
        if (r.cita.estado !== 'agendada') {
          this.items.update((l) => this.renumerar(l.filter((x) => x.cita_id !== it.cita_id)));
        } else {
          const ultimo: UltimoRecordatorio = {
            resultado: r.recordatorio.resultado,
            registrado_en: r.recordatorio.registrado_en,
            usuario: r.recordatorio.usuario,
          };
          this.items.update((l) =>
            l.map((x) => (x.cita_id === it.cita_id ? { ...x, ultimo_recordatorio: ultimo } : x)),
          );
        }
      },
    });
  }

  private renumerar(l: RecordatorioItem[]): RecordatorioItem[] {
    return l.map((x, i) => ({ ...x, prioridad_recordatorio: i + 1 }));
  }

  private cargar(): void {
    this.cargando.set(true);
    const f = this.fecha();
    this.api.listarRecordatorios(f ? { fecha: f } : undefined).subscribe({
      next: (l) => {
        this.items.set(l);
        this.cargando.set(false);
      },
      error: () => this.cargando.set(false),
    });
  }
}
