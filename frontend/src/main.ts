import { provideHttpClient, withInterceptors } from '@angular/common/http';
import { LOCALE_ID } from '@angular/core';
import { bootstrapApplication } from '@angular/platform-browser';
import {
  RouteReuseStrategy,
  provideRouter,
  withComponentInputBinding,
  withPreloading,
  PreloadAllModules,
} from '@angular/router';
import { IonicRouteStrategy, provideIonicAngular } from '@ionic/angular/standalone';

import { AppComponent } from './app/app.component';
import { routes } from './app/app.routes';
import { errorInterceptor } from './app/core/error.interceptor';
import { LOCALE_APP, registrarLocale } from './app/core/locale';
import { usuarioInterceptor } from './app/core/usuario.interceptor';
import { mockApiInterceptor } from './app/mock/mock-api.interceptor';

registrarLocale();

bootstrapApplication(AppComponent, {
  providers: [
    { provide: RouteReuseStrategy, useClass: IonicRouteStrategy },
    { provide: LOCALE_ID, useValue: LOCALE_APP },
    provideIonicAngular(),
    // Simulador S1: responde /api/* en memoria si environment.useMock (se apaga en S2).
    provideHttpClient(withInterceptors([usuarioInterceptor, errorInterceptor, mockApiInterceptor])),
    provideRouter(routes, withPreloading(PreloadAllModules), withComponentInputBinding()),
  ],
});
