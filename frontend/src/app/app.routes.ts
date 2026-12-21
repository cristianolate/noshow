import { inject } from '@angular/core';
import type { Routes } from '@angular/router';

import { rolGuard } from './core/rol.guard';
import { usuarioGuard } from './core/usuario.guard';
import { UsuarioService } from './core/usuario.service';
import { LayoutComponent } from './layout/layout.component';

/** Destino de la ruta `**`: `/agenda` con usuario o `/seleccionar-usuario` sin él (§11.1). */
export function redirigirComodin(): string {
  return inject(UsuarioService).usuarioActual() ? '/agenda' : '/seleccionar-usuario';
}

export const routes: Routes = [
  {
    path: 'seleccionar-usuario',
    loadComponent: () => import('./seleccionar-usuario/seleccionar-usuario.page').then((m) => m.SeleccionarUsuarioPage),
  },
  {
    path: '',
    component: LayoutComponent,
    canActivate: [usuarioGuard],
    children: [
      {
        path: 'agenda',
        loadComponent: () => import('./agenda/agenda.page').then((m) => m.AgendaPage),
      },
      {
        path: 'cupos/:id',
        canActivate: [usuarioGuard],
        loadComponent: () => import('./cupo/cupo.page').then((m) => m.CupoPage),
      },
      {
        path: 'historial',
        canActivate: [usuarioGuard],
        loadComponent: () => import('./historial/historial.page').then((m) => m.HistorialPage),
      },
      {
        path: 'recordatorios',
        canActivate: [rolGuard],
        data: { roles: ['secretaria'] },
        loadComponent: () => import('./recordatorios/recordatorios.page').then((m) => m.RecordatoriosPage),
      },
      {
        path: 'panel',
        canActivate: [rolGuard],
        data: { roles: ['jefa'] },
        loadComponent: () => import('./panel/panel.page').then((m) => m.PanelPage),
      },
      {
        path: 'auditoria',
        canActivate: [rolGuard],
        data: { roles: ['jefa'] },
        loadComponent: () => import('./auditoria/auditoria.page').then((m) => m.AuditoriaPage),
      },
      {
        path: 'home',
        loadComponent: () => import('./home/home.page').then((m) => m.HomePage),
      },
      { path: '', redirectTo: 'agenda', pathMatch: 'full' },
    ],
  },
  { path: '**', redirectTo: redirigirComodin },
];
