import type { ComponentFixture } from '@angular/core/testing';
import { TestBed } from '@angular/core/testing';
import { ActivatedRoute, convertToParamMap, provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { ApiService } from '../core/api.service';
import type { CandidatosRespuesta, CupoDetalle } from '../core/modelos';
import { RelojService } from '../core/reloj.service';
import { CLAVE_USUARIO, UsuarioService } from '../core/usuario.service';

import { CupoPage } from './cupo.page';
import { cuentaRegresiva, cupoCerrado, puedeOfrecer, puedeResponder } from './visibilidad';

const base = { estado: 'disponible' as const, oferta_pendiente: null, fecha_hora: '2026-12-17T13:00:00Z' };
const ANTES = '2026-12-16T12:00:00Z';

describe('visibilidad de botones del cupo', () => {
  it('secretaria con cupo disponible ve «Ofrecer»', () => {
    expect(puedeOfrecer(base, 'secretaria', ANTES, true)).toBe(true);
  });
  it('se oculta con una oferta pendiente', () => {
    const c = { ...base, estado: 'ofreciendo' as const, oferta_pendiente: { oferta_id: 1, paciente_id: 'PAC-022' } };
    expect(puedeOfrecer(c, 'secretaria', ANTES, true)).toBe(false);
  });
  it('se oculta con el cupo cerrado, vencido o sin candidatos', () => {
    expect(puedeOfrecer({ ...base, estado: 'recuperado' }, 'secretaria', ANTES, true)).toBe(false);
    expect(puedeOfrecer({ ...base, estado: 'expirado' }, 'secretaria', ANTES, true)).toBe(false);
    expect(puedeOfrecer(base, 'secretaria', '2026-12-17T13:00:00Z', true)).toBe(false);
    expect(puedeOfrecer(base, 'secretaria', ANTES, false)).toBe(false);
  });
  it('la jefa no ve acciones', () => {
    expect(puedeOfrecer(base, 'jefa', ANTES, true)).toBe(false);
    const c = { estado: 'ofreciendo' as const, oferta_pendiente: { oferta_id: 1, paciente_id: 'PAC-022' } };
    expect(puedeResponder(c, 'jefa')).toBe(false);
    expect(puedeResponder(c, 'secretaria')).toBe(true);
  });
  it('sin oferta pendiente no hay botones de respuesta', () => {
    expect(puedeResponder(base, 'secretaria')).toBe(false);
  });
  it('cupoCerrado y cuenta regresiva', () => {
    expect(cupoCerrado('recuperado')).toBe(true);
    expect(cupoCerrado('disponible')).toBe(false);
    expect(cuentaRegresiva('2026-12-16T14:05:00Z', ANTES)).toBe('2 h 05 min');
    expect(cuentaRegresiva('2026-12-16T12:45:00Z', ANTES)).toBe('45 min');
    expect(cuentaRegresiva('2026-12-16T11:00:00Z', ANTES)).toBe('Vencido');
  });
});

describe('CupoPage', () => {
  const pendiente = { oferta_id: 5, paciente_id: 'PAC-022' };
  const cupoBase = {
    cupo_id: 1,
    cita_origen_id: 'CIT-0001',
    fecha_hora: '2026-12-17T13:00:00Z',
    duracion_min: 30,
    profesional_id: 'PRO-01',
    box: 'BOX-1',
    especialidad: { codigo: '101', glosa: 'Medicina General' },
    estado: 'ofreciendo',
    ofertas_realizadas: 1,
    oferta_pendiente: pendiente,
    ofertas: [],
    cita_recuperada: null,
  } as unknown as CupoDetalle;
  const candidatos = {
    cupo: cupoBase,
    criterio_orden: 'Prioridad, antigüedad',
    total_elegibles: 1,
    candidatos: [
      {
        posicion: 1,
        lista_espera_id: 1,
        paciente_id: 'PAC-014',
        prioridad: 'Alta',
        fecha_ingreso: '2026-01-02',
        dias_en_espera: 10,
        riesgo_inasistencia: { en_riesgo: false, inasistencias_90d: 0, fechas: [], fecha_referencia: '2026-12-16' },
        motivo: 'Mayor prioridad',
      },
    ],
    excluidos: [],
  } as CandidatosRespuesta;

  function montar(rol: 'secretaria' | 'jefa', cupo: CupoDetalle, responder = vi.fn()) {
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        { provide: ActivatedRoute, useValue: { snapshot: { paramMap: convertToParamMap({ id: '1' }) } } },
        {
          provide: ApiService,
          useValue: {
            obtenerCupo: () => of(cupo),
            obtenerCandidatos: () => of(candidatos),
            responderOferta: responder,
          },
        },
        {
          provide: RelojService,
          useValue: {
            reloj: () => ({ ahora: ANTES, fecha_referencia: '2026-12-16', modo: 'simulado', editable: true }),
            refrescar: () => undefined,
          },
        },
      ],
    });
    TestBed.inject(UsuarioService).seleccionar({ usuario_id: 1, nombre: 'X', rol, centro_id: 'CEN-01' });
    const fixture = TestBed.createComponent(CupoPage);
    fixture.detectChanges();
    return fixture;
  }
  const q = (f: ComponentFixture<CupoPage>, id: string) => f.nativeElement.querySelector(`[data-testid="${id}"]`);

  beforeEach(() => localStorage.removeItem(CLAVE_USUARIO));

  it('secretaria ve los tres botones de respuesta y no «Ofrecer» con oferta pendiente', () => {
    const f = montar('secretaria', cupoBase);
    expect(q(f, 'resp-acepta')).toBeTruthy();
    expect(q(f, 'resp-rechaza')).toBeTruthy();
    expect(q(f, 'resp-no-contesta')).toBeTruthy();
    expect(q(f, 'ofrecer')).toBeNull();
    f.destroy();
  });

  it('la jefa no ve botones de acción', () => {
    const f = montar('jefa', cupoBase);
    expect(q(f, 'resp-acepta')).toBeNull();
    expect(q(f, 'ofrecer')).toBeNull();
    f.destroy();
  });

  it('con cupo disponible muestra «Ofrecer a PAC-014»; con cupo recuperado lo oculta y muestra el banner', () => {
    const f = montar('secretaria', { ...cupoBase, estado: 'disponible', oferta_pendiente: null });
    expect(q(f, 'ofrecer')?.getAttribute('aria-label')).toBe('Ofrecer a PAC-014');
    expect(q(f, 'ofrecer')?.textContent).toContain('Ofrecer a PAC-014');
    expect(q(f, 'cabecera')?.classList.contains('tarjeta')).toBe(true);
    expect(q(f, 'fila-candidato')?.querySelector('td[data-etiqueta="Paciente"]')?.textContent).toContain('PAC-014');
    f.destroy();
    TestBed.resetTestingModule();
    const rec = {
      ...cupoBase,
      estado: 'recuperado',
      oferta_pendiente: null,
      cita_recuperada: { cita_id: 'REC-000001', paciente: { paciente_id: 'PAC-014' } },
    } as unknown as CupoDetalle;
    const g = montar('secretaria', rec);
    expect(q(g, 'ofrecer')).toBeNull();
    expect(q(g, 'banner-recuperado')?.textContent).toContain('Cupo recuperado: cita REC-000001 creada para PAC-014');
    g.destroy();
  });

  it('rechazar envía la respuesta con la observación', () => {
    const responder = vi
      .fn()
      .mockReturnValue(of({ oferta: {}, cupo: cupoBase, siguiente_oferta: null, cita_creada: null }));
    const f = montar('secretaria', cupoBase, responder);
    f.componentInstance.observacion.set('no atendió');
    f.componentInstance.responder('rechaza');
    expect(responder).toHaveBeenCalledWith(5, { respuesta: 'rechaza', observacion: 'no atendió' });
    f.destroy();
  });
});
