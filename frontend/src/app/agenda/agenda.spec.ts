import { TestBed } from '@angular/core/testing';
import { provideRouter } from '@angular/router';
import { of } from 'rxjs';

import { ApiService } from '../core/api.service';
import type { Agenda, Catalogos, Cita, EstadoCita, TransicionRespuesta, Usuario } from '../core/modelos';
import { RelojService } from '../core/reloj.service';
import { CLAVE_USUARIO, UsuarioService } from '../core/usuario.service';

import { avisoTrasTransicion, botonesAccion } from './acciones';
import { AgendaPage } from './agenda.page';

function cita(estado: EstadoCita, acciones: EstadoCita[], extra: Partial<Cita> = {}): Cita {
  return {
    cita_id: 'CIT-0001',
    fecha_hora: '2026-12-16T13:00:00Z',
    fecha_hora_fin: '2026-12-16T13:30:00Z',
    duracion_min: 30,
    profesional_id: 'PRO-01',
    box: 'BOX-1',
    centro_id: 'CEN-01',
    especialidad: { codigo: '101', glosa: 'Medicina General' },
    tipo_consulta: null,
    paciente: { paciente_id: 'PAC-001', tipo_identificador: null },
    estado,
    origen: 'importada',
    riesgo_inasistencia: { en_riesgo: false, inasistencias_90d: 0, fechas: [], fecha_referencia: '2026-12-16' },
    acciones_permitidas: acciones,
    cupo: null,
    ...extra,
  };
}

const ANTES = '2026-12-16T12:00:00Z';
const DESPUES = '2026-12-16T13:10:00Z';

describe('botonesAccion', () => {
  it('genera solo los botones de acciones_permitidas', () => {
    const c = cita('llego', ['atendida']);
    expect(botonesAccion(c, DESPUES, 'secretaria').map((b) => b.etiqueta)).toEqual(['Atendida']);
  });

  it('agendada: Confirmar y Cancelar (sin No asistió antes de la hora)', () => {
    const c = cita('agendada', ['confirmada', 'cancelada', 'no_asistio']);
    expect(botonesAccion(c, ANTES, 'secretaria').map((b) => b.etiqueta)).toEqual(['Confirmar', 'Cancelar']);
  });

  it('No asistió aparece desde la hora de la cita', () => {
    const c = cita('confirmada', ['llego', 'cancelada', 'no_asistio']);
    expect(botonesAccion(c, DESPUES, 'secretaria').map((b) => b.etiqueta)).toContain('No asistió');
  });

  it('la jefa no ve acciones', () => {
    const c = cita('agendada', ['confirmada', 'cancelada', 'no_asistio']);
    expect(botonesAccion(c, DESPUES, 'jefa')).toEqual([]);
  });

  it('sin acciones permitidas no dibuja nada', () => {
    expect(botonesAccion(cita('atendida', []), DESPUES, 'secretaria')).toEqual([]);
  });
});

describe('avisoTrasTransicion', () => {
  const base = { cita: cita('cancelada', []), cupo_liberado: false, cupo: null, motivo_no_liberado: null };
  it('cupo liberado: toast verde con navegación al cupo', () => {
    const r: TransicionRespuesta = { ...base, cupo_liberado: true, cupo: { cupo_id: 7, estado: 'disponible' } };
    expect(avisoTrasTransicion(r)).toEqual({
      mensaje: 'Cupo liberado. ¿Ofrecerlo ahora?',
      color: 'success',
      cupoId: 7,
    });
  });
  it('menos de 60 minutos: toast amarillo', () => {
    const r: TransicionRespuesta = { ...base, motivo_no_liberado: 'MENOS_DE_60_MIN' };
    expect(avisoTrasTransicion(r)).toEqual({
      mensaje: 'Cancelación con menos de 60 minutos: el cupo no se ofrece.',
      color: 'warning',
    });
  });
  it('sin cupo ni motivo no hay aviso', () => {
    expect(avisoTrasTransicion(base)).toBeNull();
  });
});

describe('AgendaPage', () => {
  const sec: Usuario = { usuario_id: 1, nombre: 'Sec', rol: 'secretaria', centro_id: 'CEN-01' };
  const catalogos = {
    centros: [
      { centro_id: 'CEN-01', nombre: 'Uno' },
      { centro_id: 'CEN-02', nombre: 'Dos' },
    ],
    fechas_con_agenda: ['2026-12-16'],
  } as unknown as Catalogos;
  const vacia = (centro: string): Agenda => ({
    fecha: '2026-12-16',
    centro_id: centro,
    agrupado_por: 'profesional',
    ahora: ANTES,
    fecha_referencia: '2026-12-16',
    resumen: { total: 0, por_estado: {}, cupos_abiertos: 0, pacientes_en_riesgo: 0 },
    grupos: [],
  });
  const conCitas = (): Agenda => ({
    ...vacia('CEN-01'),
    resumen: { total: 2, por_estado: { atendida: 1, agendada: 1 }, cupos_abiertos: 3, pacientes_en_riesgo: 1 },
    grupos: [{ clave: 'PRO-01', etiqueta: 'PRO-01', citas: [cita('atendida', []), cita('agendada', ['confirmada'])] }],
  });

  beforeEach(() => {
    localStorage.removeItem(CLAVE_USUARIO);
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        {
          provide: ApiService,
          useValue: {
            obtenerCatalogos: () => of(catalogos),
            obtenerAgenda: (c: { centro_id: string }) => of(vacia(c.centro_id)),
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
    TestBed.inject(UsuarioService).seleccionar(sec);
  });

  it('CEN-02 sin agenda muestra el estado vacío explicativo (D31)', async () => {
    const fixture = TestBed.createComponent(AgendaPage);
    fixture.componentInstance.centro.set('CEN-02');
    fixture.componentInstance.cargar();
    fixture.detectChanges();
    await fixture.whenStable();
    fixture.detectChanges();
    const vacio = fixture.nativeElement.querySelector('[data-testid="agenda-vacia"]');
    expect(vacio?.textContent).toContain('no tiene agenda');
    fixture.destroy();
  });

  it('muestra 3 indicadores, conteos en los chips y el buscador por código de paciente', async () => {
    TestBed.resetTestingModule();
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        {
          provide: ApiService,
          useValue: { obtenerCatalogos: () => of(catalogos), obtenerAgenda: () => of(conCitas()) },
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
    TestBed.inject(UsuarioService).seleccionar(sec);
    const fixture = TestBed.createComponent(AgendaPage);
    fixture.detectChanges();
    await fixture.whenStable();
    fixture.detectChanges();
    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelectorAll('[data-testid="resumen"] app-kpi-card').length).toBe(3);
    const atendida = el.querySelector('[data-testid="filtro-atendida"]');
    expect(atendida?.textContent).toContain('Atendida');
    expect(atendida?.textContent).toContain('1');
    expect(atendida?.getAttribute('aria-pressed')).toBe('false');
    expect(el.querySelector('[data-testid="buscador"]')?.getAttribute('placeholder')).toBe(
      'Buscar por código de paciente',
    );
    expect(el.querySelectorAll('[data-testid="cita"]').length).toBe(2);
    fixture.destroy();
  });
});
