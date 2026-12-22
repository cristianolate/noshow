import type { OnInit } from '@angular/core';
import { Component, inject, signal, viewChild } from '@angular/core';
import { Router, RouterLink, RouterLinkActive } from '@angular/router';
import {
  IonButton,
  IonButtons,
  IonContent,
  IonFooter,
  IonHeader,
  IonIcon,
  IonItem,
  IonLabel,
  IonList,
  IonMenu,
  IonMenuButton,
  IonMenuToggle,
  IonPopover,
  IonRouterOutlet,
  IonSplitPane,
  IonTitle,
  IonToolbar,
} from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import {
  calendarOutline,
  chevronBackOutline,
  chevronForwardOutline,
  helpCircleOutline,
  menuOutline,
  notificationsOutline,
  personCircleOutline,
  shieldCheckmarkOutline,
  statsChartOutline,
  swapHorizontalOutline,
  timeOutline,
} from 'ionicons/icons';

import { TooltipDirective } from '../compartido/tooltip.directive';
import { RelojService } from '../core/reloj.service';
import { UsuarioService } from '../core/usuario.service';
import { TourService } from '../tour/tour.service';

import { PIE_FIJO, guardarPreferenciaMenu, menuColapsadoInicial, opcionesMenu, type OpcionMenu } from './menu';
import { RelojSistemaComponent } from './reloj-sistema.component';

/** Marco de la app: split-pane con menú por rol, barra superior y pie fijo (§11.3). */
@Component({
  selector: 'app-layout',
  templateUrl: 'layout.component.html',
  styleUrls: ['layout.component.scss'],
  imports: [
    RouterLink,
    RouterLinkActive,
    IonButton,
    IonButtons,
    IonContent,
    IonFooter,
    IonHeader,
    IonIcon,
    IonItem,
    IonLabel,
    IonList,
    IonMenu,
    IonMenuButton,
    IonMenuToggle,
    IonPopover,
    IonRouterOutlet,
    IonSplitPane,
    IonTitle,
    IonToolbar,
    RelojSistemaComponent,
    TooltipDirective,
  ],
})
export class LayoutComponent implements OnInit {
  private readonly router = inject(Router);
  private readonly relojes = inject(RelojService);
  readonly usuario = inject(UsuarioService).usuarioActual;
  private readonly tour = inject(TourService);
  readonly pie = PIE_FIJO;
  /** Menú lateral contraído (se recuerda entre visitas). */
  readonly colapsado = signal(menuColapsadoInicial());

  alternarMenu(): void {
    const v = !this.colapsado();
    this.colapsado.set(v);
    guardarPreferenciaMenu(v ? 'colapsado' : 'expandido');
  }

  constructor() {
    addIcons({
      calendarOutline,
      chevronBackOutline,
      chevronForwardOutline,
      helpCircleOutline,
      menuOutline,
      notificationsOutline,
      personCircleOutline,
      shieldCheckmarkOutline,
      statsChartOutline,
      swapHorizontalOutline,
      timeOutline,
    });
  }

  ngOnInit(): void {
    this.relojes.iniciar();
  }

  opciones(): OpcionMenu[] {
    const u = this.usuario();
    return u ? opcionesMenu(u.rol) : [];
  }

  titulo(): string {
    const url = this.router.url;
    const o = this.opciones().find((x) => url.startsWith(x.ruta));
    return o?.tituloPagina ?? o?.titulo ?? 'No-Show';
  }

  private readonly popover = viewChild(IonPopover);

  /** Cierra el popover antes de iniciar el tour, para que no tape el resaltado. */
  async verTourMovil(): Promise<void> {
    await this.popover()?.dismiss();
    this.verTour();
  }

  verTour(): void {
    const u = this.usuario();
    if (u) void this.tour.iniciar(u.rol);
  }

  rolTexto(): string {
    return this.usuario()?.rol === 'jefa' ? 'Jefa' : 'Secretaria';
  }
}
