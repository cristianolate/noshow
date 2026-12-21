import { HttpClient, provideHttpClient, withInterceptors } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import type { ActivatedRouteSnapshot, UrlTree, RouterStateSnapshot } from '@angular/router';
import { Router, provideRouter } from '@angular/router';
import { ToastController } from '@ionic/angular/standalone';

import { ApiService } from './api.service';
import { errorInterceptor } from './error.interceptor';
import type { Usuario } from './modelos';
import { rolGuard } from './rol.guard';
import { usuarioGuard } from './usuario.guard';
import { usuarioInterceptor } from './usuario.interceptor';
import { CLAVE_USUARIO, UsuarioService } from './usuario.service';

const secretaria: Usuario = { usuario_id: 1, nombre: 'Carolina Muñoz', rol: 'secretaria', centro_id: 'C1' };
const jefa: Usuario = { usuario_id: 3, nombre: 'Patricia Rojas', rol: 'jefa', centro_id: null };

describe('usuario.interceptor', () => {
  let http: HttpClient;
  let ctrl: HttpTestingController;
  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({
      providers: [provideHttpClient(withInterceptors([usuarioInterceptor])), provideHttpClientTesting()],
    });
    http = TestBed.inject(HttpClient);
    ctrl = TestBed.inject(HttpTestingController);
  });

  it('añade X-Usuario-Id cuando hay usuario', () => {
    TestBed.inject(UsuarioService).seleccionar(secretaria);
    http.get('/api/agenda').subscribe();
    const req = ctrl.expectOne('/api/agenda');
    expect(req.request.headers.get('X-Usuario-Id')).toBe('1');
    req.flush({});
  });

  it('no añade la cabecera sin usuario', () => {
    http.get('/api/usuarios').subscribe();
    const req = ctrl.expectOne('/api/usuarios');
    expect(req.request.headers.has('X-Usuario-Id')).toBe(false);
    req.flush([]);
  });
});

describe('error.interceptor', () => {
  let http: HttpClient;
  let ctrl: HttpTestingController;
  let router: Router;
  const present = vi.fn();
  const create = vi.fn();
  beforeEach(() => {
    localStorage.clear();
    present.mockReset();
    create.mockReset().mockResolvedValue({ present });
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        provideHttpClient(withInterceptors([errorInterceptor])),
        provideHttpClientTesting(),
        { provide: ToastController, useValue: { create } },
      ],
    });
    http = TestBed.inject(HttpClient);
    ctrl = TestBed.inject(HttpTestingController);
    router = TestBed.inject(Router);
  });

  it('muestra toast danger de 4 s con error.mensaje', () => {
    http.get('/api/x').subscribe({ error: () => undefined });
    ctrl
      .expectOne('/api/x')
      .flush(
        { error: { codigo: 'CUPO_NO_DISPONIBLE', mensaje: 'El cupo ya no está disponible.' } },
        { status: 409, statusText: 'Conflict' },
      );
    expect(create).toHaveBeenCalledWith({ message: 'El cupo ya no está disponible.', color: 'danger', duration: 4000 });
  });

  it('con 401 limpia el usuario y navega a /seleccionar-usuario', () => {
    const usuarios = TestBed.inject(UsuarioService);
    usuarios.seleccionar(secretaria);
    const nav = vi.spyOn(router, 'navigate').mockResolvedValue(true);
    http.get('/api/x').subscribe({ error: () => undefined });
    ctrl
      .expectOne('/api/x')
      .flush(
        { error: { codigo: 'USUARIO_INVALIDO', mensaje: 'Usuario inválido.' } },
        { status: 401, statusText: 'Unauthorized' },
      );
    expect(usuarios.usuarioActual()).toBeNull();
    expect(localStorage.getItem(CLAVE_USUARIO)).toBeNull();
    expect(nav).toHaveBeenCalledWith(['/seleccionar-usuario']);
  });

  it('con otros errores no limpia el usuario', () => {
    const usuarios = TestBed.inject(UsuarioService);
    usuarios.seleccionar(secretaria);
    http.get('/api/x').subscribe({ error: () => undefined });
    ctrl.expectOne('/api/x').flush({}, { status: 500, statusText: 'Error' });
    expect(usuarios.usuarioActual()).not.toBeNull();
  });
});

describe('guards', () => {
  const estado = {} as RouterStateSnapshot;
  const ruta = (roles: string[]) => ({ data: { roles } }) as unknown as ActivatedRouteSnapshot;
  beforeEach(() => {
    localStorage.clear();
    TestBed.configureTestingModule({ providers: [provideRouter([])] });
  });
  const url = (r: unknown) => TestBed.inject(Router).serializeUrl(r as UrlTree);

  it('usuario.guard bloquea sin usuario y permite con usuario', () => {
    expect(url(TestBed.runInInjectionContext(() => usuarioGuard(ruta([]), estado)))).toBe('/seleccionar-usuario');
    TestBed.inject(UsuarioService).seleccionar(secretaria);
    expect(TestBed.runInInjectionContext(() => usuarioGuard(ruta([]), estado))).toBe(true);
  });

  it('rol.guard permite o deniega según el rol', () => {
    const svc = TestBed.inject(UsuarioService);
    expect(url(TestBed.runInInjectionContext(() => rolGuard(ruta(['jefa']), estado)))).toBe('/seleccionar-usuario');
    svc.seleccionar(secretaria);
    expect(url(TestBed.runInInjectionContext(() => rolGuard(ruta(['jefa']), estado)))).toBe('/agenda');
    expect(TestBed.runInInjectionContext(() => rolGuard(ruta(['secretaria']), estado))).toBe(true);
    svc.seleccionar(jefa);
    expect(TestBed.runInInjectionContext(() => rolGuard(ruta(['jefa']), estado))).toBe(true);
  });
});

describe('api.service', () => {
  let api: ApiService;
  let ctrl: HttpTestingController;
  beforeEach(() => {
    TestBed.configureTestingModule({ providers: [provideHttpClient(), provideHttpClientTesting()] });
    api = TestBed.inject(ApiService);
    ctrl = TestBed.inject(HttpTestingController);
  });

  const casos: [string, () => unknown, string, string][] = [
    ['salud', () => api.salud(), 'GET', '/api/salud'],
    ['usuarios', () => api.listarUsuarios(), 'GET', '/api/usuarios'],
    ['reloj', () => api.obtenerReloj(), 'GET', '/api/sistema/reloj'],
    ['fijar reloj', () => api.fijarReloj({ ahora: '2026-12-16T09:00:00-03:00' }), 'PUT', '/api/sistema/reloj'],
    ['reiniciar reloj', () => api.reiniciarReloj(), 'POST', '/api/sistema/reloj/reiniciar'],
    ['catálogos', () => api.obtenerCatalogos(), 'GET', '/api/catalogos'],
    ['agenda', () => api.obtenerAgenda({ fecha: '2026-12-16', agrupar_por: 'box' }), 'GET', '/api/agenda'],
    ['cita', () => api.obtenerCita('C1'), 'GET', '/api/citas/C1'],
    ['historial cita', () => api.historialCita('C1'), 'GET', '/api/citas/C1/historial'],
    [
      'transición',
      () => api.transicionarCita('C1', { estado_destino: 'confirmada' }),
      'POST',
      '/api/citas/C1/transiciones',
    ],
    ['cupos', () => api.listarCupos(), 'GET', '/api/cupos'],
    ['cupo', () => api.obtenerCupo(12), 'GET', '/api/cupos/12'],
    ['candidatos', () => api.obtenerCandidatos(12, { limite: 20 }), 'GET', '/api/cupos/12/candidatos'],
    ['ofrecer', () => api.ofrecerCupo(12), 'POST', '/api/cupos/12/ofertas'],
    ['responder', () => api.responderOferta(5, { respuesta: 'acepta' }), 'POST', '/api/ofertas/5/respuesta'],
    ['ofertas', () => api.listarOfertas({ pagina: 1 }), 'GET', '/api/ofertas'],
    ['csv', () => api.exportarOfertasCsv(), 'GET', '/api/ofertas/export.csv'],
    ['panel', () => api.obtenerPanelResumen(), 'GET', '/api/panel/resumen'],
    ['serie', () => api.obtenerPanelSerieDiaria(), 'GET', '/api/panel/serie-diaria'],
    ['riesgo', () => api.obtenerRiesgoPaciente('PAC-001'), 'GET', '/api/pacientes/PAC-001/riesgo'],
    ['recordatorios', () => api.listarRecordatorios(), 'GET', '/api/recordatorios'],
    [
      'registrar recordatorio',
      () => api.registrarRecordatorio({ cita_id: 'C1', resultado: 'confirma' }),
      'POST',
      '/api/recordatorios',
    ],
    ['auditoría', () => api.listarAuditoria({ accion: 'R' }), 'GET', '/api/auditoria'],
  ];

  it.each(casos)('%s', (_n, llamar, metodo, ruta) => {
    (llamar() as { subscribe: () => void }).subscribe();
    const req = ctrl.expectOne((r) => r.url === ruta);
    expect(req.request.method).toBe(metodo);
    req.flush(ruta.endsWith('.csv') ? '' : {});
  });

  it('envía solo parámetros definidos', () => {
    api.obtenerAgenda({ fecha: '2026-12-16', centro_id: undefined }).subscribe();
    const req = ctrl.expectOne((r) => r.url === '/api/agenda');
    expect(req.request.params.get('fecha')).toBe('2026-12-16');
    expect(req.request.params.has('centro_id')).toBe(false);
    req.flush({});
  });
});
