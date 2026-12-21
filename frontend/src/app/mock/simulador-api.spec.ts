import { beforeEach, describe, expect, it } from 'vitest';

import type {
  Agenda,
  CandidatosRespuesta,
  Cita,
  OfrecerRespuesta,
  PaginaAuditoria,
  PanelResumen,
  RecordatorioItem,
  ResponderOfertaRespuesta,
  Reloj,
  TransicionRespuesta,
} from '../core/modelos';

import fixtures from './fixtures.json';
import { RELOJ_INICIAL_ISO, RelojSimulado } from './reloj-simulado';
import { SimuladorApi, type Fixtures, type RespuestaMock } from './simulador-api';

const SECRETARIA = '1';
const JEFA = '3';

class AlmacenMemoria {
  private datos = new Map<string, string>();
  getItem(k: string): string | null {
    return this.datos.get(k) ?? null;
  }
  setItem(k: string, v: string): void {
    this.datos.set(k, v);
  }
  removeItem(k: string): void {
    this.datos.delete(k);
  }
}

describe('SimuladorApi (D28)', () => {
  let sim: SimuladorApi;
  let almacen: AlmacenMemoria;
  let tiempoReal: number;

  const llamar = (metodo: string, url: string, usuario: string | null = SECRETARIA, cuerpo?: unknown): RespuestaMock =>
    sim.manejar(metodo, url, cuerpo ?? null, usuario);
  const fijarReloj = (iso: string): void => {
    const r = llamar('PUT', '/api/sistema/reloj', SECRETARIA, { ahora: iso });
    expect(r.status).toBe(200);
  };
  const cancelar = (id: string, motivo = 'enfermedad'): RespuestaMock =>
    llamar('POST', `/api/citas/${id}/transiciones`, SECRETARIA, {
      estado_destino: 'cancelada',
      motivo_cancelacion: motivo,
    });

  beforeEach(() => {
    almacen = new AlmacenMemoria();
    tiempoReal = Date.parse('2030-01-01T00:00:00Z');
    sim = new SimuladorApi(fixtures as unknown as Fixtures, new RelojSimulado(almacen, () => tiempoReal));
  });

  it('CA1: candidatos de Cardiología CEN-01 para el cupo del 17-12 10:00 en orden PAC-022, PAC-014, PAC-031', () => {
    fijarReloj('2026-12-16T12:00:00-03:00');
    const t = cancelar('CIT-0068').cuerpo as TransicionRespuesta;
    expect(t.cupo_liberado).toBe(true);
    const c = llamar('GET', `/api/cupos/${t.cupo!.cupo_id}/candidatos`).cuerpo as CandidatosRespuesta;
    expect(c.candidatos.slice(0, 3).map((x) => x.paciente_id)).toEqual(['PAC-022', 'PAC-014', 'PAC-031']);
    expect(c.candidatos[0].motivo).toContain('Misma prioridad que PAC-014; ingresó antes (28-11-2026 vs 01-12-2026).');
    expect(c.candidatos.map((x) => x.paciente_id)).not.toContain('PAC-070');
  });

  it('CA2: PAC-022 rechaza, se ofrece automáticamente a PAC-014 y quedan 2 ofertas', () => {
    fijarReloj('2026-12-16T12:00:00-03:00');
    const cupoId = (cancelar('CIT-0068').cuerpo as TransicionRespuesta).cupo!.cupo_id;
    const o = llamar('POST', `/api/cupos/${cupoId}/ofertas`);
    expect(o.status).toBe(201);
    const of1 = (o.cuerpo as OfrecerRespuesta).oferta!;
    expect(of1.paciente_id).toBe('PAC-022');
    const r = llamar('POST', `/api/ofertas/${of1.oferta_id}/respuesta`, SECRETARIA, { respuesta: 'rechaza' });
    const cuerpo = r.cuerpo as ResponderOfertaRespuesta;
    expect(cuerpo.siguiente_oferta?.paciente_id).toBe('PAC-014');
    expect(cuerpo.cupo.ofertas_realizadas).toBe(2);
    const det = llamar('GET', `/api/cupos/${cupoId}`).cuerpo as { ofertas: unknown[] };
    expect(det.ofertas).toHaveLength(2);
  });

  it('acepta crea REC-000001 confirmada y el cupo queda recuperado', () => {
    fijarReloj('2026-12-16T12:00:00-03:00');
    const cupoId = (cancelar('CIT-0068').cuerpo as TransicionRespuesta).cupo!.cupo_id;
    const of1 = (llamar('POST', `/api/cupos/${cupoId}/ofertas`).cuerpo as OfrecerRespuesta).oferta!;
    const sig = (
      llamar('POST', `/api/ofertas/${of1.oferta_id}/respuesta`, SECRETARIA, { respuesta: 'rechaza' })
        .cuerpo as ResponderOfertaRespuesta
    ).siguiente_oferta!;
    const r = llamar('POST', `/api/ofertas/${sig.oferta_id}/respuesta`, SECRETARIA, { respuesta: 'acepta' })
      .cuerpo as ResponderOfertaRespuesta;
    expect(r.cita_creada?.cita_id).toBe('REC-000001');
    expect(r.cita_creada?.estado).toBe('confirmada');
    expect(r.cita_creada?.origen).toBe('recuperada');
    expect(r.cupo.estado).toBe('recuperado');
    const rep = llamar('POST', `/api/ofertas/${sig.oferta_id}/respuesta`, SECRETARIA, { respuesta: 'acepta' });
    expect(rep.status).toBe(409);
    expect((rep.cuerpo as { error: { codigo: string } }).error.codigo).toBe('OFERTA_YA_RESPONDIDA');
  });

  it('CA3: cancelar CIT-0069 con reloj 17-12 09:30 no libera (MENOS_DE_60_MIN)', () => {
    fijarReloj('2026-12-17T09:30:00-03:00');
    const t = cancelar('CIT-0069').cuerpo as TransicionRespuesta;
    expect(t.cupo_liberado).toBe(false);
    expect(t.cupo).toBeNull();
    expect(t.motivo_no_liberado).toBe('MENOS_DE_60_MIN');
  });

  it('R2: exactamente 60 minutos antes sí libera', () => {
    fijarReloj('2026-12-17T09:00:00-03:00');
    const t = cancelar('CIT-0069').cuerpo as TransicionRespuesta;
    expect(t.cupo_liberado).toBe(true);
  });

  it('CA4: atendida → no_asistio responde 409 TRANSICION_INVALIDA con detalle', () => {
    const r = llamar('POST', '/api/citas/CIT-0017/transiciones', SECRETARIA, { estado_destino: 'no_asistio' });
    expect(r.status).toBe(409);
    expect(r.cuerpo).toEqual({
      error: {
        codigo: 'TRANSICION_INVALIDA',
        mensaje: "No se puede pasar de 'atendida' a 'no_asistio'.",
        detalle: { estado_actual: 'atendida', estado_solicitado: 'no_asistio', permitidos: [] },
      },
    });
  });

  it('no_asistio no libera cupo (NO_ASISTIO_NO_LIBERA)', () => {
    const t = llamar('POST', '/api/citas/CIT-0049/transiciones', SECRETARIA, { estado_destino: 'no_asistio' })
      .cuerpo as TransicionRespuesta;
    expect(t.motivo_no_liberado).toBe('NO_ASISTIO_NO_LIBERA');
  });

  it('CA5: PAC-052 aparece con en_riesgo=true en la agenda del 16-12', () => {
    const a = llamar('GET', '/api/agenda?fecha=2026-12-16').cuerpo as Agenda;
    const citas: Cita[] = a.grupos.flatMap((g) => g.citas);
    const c = citas.find((x) => x.cita_id === 'CIT-0049')!;
    expect(c.paciente.paciente_id).toBe('PAC-052');
    expect(c.riesgo_inasistencia).toMatchObject({
      en_riesgo: true,
      inasistencias_90d: 2,
      fechas: ['2026-10-05', '2026-11-20'],
    });
    expect(a.resumen.total).toBe(citas.length);
    expect(a.agrupado_por).toBe('profesional');
  });

  it('R7: la ventana de 90 días incluye ambos extremos', () => {
    const r = llamar('GET', '/api/pacientes/PAC-052/riesgo?fecha_referencia=2027-01-03').cuerpo as {
      inasistencias_90d: number;
    };
    // 2026-10-05 + 90 días = 2027-01-03 (inclusive)
    expect(r.inasistencias_90d).toBe(2);
    const r2 = llamar('GET', '/api/pacientes/PAC-052/riesgo?fecha_referencia=2027-01-04').cuerpo as {
      inasistencias_90d: number;
    };
    expect(r2.inasistencias_90d).toBe(1);
  });

  it('permisos: sin cabecera 401, jefa transiciona 403, secretaria pide panel 403', () => {
    const sin = llamar('GET', '/api/agenda', null);
    expect(sin.status).toBe(401);
    expect((sin.cuerpo as { error: { codigo: string } }).error.codigo).toBe('USUARIO_REQUERIDO');
    expect(llamar('GET', '/api/agenda', '99').status).toBe(401);
    const jefa = llamar('POST', '/api/citas/CIT-0049/transiciones', JEFA, { estado_destino: 'confirmada' });
    expect(jefa.status).toBe(403);
    expect((jefa.cuerpo as { error: { codigo: string } }).error.codigo).toBe('ROL_NO_AUTORIZADO');
    expect(llamar('GET', '/api/panel/resumen', SECRETARIA).status).toBe(403);
    expect(llamar('GET', '/api/panel/resumen', JEFA).status).toBe(200);
    expect(llamar('GET', '/api/auditoria', SECRETARIA).status).toBe(403);
    expect(llamar('GET', '/api/salud', null).status).toBe(200);
    expect(llamar('GET', '/api/usuarios', null).status).toBe(200);
    expect(llamar('GET', '/api/citas/NOEXISTE', SECRETARIA).status).toBe(404);
  });

  it('reloj: arranca en D26, avanza, PUT fija, reiniciar vuelve a D26 y persiste el offset', () => {
    let r = llamar('GET', '/api/sistema/reloj').cuerpo as Reloj;
    expect(r.ahora).toBe(RELOJ_INICIAL_ISO);
    expect(r).toMatchObject({ fecha_referencia: '2026-12-16', modo: 'simulado', editable: true });
    tiempoReal += 90_000;
    r = llamar('GET', '/api/sistema/reloj').cuerpo as Reloj;
    expect(r.ahora).toBe('2026-12-16T12:01:30-03:00');
    r = llamar('PUT', '/api/sistema/reloj', SECRETARIA, { ahora: '2026-12-17T09:30:00-03:00' }).cuerpo as Reloj;
    expect(r.ahora).toBe('2026-12-17T09:30:00-03:00');
    expect(r.fecha_referencia).toBe('2026-12-17');
    const otro = new SimuladorApi(fixtures as unknown as Fixtures, new RelojSimulado(almacen, () => tiempoReal));
    expect((otro.manejar('GET', '/api/sistema/reloj', null, SECRETARIA).cuerpo as Reloj).ahora).toBe(
      '2026-12-17T09:30:00-03:00',
    );
    r = llamar('POST', '/api/sistema/reloj/reiniciar').cuerpo as Reloj;
    expect(r.ahora).toBe(RELOJ_INICIAL_ISO);
    expect(llamar('PUT', '/api/sistema/reloj', SECRETARIA, { ahora: 'basura' }).status).toBe(422);
  });

  it('recordatorios: CIT-0054 / PAC-209 primero el 17-12 y «confirma» pasa la cita a confirmada', () => {
    const lista = llamar('GET', '/api/recordatorios').cuerpo as RecordatorioItem[];
    expect(lista[0].cita_id).toBe('CIT-0054');
    expect(lista[0].prioridad_recordatorio).toBe(1);
    expect(lista.every((i) => i.estado === 'agendada')).toBe(true);
    const r = llamar('POST', '/api/recordatorios', SECRETARIA, { cita_id: 'CIT-0054', resultado: 'confirma' });
    expect(r.status).toBe(201);
    expect((r.cuerpo as { cita: Cita }).cita.estado).toBe('confirmada');
  });

  it('panel: calcula KPIs sobre el estado en memoria y la serie diaria', () => {
    fijarReloj('2026-12-16T12:00:00-03:00');
    cancelar('CIT-0068');
    const p = llamar('GET', '/api/panel/resumen', JEFA).cuerpo as PanelResumen;
    expect(p.kpis.cupos_liberados).toBe(1);
    expect(p.kpis.cupos_en_curso).toBe(1);
    expect(p.kpis.cancelaciones_con_cupo).toBe(1);
    const serie = llamar('GET', '/api/panel/serie-diaria?desde=2026-12-16&hasta=2026-12-18', JEFA).cuerpo as {
      fecha: string;
      liberados: number;
    }[];
    expect(serie.map((s) => s.fecha)).toEqual(['2026-12-16', '2026-12-17', '2026-12-18']);
    expect(serie[1].liberados).toBe(1);
  });

  it('un cupo vencido expira y no se puede ofrecer', () => {
    fijarReloj('2026-12-16T12:00:00-03:00');
    const cupoId = (cancelar('CIT-0068').cuerpo as TransicionRespuesta).cupo!.cupo_id;
    llamar('POST', `/api/cupos/${cupoId}/ofertas`);
    fijarReloj('2026-12-17T10:00:00-03:00');
    const r = llamar('POST', `/api/cupos/${cupoId}/ofertas`);
    expect(r.status).toBe(409);
    expect((llamar('GET', `/api/cupos/${cupoId}`).cuerpo as { estado: string }).estado).toBe('expirado');
  });

  it('historial de ofertas y export CSV con BOM, separador ; y columnas de §10.10', () => {
    fijarReloj('2026-12-16T12:00:00-03:00');
    const cupoId = (cancelar('CIT-0068').cuerpo as TransicionRespuesta).cupo!.cupo_id;
    llamar('POST', `/api/cupos/${cupoId}/ofertas`);
    const h = llamar('GET', '/api/ofertas?pagina=1&tamano=50').cuerpo as { total: number; items: unknown[] };
    expect(h.total).toBe(1);
    const csv = llamar('GET', '/api/ofertas/export.csv');
    expect(csv.status).toBe(200);
    expect(csv.texto).toBe(true);
    const txt = csv.cuerpo as string;
    expect(txt.charCodeAt(0)).toBe(0xfeff);
    expect(txt.split('\r\n')[0].slice(1)).toBe(
      'oferta_id;cupo_id;fecha_cupo;hora_cupo;especialidad_codigo;especialidad;profesional_id;box;paciente_id;prioridad;fecha_ingreso;orden_en_cupo;ofrecida_en;ofrecida_por;respuesta;respondida_en;respondida_por;observacion',
    );
    expect(txt.split('\r\n')[1]).toContain(';PAC-022;');
  });

  it('auditoría: registra los eventos del propio simulador, visibles solo para la jefa', () => {
    cancelar('CIT-0049');
    const a = llamar('GET', '/api/auditoria', JEFA).cuerpo as PaginaAuditoria;
    const ev = a.items.find((e) => e.ruta === '/api/citas/{cita_id}/transiciones')!;
    expect(ev).toMatchObject({ accion: 'U', metodo_http: 'POST', http_status: 200, resultado: 0, usuario_id: 1 });
    expect(ev.entidades).toContainEqual({ tipo: 'Patient', id: 'PAC-052' });
    const filtrado = llamar('GET', '/api/auditoria?paciente_id=PAC-052', JEFA).cuerpo as PaginaAuditoria;
    expect(filtrado.total).toBeGreaterThan(0);
  });
});
