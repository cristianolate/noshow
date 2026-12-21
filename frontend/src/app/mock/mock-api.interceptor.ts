/**
 * Simulador de desarrollo; no es la implementación oficial de las reglas (ver S2).
 *
 * Interceptor HTTP que responde `/api/*` con el simulador en memoria cuando `environment.useMock`
 * es verdadero. Con `useMock=false` deja pasar la petición al backend real (Sprint 2).
 */
import { HttpErrorResponse, HttpHeaders, HttpResponse, type HttpInterceptorFn } from '@angular/common/http';
import { of, throwError } from 'rxjs';
import { delay } from 'rxjs/operators';

import { environment } from '../../environments/environment';

import fixtures from './fixtures.json';
import { RelojSimulado } from './reloj-simulado';
import { SimuladorApi, type Fixtures } from './simulador-api';

let simulador: SimuladorApi | null = null;

function obtenerSimulador(): SimuladorApi {
  if (!simulador) {
    const almacen = typeof localStorage === 'undefined' ? null : localStorage;
    simulador = new SimuladorApi(fixtures as unknown as Fixtures, new RelojSimulado(almacen));
  }
  return simulador;
}

export const mockApiInterceptor: HttpInterceptorFn = (req, next) => {
  if (!environment.useMock || !req.url.startsWith(environment.apiBaseUrl)) {
    return next(req);
  }
  const rutaConQuery = req.urlWithParams;
  const r = obtenerSimulador().manejar(req.method, rutaConQuery, req.body, req.headers.get('X-Usuario-Id'));
  const headers = new HttpHeaders({
    'Content-Type': r.texto ? 'text/csv; charset=utf-8' : 'application/json; charset=utf-8',
  });
  if (r.status >= 400) {
    return throwError(() => new HttpErrorResponse({ status: r.status, error: r.cuerpo, headers, url: req.url })).pipe(
      delay(60),
    );
  }
  return of(new HttpResponse({ status: r.status, body: r.cuerpo, headers, url: req.url })).pipe(delay(60));
};
