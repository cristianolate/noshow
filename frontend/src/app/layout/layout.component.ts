import type { OnInit } from '@angular/core';
import { Component, inject } from '@angular/core';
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
  IonRouterOutlet,
  IonSplitPane,
  IonTitle,
  IonToolbar,
} from '@ionic/angular/standalone';
import { addIcons } from 'ionicons';
import {
  calendarOutline,
  notificationsOutline,
  shieldCheckmarkOutline,
  statsChartOutline,
  swapHorizontalOutline,
  timeOutline,
} from 'ionicons/icons';

import { RelojService } from '../core/reloj.service';
import { UsuarioService } from '../core/usuario.service';
import { TourService } from '../tour/tour.service';

import { PIE_FIJO, opcionesMenu, type OpcionMenu } from './menu';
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
    IonRouterOutlet,
    IonSplitPane,
    IonTitle,
    IonToolbar,
    RelojSistemaComponent,
  ],
})
export class LayoutComponent implements OnInit {
  private readonly router = inject(Router);
  private readonly relojes = inject(RelojService);
  readonly usuario = inject(UsuarioService).usuarioActual;
  private readonly tour = inject(TourService);
  readonly pie = PIE_FIJO;

  constructor() {
    addIcons({
      calendarOutline,
      notificationsOutline,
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
    return this.opciones().find((o) => url.startsWith(o.ruta))?.titulo ?? 'noshow';
  }

  verTour(): void {
    const u = this.usuario();
    if (u) void this.tour.iniciar(u.rol);
  }

  rolTexto(): string {
    return this.usuario()?.rol === 'jefa' ? 'Jefa' : 'Secretaria';
  }
}
