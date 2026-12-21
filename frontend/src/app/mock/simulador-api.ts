/**
 * Simulador de desarrollo; no es la implementación oficial de las reglas (ver S2).
 *
 * API simulada en memoria (D28). Responde los endpoints de la spec §10 con estado inicializado
 * desde `fixtures.json` y replica el flujo de la demo: R1 (máquina de estados), R2 (>= 60 min libera),
 * R3/R4 (orden y elegibilidad), R5 (ofertas), R7 (riesgo 90 días), recordatorios §13, panel §12,
 * auditoría y export CSV. R1–R7 oficiales se implementan en `app/dominio/` del backend (Sprint 2).
 *
 * No depende de Angular: `manejar()` opera sobre el estado en memoria, por eso se prueba sin TestBed.
 */
import type {
  AccionAuditoria,
  Agenda,
  Candidato,
  CandidatoExcluido,
  Catalogos,
  Cita,
  CodigoError,
  CodigoGlosa,
  Cupo,
  CupoResumen,
  EntidadAuditoria,
  EstadoCita,
  EstadoCupo,
  EventoAuditoria,
  GrupoAgenda,
  HistorialEstadoCita,
  MotivoCancelacion,
  MotivoExclusion,
  Oferta,
  OfertaHistorial,
  PanelResumen,
  Prioridad,
  Recordatorio,
  RecordatorioItem,
  ResultadoRecordatorio,
  RespuestaOferta,
  RiesgoInasistencia,
  SerieDiariaItem,
  Usuario,
  UsuarioRef,
} from '../core/modelos';

import { aIsoSantiago, fechaLocal, horaLocal, type RelojSimulado } from './reloj-simulado';

// ---------- Entradas (forma de fixtures.json) ----------
type CitaBase = Omit<Cita, 'riesgo_inasistencia' | 'acciones_permitidas' | 'cupo'>;
interface EsperaFixture {
  paciente_id: string;
  tipo_identificador: CodigoGlosa | null;
  especialidad: CodigoGlosa;
  prioridad: Prioridad;
  fecha_ingreso: string;
  centro_id: string;
}
export interface Fixtures {
  usuarios: Usuario[];
  catalogos: Catalogos;
  tipos_consulta: CodigoGlosa[];
  tipos_identificador: CodigoGlosa[];
  citas: CitaBase[];
  lista_espera: EsperaFixture[];
  historial_asistencia: { paciente_id: string; fecha: string; estado_final: string }[];
}

export interface RespuestaMock {
  status: number;
  /** Objeto JSON, o texto si `texto` es true (export CSV). */
  cuerpo: unknown;
  texto?: boolean;
}

// ---------- Estado interno ----------
interface CitaInterna extends CitaBase {
  motivo_cancelacion?: MotivoCancelacion;
}
interface EntradaEspera extends EsperaFixture {
  lista_espera_id: number;
  estado: 'activa' | 'asignada';
  asignada_cupo_id?: number;
}
interface CupoInterno {
  cupo_id: number;
  cita_origen_id: string;
  fecha_hora: string;
  fecha_hora_fin: string;
  duracion_min: number;
  profesional_id: string;
  box: string;
  centro_id: string;
  especialidad: CodigoGlosa;
  tipo_consulta: CodigoGlosa | null;
  estado: EstadoCupo;
  liberado_en: string;
  cerrado_en: string | null;
  cita_recuperada_id: string | null;
}
interface RecordatorioInterno extends Recordatorio {
  recordatorio_id: number;
}

class ErrorMock extends Error {
  constructor(
    readonly status: number,
    readonly codigo: CodigoError,
    mensaje: string,
    readonly detalle: Record<string, unknown> | null = null,
  ) {
    super(mensaje);
  }
}

// R1 (§8.1)
const TRANSICIONES: Record<EstadoCita, readonly EstadoCita[]> = {
  agendada: ['confirmada', 'cancelada', 'no_asistio'],
  confirmada: ['llego', 'cancelada', 'no_asistio'],
  llego: ['atendida'],
  atendida: [],
  cancelada: [],
  no_asistio: [],
};
const ESTADOS_OCUPANTES: readonly EstadoCita[] = ['agendada', 'confirmada', 'llego', 'atendida'];
const ESTADOS_CITA = Object.keys(TRANSICIONES) as EstadoCita[];
const MOTIVOS: readonly MotivoCancelacion[] = [
  'paciente_avisa',
  'enfermedad',
  'trabajo',
  'transporte',
  'otro',
  'sin_informacion',
];
const PRIORIDAD_ORDEN: Record<Prioridad, number> = { Alta: 1, Media: 2, Baja: 3 };
const ANTICIPACION_MINIMA_MS = 60 * 60 * 1000;
const VENTANA_RIESGO_DIAS = 90;
const MAX_ENTIDADES = 500;
const ESTADOS_CUPO_ABIERTOS: readonly EstadoCupo[] = ['disponible', 'ofreciendo', 'sin_candidatos'];
const CRITERIO_ORDEN =
  'Prioridad clínica (Alta > Media > Baja); a igual prioridad, fecha de ingreso más antigua; desempate: identificador del paciente.';

type Acceso = 'publica' | 'ambos' | 'secretaria' | 'jefa';
interface Ruta {
  metodo: string;
  patron: RegExp;
  plantilla: string;
  acceso: Acceso;
  accion: AccionAuditoria;
  interaccion: string;
  auditar: boolean;
  fn: (p: string[], q: URLSearchParams, cuerpo: unknown) => RespuestaMock;
}

const ok = (cuerpo: unknown, status = 200): RespuestaMock => ({ status, cuerpo });

function sumarDias(fecha: string, dias: number): string {
  const [a, m, d] = fecha.split('-').map(Number);
  return new Date(Date.UTC(a, m - 1, d + dias)).toISOString().slice(0, 10);
}
function diasEntre(desde: string, hasta: string): number {
  const f = (s: string): number => {
    const [a, m, d] = s.split('-').map(Number);
    return Date.UTC(a, m - 1, d);
  };
  return Math.round((f(hasta) - f(desde)) / 86_400_000);
}
function ddmmaaaa(fecha: string): string {
  const [a, m, d] = fecha.split('-');
  return `${d}-${m}-${a}`;
}
function redondear(n: number): number {
  return Math.round(n * 1000) / 1000;
}
function solapa(ini1: number, fin1: number, ini2: number, fin2: number): boolean {
  return ini1 < fin2 && ini2 < fin1;
}
const ms = (iso: string): number => Date.parse(iso);

export class SimuladorApi {
  private citas: CitaInterna[];
  private espera: EntradaEspera[];
  private historialCitas = new Map<string, HistorialEstadoCita[]>();
  private cupos: CupoInterno[] = [];
  private ofertas: Oferta[] = [];
  private recordatorios: RecordatorioInterno[] = [];
  private auditoria: EventoAuditoria[] = [];
  private nextCupo = 1;
  private nextOferta = 1;
  private nextRec = 1;
  private nextAuditoria = 1;
  private entidades: EntidadAuditoria[] = [];
  private entidadesTruncadas = false;
  private usuario: Usuario | null = null;
  private cacheRiesgo = new Map<string, RiesgoInasistencia>();
  private readonly rutas: Ruta[];

  constructor(
    private readonly fx: Fixtures,
    private readonly reloj: RelojSimulado,
  ) {
    this.citas = fx.citas.map((c) => ({ ...c }));
    this.espera = fx.lista_espera.map((e, i) => ({ ...e, lista_espera_id: i + 1, estado: 'activa' }));
    this.rutas = this.definirRutas();
  }

  // ---------- Punto de entrada ----------
  /** `url` es la ruta con query (`/api/agenda?fecha=...`); `usuarioId` es la cabecera `X-Usuario-Id`. */
  manejar(metodo: string, url: string, cuerpo: unknown, usuarioId: string | null): RespuestaMock {
    const u = new URL(url, 'http://simulador.local');
    const ruta = this.rutas.find((r) => r.metodo === metodo && r.patron.test(u.pathname));
    this.entidades = [];
    this.entidadesTruncadas = false;
    this.cacheRiesgo.clear();
    this.usuario = null;
    let resp: RespuestaMock;
    try {
      if (ruta?.acceso !== 'publica') {
        this.autenticar(usuarioId);
      }
      if (!ruta) {
        throw new ErrorMock(404, 'NO_ENCONTRADO', `Ruta no encontrada: ${metodo} ${u.pathname}`);
      }
      this.autorizar(ruta.acceso);
      const coincidencia = ruta.patron.exec(u.pathname)!;
      resp = ruta.fn(coincidencia.slice(1).map(decodeURIComponent), u.searchParams, cuerpo);
    } catch (e) {
      if (!(e instanceof ErrorMock)) {
        throw e;
      }
      resp = {
        status: e.status,
        cuerpo: { error: { codigo: e.codigo, mensaje: e.message, detalle: e.detalle } },
      };
    }
    if (ruta?.auditar) {
      this.registrarAuditoria(ruta, resp.status);
    }
    return resp;
  }

  // ---------- Autenticación y permisos (§10.2) ----------
  private autenticar(usuarioId: string | null): void {
    if (usuarioId === null || usuarioId.trim() === '') {
      throw new ErrorMock(401, 'USUARIO_REQUERIDO', 'Falta la cabecera X-Usuario-Id.');
    }
    const u = this.fx.usuarios.find((x) => String(x.usuario_id) === usuarioId.trim());
    if (!u) {
      throw new ErrorMock(401, 'USUARIO_INVALIDO', 'El usuario indicado no existe o está inactivo.');
    }
    this.usuario = u;
  }
  private autorizar(acceso: Acceso): void {
    if ((acceso === 'secretaria' || acceso === 'jefa') && this.usuario?.rol !== acceso) {
      throw new ErrorMock(
        403,
        'ROL_NO_AUTORIZADO',
        `Esta operación no está permitida para el rol '${this.usuario?.rol}'.`,
      );
    }
  }
  private get yo(): UsuarioRef {
    return { usuario_id: this.usuario!.usuario_id, nombre: this.usuario!.nombre };
  }

  // ---------- Rutas ----------
  private definirRutas(): Ruta[] {
    const r = (
      metodo: string,
      plantilla: string,
      acceso: Acceso,
      accion: AccionAuditoria,
      interaccion: string,
      fn: Ruta['fn'],
      auditar = true,
    ): Ruta => ({
      metodo,
      plantilla,
      patron: new RegExp('^' + plantilla.replace(/\./g, '\\.').replace(/\{[^}]+\}/g, '([^/]+)') + '/?$'),
      acceso,
      accion,
      interaccion,
      auditar,
      fn,
    });
    return [
      r('GET', '/api/salud', 'publica', 'R', 'search-type', () => ok({ estado: 'ok', bd: 'ok' }), false),
      r('GET', '/api/usuarios', 'publica', 'R', 'search-type', () => ok(this.fx.usuarios), false),
      r('GET', '/api/sistema/reloj', 'ambos', 'R', 'read', () => ok(this.vistaReloj()), false),
      r('PUT', '/api/sistema/reloj', 'ambos', 'U', 'update', (_p, _q, b) => {
        const ahora = (b as { ahora?: unknown } | null)?.ahora;
        if (typeof ahora !== 'string' || !this.reloj.fijar(ahora)) {
          throw new ErrorMock(422, 'VALIDACION', "El campo 'ahora' debe ser una fecha y hora ISO 8601.");
        }
        return ok(this.vistaReloj());
      }),
      r('POST', '/api/sistema/reloj/reiniciar', 'ambos', 'E', 'operation', () => {
        this.reloj.reiniciar();
        return ok(this.vistaReloj());
      }),
      r('GET', '/api/catalogos', 'ambos', 'R', 'search-type', () => ok(this.fx.catalogos), false),
      r('GET', '/api/agenda', 'ambos', 'R', 'search-type', (_p, q) => ok(this.agenda(q))),
      r('GET', '/api/citas/{cita_id}', 'ambos', 'R', 'read', (p) => {
        const c = this.cita(p[0]);
        this.tocarCita(c);
        return ok(this.vistaCita(c));
      }),
      r('GET', '/api/citas/{cita_id}/historial', 'ambos', 'R', 'read', (p) => {
        const c = this.cita(p[0]);
        this.tocarCita(c);
        return ok(this.historialCitas.get(c.cita_id) ?? []);
      }),
      r('POST', '/api/citas/{cita_id}/transiciones', 'secretaria', 'U', 'update', (p, _q, b) =>
        ok(this.transicion(p[0], b)),
      ),
      r('GET', '/api/cupos', 'ambos', 'R', 'search-type', (_p, q) => ok(this.listarCupos(q))),
      r('GET', '/api/cupos/{id}', 'ambos', 'R', 'read', (p) => {
        this.expirarVencidos();
        return ok(this.detalleCupo(this.cupo(p[0])));
      }),
      r('GET', '/api/cupos/{id}/candidatos', 'ambos', 'R', 'search-type', (p, q) => ok(this.candidatos(p[0], q))),
      r('POST', '/api/cupos/{id}/ofertas', 'secretaria', 'C', 'create', (p, _q, b) => this.ofrecer(p[0], b)),
      r('POST', '/api/ofertas/{id}/respuesta', 'secretaria', 'U', 'update', (p, _q, b) => ok(this.responder(p[0], b))),
      r('GET', '/api/ofertas/export.csv', 'ambos', 'R', 'search-type', (_p, q) => this.exportarCsv(q)),
      r('GET', '/api/ofertas', 'ambos', 'R', 'search-type', (_p, q) => ok(this.historialOfertas(q))),
      r('GET', '/api/panel/resumen', 'jefa', 'R', 'search-type', (_p, q) => {
        this.expirarVencidos();
        return ok(this.panel(q));
      }),
      r('GET', '/api/panel/serie-diaria', 'jefa', 'R', 'search-type', (_p, q) => {
        this.expirarVencidos();
        return ok(this.serieDiaria(q));
      }),
      r('GET', '/api/pacientes/{paciente_id}/riesgo', 'ambos', 'R', 'read', (p, q) => {
        if (!this.pacienteConocido(p[0])) {
          throw new ErrorMock(404, 'NO_ENCONTRADO', `Paciente ${p[0]} no encontrado.`);
        }
        this.ent('Patient', p[0]);
        return ok(this.riesgo(p[0], q.get('fecha_referencia') ?? this.fechaRef()));
      }),
      r('GET', '/api/recordatorios', 'ambos', 'R', 'search-type', (_p, q) => ok(this.listarRecordatorios(q))),
      r('POST', '/api/recordatorios', 'secretaria', 'C', 'create', (_p, _q, b) =>
        ok(this.registrarRecordatorio(b), 201),
      ),
      r('GET', '/api/auditoria', 'jefa', 'R', 'search-type', (_p, q) => ok(this.listarAuditoria(q))),
    ];
  }

  // ---------- Utilidades de tiempo y entidades ----------
  private ahoraMs(): number {
    return this.reloj.ahoraMs();
  }
  private ahoraIso(): string {
    return aIsoSantiago(this.ahoraMs());
  }
  private fechaRef(): string {
    return fechaLocal(this.ahoraMs());
  }
  private vistaReloj() {
    return { ahora: this.ahoraIso(), fecha_referencia: this.fechaRef(), modo: 'simulado' as const, editable: true };
  }
  private ent(tipo: string, id: string): void {
    if (this.entidades.some((e) => e.tipo === tipo && e.id === id)) {
      return;
    }
    if (this.entidades.length >= MAX_ENTIDADES) {
      this.entidadesTruncadas = true;
      return;
    }
    this.entidades.push({ tipo, id });
  }
  private tocarCita(c: CitaBase): void {
    this.ent('Patient', c.paciente.paciente_id);
    this.ent('Appointment', c.cita_id);
  }

  // ---------- Búsquedas ----------
  private cita(id: string): CitaInterna {
    const c = this.citas.find((x) => x.cita_id === id);
    if (!c) {
      throw new ErrorMock(404, 'NO_ENCONTRADO', `Cita ${id} no encontrada.`);
    }
    return c;
  }
  private cupo(id: string): CupoInterno {
    const c = this.cupos.find((x) => String(x.cupo_id) === id);
    if (!c) {
      throw new ErrorMock(404, 'NO_ENCONTRADO', `Cupo ${id} no encontrado.`);
    }
    this.ent('Slot', String(c.cupo_id));
    return c;
  }
  private pacienteConocido(id: string): boolean {
    return (
      this.citas.some((c) => c.paciente.paciente_id === id) ||
      this.espera.some((e) => e.paciente_id === id) ||
      this.fx.historial_asistencia.some((h) => h.paciente_id === id)
    );
  }

  // ---------- R7: riesgo de inasistencia (§8.7) ----------
  private riesgo(pacienteId: string, fechaRef: string): RiesgoInasistencia {
    const clave = `${pacienteId}|${fechaRef}`;
    const cacheado = this.cacheRiesgo.get(clave);
    if (cacheado) {
      return cacheado;
    }
    const ini = sumarDias(fechaRef, -VENTANA_RIESGO_DIAS);
    const fechas = new Set<string>();
    for (const h of this.fx.historial_asistencia) {
      if (h.paciente_id === pacienteId && h.estado_final === 'no_asistio' && h.fecha >= ini && h.fecha <= fechaRef) {
        fechas.add(h.fecha);
      }
    }
    for (const c of this.citas) {
      if (c.paciente.paciente_id === pacienteId && c.estado === 'no_asistio') {
        const f = fechaLocal(ms(c.fecha_hora));
        if (f >= ini && f <= fechaRef) {
          fechas.add(f);
        }
      }
    }
    const lista = [...fechas].sort();
    const res: RiesgoInasistencia = {
      en_riesgo: lista.length >= 2,
      inasistencias_90d: lista.length,
      fechas: lista,
      fecha_referencia: fechaRef,
    };
    this.cacheRiesgo.set(clave, res);
    return res;
  }

  // ---------- Vistas ----------
  private cupoDeCita(citaId: string): CupoResumen | null {
    for (let i = this.cupos.length - 1; i >= 0; i--) {
      if (this.cupos[i].cita_origen_id === citaId) {
        return { cupo_id: this.cupos[i].cupo_id, estado: this.cupos[i].estado };
      }
    }
    return null;
  }
  private vistaCita(c: CitaInterna): Cita {
    const { motivo_cancelacion: _motivo, ...base } = c;
    return {
      ...base,
      riesgo_inasistencia: this.riesgo(c.paciente.paciente_id, this.fechaRef()),
      acciones_permitidas: [...TRANSICIONES[c.estado]],
      cupo: this.cupoDeCita(c.cita_id),
    };
  }
  private ofertasDe(cupoId: number): Oferta[] {
    return this.ofertas.filter((o) => o.cupo_id === cupoId).sort((a, b) => a.orden_en_cupo - b.orden_en_cupo);
  }
  private vistaCupo(c: CupoInterno): Cupo {
    const of = this.ofertasDe(c.cupo_id);
    const pendiente = of.find((o) => o.respuesta === 'pendiente');
    return {
      cupo_id: c.cupo_id,
      cita_origen_id: c.cita_origen_id,
      fecha_hora: c.fecha_hora,
      duracion_min: c.duracion_min,
      profesional_id: c.profesional_id,
      box: c.box,
      especialidad: c.especialidad,
      estado: c.estado,
      ofertas_realizadas: of.length,
      oferta_pendiente: pendiente ? { oferta_id: pendiente.oferta_id, paciente_id: pendiente.paciente_id } : null,
    };
  }
  private detalleCupo(c: CupoInterno) {
    const rec = c.cita_recuperada_id ? this.citas.find((x) => x.cita_id === c.cita_recuperada_id) : undefined;
    return {
      ...this.vistaCupo(c),
      ofertas: this.ofertasDe(c.cupo_id),
      cita_recuperada: rec ? this.vistaCita(rec) : null,
    };
  }

  // ---------- Agenda (§10.4) ----------
  private agenda(q: URLSearchParams): Agenda {
    this.expirarVencidos();
    const fecha = q.get('fecha') ?? this.fechaRef();
    const centro = q.get('centro_id') ?? this.usuario?.centro_id ?? this.fx.catalogos.centros[0].centro_id;
    const agruparPor = q.get('agrupar_por') === 'box' ? 'box' : 'profesional';
    const citasVista = this.citas
      .filter((c) => c.centro_id === centro && fechaLocal(ms(c.fecha_hora)) === fecha)
      .sort((a, b) => ms(a.fecha_hora) - ms(b.fecha_hora) || a.cita_id.localeCompare(b.cita_id))
      .map((c) => {
        this.tocarCita(c);
        return this.vistaCita(c);
      });
    const grupos = new Map<string, GrupoAgenda>();
    for (const c of citasVista) {
      const clave = agruparPor === 'box' ? c.box : c.profesional_id;
      let g = grupos.get(clave);
      if (!g) {
        g = {
          clave,
          etiqueta: agruparPor === 'box' ? `Box ${c.box}` : `${c.profesional_id} · ${c.especialidad.glosa}`,
          citas: [],
        };
        grupos.set(clave, g);
      }
      g.citas.push(c);
    }
    const porEstado: Partial<Record<EstadoCita, number>> = {};
    for (const c of citasVista) {
      porEstado[c.estado] = (porEstado[c.estado] ?? 0) + 1;
    }
    const cuposAbiertos = this.cupos.filter(
      (c) =>
        c.centro_id === centro &&
        fechaLocal(ms(c.fecha_hora)) === fecha &&
        (c.estado === 'disponible' || c.estado === 'ofreciendo'),
    ).length;
    const enRiesgo = new Set(
      citasVista.filter((c) => c.riesgo_inasistencia.en_riesgo).map((c) => c.paciente.paciente_id),
    );
    return {
      fecha,
      centro_id: centro,
      agrupado_por: agruparPor,
      ahora: this.ahoraIso(),
      fecha_referencia: this.fechaRef(),
      resumen: {
        total: citasVista.length,
        por_estado: porEstado,
        cupos_abiertos: cuposAbiertos,
        pacientes_en_riesgo: enRiesgo.size,
      },
      grupos: [...grupos.values()].sort((a, b) => a.clave.localeCompare(b.clave)),
    };
  }

  // ---------- R1/R2: transiciones (§8.1, §8.2, §10.5) ----------
  private transicion(citaId: string, cuerpo: unknown) {
    const b = (cuerpo ?? {}) as { estado_destino?: unknown; motivo_cancelacion?: unknown; observacion?: unknown };
    const c = this.cita(citaId);
    if (typeof b.estado_destino !== 'string' || !ESTADOS_CITA.includes(b.estado_destino as EstadoCita)) {
      throw new ErrorMock(422, 'VALIDACION', "El campo 'estado_destino' no es un estado de cita válido.");
    }
    const observacion = typeof b.observacion === 'string' ? b.observacion : null;
    return this.aplicarTransicion(c, b.estado_destino as EstadoCita, b.motivo_cancelacion, observacion);
  }

  private aplicarTransicion(c: CitaInterna, destino: EstadoCita, motivo: unknown, observacion: string | null) {
    const permitidos = TRANSICIONES[c.estado];
    if (!permitidos.includes(destino)) {
      throw new ErrorMock(409, 'TRANSICION_INVALIDA', `No se puede pasar de '${c.estado}' a '${destino}'.`, {
        estado_actual: c.estado,
        estado_solicitado: destino,
        permitidos: [...permitidos],
      });
    }
    const ahora = this.ahoraMs();
    const origen = c.estado;
    c.estado = destino;
    this.tocarCita(c);
    if (destino === 'cancelada') {
      c.motivo_cancelacion = MOTIVOS.includes(motivo as MotivoCancelacion)
        ? (motivo as MotivoCancelacion)
        : 'sin_informacion';
    }
    this.agregarHistorial(c.cita_id, {
      estado_origen: origen,
      estado_destino: destino,
      momento: aIsoSantiago(ahora),
      usuario: this.yo,
      observacion,
    });
    // R2 (§8.2)
    let libera = false;
    let motivoNo: 'MENOS_DE_60_MIN' | 'NO_ASISTIO_NO_LIBERA' | null = null;
    if (destino === 'no_asistio') {
      motivoNo = 'NO_ASISTIO_NO_LIBERA';
    } else if (destino === 'cancelada') {
      if (ms(c.fecha_hora) - ahora >= ANTICIPACION_MINIMA_MS) {
        libera = true;
      } else {
        motivoNo = 'MENOS_DE_60_MIN';
      }
    }
    let cupo: CupoResumen | null = null;
    if (libera) {
      const k: CupoInterno = {
        cupo_id: this.nextCupo++,
        cita_origen_id: c.cita_id,
        fecha_hora: c.fecha_hora,
        fecha_hora_fin: c.fecha_hora_fin,
        duracion_min: c.duracion_min,
        profesional_id: c.profesional_id,
        box: c.box,
        centro_id: c.centro_id,
        especialidad: c.especialidad,
        tipo_consulta: c.tipo_consulta,
        estado: 'disponible',
        liberado_en: aIsoSantiago(ahora),
        cerrado_en: null,
        cita_recuperada_id: null,
      };
      this.cupos.push(k);
      this.ent('Slot', String(k.cupo_id));
      cupo = { cupo_id: k.cupo_id, estado: k.estado };
    }
    return { cita: this.vistaCita(c), cupo_liberado: libera, cupo, motivo_no_liberado: motivoNo };
  }

  private agregarHistorial(citaId: string, h: HistorialEstadoCita): void {
    const l = this.historialCitas.get(citaId) ?? [];
    l.push(h);
    this.historialCitas.set(citaId, l);
  }

  // ---------- R5: expiración (§8.5) ----------
  private expirarVencidos(): void {
    const ahora = this.ahoraMs();
    for (const k of this.cupos) {
      if (ESTADOS_CUPO_ABIERTOS.includes(k.estado) && ms(k.fecha_hora) <= ahora) {
        for (const o of this.ofertas) {
          if (o.cupo_id === k.cupo_id && o.respuesta === 'pendiente') {
            o.respuesta = 'expirada';
            o.respondida_en = aIsoSantiago(ahora);
            o.respondida_por = null;
          }
        }
        k.estado = 'expirado';
        k.cerrado_en = aIsoSantiago(ahora);
      }
    }
  }

  // ---------- Cupos (§10.6) ----------
  private listarCupos(q: URLSearchParams): Cupo[] {
    this.expirarVencidos();
    const fecha = q.get('fecha');
    const centro = q.get('centro_id');
    const estado = q.get('estado');
    return this.cupos
      .filter(
        (k) =>
          (!fecha || fechaLocal(ms(k.fecha_hora)) === fecha) &&
          (!centro || k.centro_id === centro) &&
          (!estado || k.estado === estado),
      )
      .sort((a, b) => ms(a.fecha_hora) - ms(b.fecha_hora) || a.cupo_id - b.cupo_id)
      .map((k) => this.vistaCupo(k));
  }

  // ---------- R3/R4: candidatos (§8.3, §8.4, §10.7) ----------
  private ocupantes(pacienteId: string): CitaInterna[] {
    return this.citas.filter((c) => c.paciente.paciente_id === pacienteId && ESTADOS_OCUPANTES.includes(c.estado));
  }
  private evaluarElegibilidad(k: CupoInterno): { elegibles: EntradaEspera[]; excluidos: CandidatoExcluido[] } {
    const ini = ms(k.fecha_hora);
    const fin = ms(k.fecha_hora_fin);
    const elegibles: EntradaEspera[] = [];
    const excluidos: CandidatoExcluido[] = [];
    const candidatas = this.espera
      .filter(
        (e) => e.estado === 'activa' && e.especialidad.codigo === k.especialidad.codigo && e.centro_id === k.centro_id,
      )
      .sort(
        (a, b) =>
          PRIORIDAD_ORDEN[a.prioridad] - PRIORIDAD_ORDEN[b.prioridad] ||
          a.fecha_ingreso.localeCompare(b.fecha_ingreso) ||
          a.paciente_id.localeCompare(b.paciente_id) ||
          a.lista_espera_id - b.lista_espera_id,
      );
    for (const e of candidatas) {
      let motivo: MotivoExclusion | null = null;
      if (this.ocupantes(e.paciente_id).some((c) => solapa(ini, fin, ms(c.fecha_hora), ms(c.fecha_hora_fin)))) {
        motivo = 'TIENE_CITA_A_ESA_HORA';
      } else if (this.ofertas.some((o) => o.cupo_id === k.cupo_id && o.paciente_id === e.paciente_id)) {
        motivo = 'YA_OFRECIDO_EN_ESTE_CUPO';
      } else if (
        this.ofertas.some((o) => {
          if (o.paciente_id !== e.paciente_id || o.respuesta !== 'pendiente' || o.cupo_id === k.cupo_id) {
            return false;
          }
          const otro = this.cupos.find((x) => x.cupo_id === o.cupo_id)!;
          return solapa(ini, fin, ms(otro.fecha_hora), ms(otro.fecha_hora_fin));
        })
      ) {
        motivo = 'OFERTA_PENDIENTE_EN_CUPO_SIMULTANEO';
      }
      if (motivo) {
        excluidos.push({
          lista_espera_id: e.lista_espera_id,
          paciente_id: e.paciente_id,
          prioridad: e.prioridad,
          fecha_ingreso: e.fecha_ingreso,
          motivo_exclusion: motivo,
        });
      } else {
        elegibles.push(e);
      }
    }
    return { elegibles, excluidos };
  }

  /** Texto «por qué» determinista (§8.4). */
  private motivoCandidato(elegibles: EntradaEspera[], i: number): string {
    const e = elegibles[i];
    const dias = diasEntre(e.fecha_ingreso, this.fechaRef());
    let t = `Prioridad ${e.prioridad}; en lista de espera desde ${ddmmaaaa(e.fecha_ingreso)} (${dias} días).`;
    if (i === 0 && elegibles.length === 1) {
      t += ' Única persona elegible.';
    } else if (i === 0) {
      const q = elegibles[1];
      if (e.prioridad !== q.prioridad) {
        t += ` Va antes que ${q.paciente_id} por prioridad clínica (${e.prioridad} sobre ${q.prioridad}).`;
      } else if (e.fecha_ingreso !== q.fecha_ingreso) {
        t += ` Misma prioridad que ${q.paciente_id}; ingresó antes (${ddmmaaaa(e.fecha_ingreso)} vs ${ddmmaaaa(q.fecha_ingreso)}).`;
      } else {
        t += ` Empata con ${q.paciente_id} en prioridad y fecha; desempate por identificador.`;
      }
    } else {
      const r = elegibles[i - 1];
      if (e.prioridad !== r.prioridad) {
        t += ` Después de ${r.paciente_id} por prioridad clínica (${e.prioridad} tras ${r.prioridad}).`;
      } else if (e.fecha_ingreso !== r.fecha_ingreso) {
        t += ` Misma prioridad que ${r.paciente_id}, pero ingresó después (${ddmmaaaa(e.fecha_ingreso)} vs ${ddmmaaaa(r.fecha_ingreso)}).`;
      } else {
        t += ` Empata con ${r.paciente_id} en prioridad y fecha; desempate por identificador.`;
      }
    }
    const rg = this.riesgo(e.paciente_id, this.fechaRef());
    if (rg.en_riesgo) {
      t += ` Atención: riesgo de inasistencia (${rg.inasistencias_90d} inasistencias en 90 días).`;
    }
    return t;
  }

  private candidatos(id: string, q: URLSearchParams) {
    this.expirarVencidos();
    const k = this.cupo(id);
    const limite = Math.max(1, Number(q.get('limite') ?? 20) || 20);
    const incluir = q.get('incluir_excluidos') === 'true';
    if (k.estado === 'recuperado' || k.estado === 'expirado') {
      return {
        cupo: this.vistaCupo(k),
        criterio_orden: CRITERIO_ORDEN,
        total_elegibles: 0,
        candidatos: [] as Candidato[],
        excluidos: [] as CandidatoExcluido[],
      };
    }
    const { elegibles, excluidos } = this.evaluarElegibilidad(k);
    const candidatos: Candidato[] = elegibles.slice(0, limite).map((e, i) => {
      this.ent('Patient', e.paciente_id);
      return {
        posicion: i + 1,
        lista_espera_id: e.lista_espera_id,
        paciente_id: e.paciente_id,
        prioridad: e.prioridad,
        fecha_ingreso: e.fecha_ingreso,
        dias_en_espera: diasEntre(e.fecha_ingreso, this.fechaRef()),
        riesgo_inasistencia: this.riesgo(e.paciente_id, this.fechaRef()),
        motivo: this.motivoCandidato(elegibles, i),
      };
    });
    return {
      cupo: this.vistaCupo(k),
      criterio_orden: CRITERIO_ORDEN,
      total_elegibles: elegibles.length,
      candidatos,
      excluidos: incluir ? excluidos : [],
    };
  }

  // ---------- R5: ofrecer y responder (§8.5, §10.8, §10.9) ----------
  private crearOferta(k: CupoInterno, elegibles: EntradaEspera[], obs: string | null): Oferta {
    const e = elegibles[0];
    const of = this.ofertasDe(k.cupo_id);
    const oferta: Oferta = {
      oferta_id: this.nextOferta++,
      cupo_id: k.cupo_id,
      paciente_id: e.paciente_id,
      lista_espera_id: e.lista_espera_id,
      orden_en_cupo: of.length === 0 ? 1 : Math.max(...of.map((o) => o.orden_en_cupo)) + 1,
      prioridad: e.prioridad,
      fecha_ingreso: e.fecha_ingreso,
      motivo: this.motivoCandidato(elegibles, 0),
      ofrecida_en: this.ahoraIso(),
      ofrecida_por: this.yo,
      respuesta: 'pendiente',
      respondida_en: null,
      respondida_por: null,
      observacion: obs,
    };
    this.ofertas.push(oferta);
    k.estado = 'ofreciendo';
    this.ent('Patient', e.paciente_id);
    this.ent('Task', String(oferta.oferta_id));
    return oferta;
  }

  private ofrecer(id: string, cuerpo: unknown): RespuestaMock {
    const k = this.cupo(id);
    const vencido = ESTADOS_CUPO_ABIERTOS.includes(k.estado) && ms(k.fecha_hora) <= this.ahoraMs();
    this.expirarVencidos();
    if (vencido) {
      throw new ErrorMock(409, 'CUPO_VENCIDO', 'El cupo ya venció: la hora de inicio ya pasó.', {
        cupo_id: k.cupo_id,
      });
    }
    if (k.estado === 'recuperado' || k.estado === 'expirado') {
      throw new ErrorMock(409, 'CUPO_NO_DISPONIBLE', `El cupo está '${k.estado}' y no admite ofertas.`, {
        cupo_id: k.cupo_id,
        estado: k.estado,
      });
    }
    if (this.ofertasDe(k.cupo_id).some((o) => o.respuesta === 'pendiente')) {
      throw new ErrorMock(409, 'OFERTA_PENDIENTE_EXISTENTE', 'El cupo ya tiene una oferta pendiente de respuesta.', {
        cupo_id: k.cupo_id,
      });
    }
    const observacion = (cuerpo as { observacion?: unknown } | null)?.observacion;
    const obs = typeof observacion === 'string' ? observacion : null;
    const { elegibles } = this.evaluarElegibilidad(k);
    if (elegibles.length === 0) {
      k.estado = 'sin_candidatos';
      return ok({ oferta: null, cupo: this.vistaCupo(k) });
    }
    const oferta = this.crearOferta(k, elegibles, obs);
    return ok({ oferta, cupo: this.vistaCupo(k) }, 201);
  }

  private responder(id: string, cuerpo: unknown) {
    const b = (cuerpo ?? {}) as { respuesta?: unknown; observacion?: unknown };
    if (b.respuesta !== 'acepta' && b.respuesta !== 'rechaza' && b.respuesta !== 'no_contesta') {
      throw new ErrorMock(422, 'VALIDACION', "El campo 'respuesta' debe ser acepta, rechaza o no_contesta.");
    }
    const oferta = this.ofertas.find((o) => String(o.oferta_id) === id);
    if (!oferta) {
      throw new ErrorMock(404, 'NO_ENCONTRADO', `Oferta ${id} no encontrada.`);
    }
    this.expirarVencidos();
    this.ent('Task', String(oferta.oferta_id));
    this.ent('Patient', oferta.paciente_id);
    if (oferta.respuesta !== 'pendiente') {
      throw new ErrorMock(409, 'OFERTA_YA_RESPONDIDA', `La oferta ya fue respondida (${oferta.respuesta}).`, {
        respuesta: oferta.respuesta,
      });
    }
    const k = this.cupos.find((x) => x.cupo_id === oferta.cupo_id)!;
    const ahoraIso = this.ahoraIso();
    const obs = typeof b.observacion === 'string' ? b.observacion : null;
    if (b.respuesta === 'acepta') {
      const ini = ms(k.fecha_hora);
      const fin = ms(k.fecha_hora_fin);
      if (this.ocupantes(oferta.paciente_id).some((c) => solapa(ini, fin, ms(c.fecha_hora), ms(c.fecha_hora_fin)))) {
        throw new ErrorMock(409, 'PACIENTE_CON_CITA_A_ESA_HORA', 'La persona ya tiene una cita a esa hora.', {
          paciente_id: oferta.paciente_id,
        });
      }
      const boxOcupado = this.citas.some(
        (c) =>
          c.centro_id === k.centro_id &&
          c.box === k.box &&
          ESTADOS_OCUPANTES.includes(c.estado) &&
          solapa(ini, fin, ms(c.fecha_hora), ms(c.fecha_hora_fin)),
      );
      if (boxOcupado) {
        throw new ErrorMock(409, 'BOX_OCUPADO', `El box ${k.box} está ocupado a esa hora.`, { box: k.box });
      }
      oferta.respuesta = 'acepta';
      oferta.respondida_en = ahoraIso;
      oferta.respondida_por = this.yo;
      oferta.observacion = obs ?? oferta.observacion;
      const recId = `REC-${String(this.nextRec++).padStart(6, '0')}`;
      const origen = this.citas.find((c) => c.cita_id === k.cita_origen_id);
      const espera = this.espera.find((e) => e.lista_espera_id === oferta.lista_espera_id)!;
      const nueva: CitaInterna = {
        cita_id: recId,
        fecha_hora: k.fecha_hora,
        fecha_hora_fin: k.fecha_hora_fin,
        duracion_min: k.duracion_min,
        profesional_id: k.profesional_id,
        box: k.box,
        centro_id: k.centro_id,
        especialidad: k.especialidad,
        tipo_consulta: origen?.tipo_consulta ?? k.tipo_consulta,
        paciente: { paciente_id: oferta.paciente_id, tipo_identificador: espera.tipo_identificador },
        estado: 'confirmada',
        origen: 'recuperada',
      };
      this.citas.push(nueva);
      this.agregarHistorial(recId, {
        estado_origen: null,
        estado_destino: 'confirmada',
        momento: ahoraIso,
        usuario: this.yo,
        observacion: `Cupo recuperado #${k.cupo_id}`,
      });
      espera.estado = 'asignada';
      espera.asignada_cupo_id = k.cupo_id;
      k.estado = 'recuperado';
      k.cerrado_en = ahoraIso;
      k.cita_recuperada_id = recId;
      this.tocarCita(nueva);
      return { oferta, cupo: this.vistaCupo(k), siguiente_oferta: null, cita_creada: this.vistaCita(nueva) };
    }
    oferta.respuesta = b.respuesta as RespuestaOferta;
    oferta.respondida_en = ahoraIso;
    oferta.respondida_por = this.yo;
    oferta.observacion = obs ?? oferta.observacion;
    const { elegibles } = this.evaluarElegibilidad(k);
    let siguiente: Oferta | null = null;
    if (elegibles.length > 0) {
      siguiente = this.crearOferta(k, elegibles, null);
    } else {
      k.estado = 'sin_candidatos';
    }
    return { oferta, cupo: this.vistaCupo(k), siguiente_oferta: siguiente, cita_creada: null };
  }

  // ---------- Historial de ofertas y CSV (§10.10) ----------
  private ofertasFiltradas(q: URLSearchParams): OfertaHistorial[] {
    this.expirarVencidos();
    const desde = q.get('desde');
    const hasta = q.get('hasta');
    const centro = q.get('centro_id');
    const esp = q.get('especialidad_codigo');
    const resp = q.get('respuesta');
    const pac = q.get('paciente_id');
    return this.ofertas
      .filter((o) => {
        const k = this.cupos.find((x) => x.cupo_id === o.cupo_id)!;
        const f = fechaLocal(ms(o.ofrecida_en));
        return (
          (!desde || f >= desde) &&
          (!hasta || f <= hasta) &&
          (!centro || k.centro_id === centro) &&
          (!esp || k.especialidad.codigo === esp) &&
          (!resp || o.respuesta === resp) &&
          (!pac || o.paciente_id === pac)
        );
      })
      .sort((a, b) => ms(b.ofrecida_en) - ms(a.ofrecida_en) || b.oferta_id - a.oferta_id)
      .map((o) => {
        const k = this.cupos.find((x) => x.cupo_id === o.cupo_id)!;
        this.ent('Patient', o.paciente_id);
        return {
          ...o,
          cupo: {
            fecha_hora: k.fecha_hora,
            profesional_id: k.profesional_id,
            box: k.box,
            especialidad: k.especialidad,
          },
        };
      });
  }
  private historialOfertas(q: URLSearchParams) {
    const todas = this.ofertasFiltradas(q);
    const { pagina, tamano, inicio } = this.paginar(q);
    return { total: todas.length, pagina, tamano, items: todas.slice(inicio, inicio + tamano) };
  }
  private paginar(q: URLSearchParams): { pagina: number; tamano: number; inicio: number } {
    const pagina = Math.max(1, Math.floor(Number(q.get('pagina') ?? 1)) || 1);
    const tamano = Math.min(500, Math.max(1, Math.floor(Number(q.get('tamano') ?? 50)) || 50));
    return { pagina, tamano, inicio: (pagina - 1) * tamano };
  }
  private exportarCsv(q: URLSearchParams): RespuestaMock {
    const columnas = [
      'oferta_id',
      'cupo_id',
      'fecha_cupo',
      'hora_cupo',
      'especialidad_codigo',
      'especialidad',
      'profesional_id',
      'box',
      'paciente_id',
      'prioridad',
      'fecha_ingreso',
      'orden_en_cupo',
      'ofrecida_en',
      'ofrecida_por',
      'respuesta',
      'respondida_en',
      'respondida_por',
      'observacion',
    ];
    const esc = (v: unknown): string => {
      const s = v === null || v === undefined ? '' : String(v);
      return /[;"\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
    };
    const filas = this.ofertasFiltradas(q).map((o) => {
      const t = ms(o.cupo.fecha_hora);
      return [
        o.oferta_id,
        o.cupo_id,
        fechaLocal(t),
        horaLocal(t),
        o.cupo.especialidad.codigo,
        o.cupo.especialidad.glosa,
        o.cupo.profesional_id,
        o.cupo.box,
        o.paciente_id,
        o.prioridad,
        o.fecha_ingreso,
        o.orden_en_cupo,
        o.ofrecida_en,
        o.ofrecida_por.nombre,
        o.respuesta,
        o.respondida_en,
        o.respondida_por?.nombre,
        o.observacion,
      ]
        .map(esc)
        .join(';');
    });
    return { status: 200, texto: true, cuerpo: '\uFEFF' + [columnas.join(';'), ...filas].join('\r\n') + '\r\n' };
  }

  // ---------- Panel (§12) ----------
  private rangoPanel(q: URLSearchParams): { desde: string; hasta: string } {
    const fechas = this.citas.map((c) => fechaLocal(ms(c.fecha_hora))).sort();
    return { desde: q.get('desde') ?? fechas[0], hasta: q.get('hasta') ?? fechas[fechas.length - 1] };
  }
  private panel(q: URLSearchParams): PanelResumen {
    const { desde, hasta } = this.rangoPanel(q);
    const centro = q.get('centro_id');
    const esp = q.get('especialidad_codigo');
    const enRango = (iso: string): boolean => {
      const f = fechaLocal(ms(iso));
      return f >= desde && f <= hasta;
    };
    const citas = this.citas.filter(
      (c) => enRango(c.fecha_hora) && (!centro || c.centro_id === centro) && (!esp || c.especialidad.codigo === esp),
    );
    const cupos = this.cupos.filter(
      (k) => enRango(k.fecha_hora) && (!centro || k.centro_id === centro) && (!esp || k.especialidad.codigo === esp),
    );
    const cancel = citas.filter((c) => c.estado === 'cancelada');
    const conCupo = cancel.filter((c) => this.cupos.some((k) => k.cita_origen_id === c.cita_id));
    const tardias = cancel.filter((c) => !this.cupos.some((k) => k.cita_origen_id === c.cita_id));
    const noAsistio = citas.filter((c) => c.estado === 'no_asistio');
    const sinCand = cupos.filter((k) => k.estado === 'sin_candidatos');
    const expirados = cupos.filter((k) => k.estado === 'expirado');
    const recuperados = cupos.filter((k) => k.estado === 'recuperado');
    const enCurso = cupos.filter((k) => k.estado === 'disponible' || k.estado === 'ofreciendo');
    const suma = (l: { duracion_min: number }[]): number => l.reduce((a, x) => a + x.duracion_min, 0);
    const programadas = citas.filter((c) => c.origen === 'importada').length;
    const perdidas = noAsistio.length + tardias.length + sinCand.length + expirados.length;
    const minutos = suma(noAsistio) + suma(tardias) + suma(sinCand) + suma(expirados);
    const idsCupos = new Set(cupos.map((k) => k.cupo_id));
    const ofertas = this.ofertas.filter((o) => idsCupos.has(o.cupo_id));
    const cuenta = (r: RespuestaOferta): number => ofertas.filter((o) => o.respuesta === r).length;
    const idsRec = new Set(recuperados.map((k) => k.cupo_id));
    const motivos = new Map<MotivoCancelacion, number>();
    for (const c of cancel) {
      const m = c.motivo_cancelacion ?? 'sin_informacion';
      motivos.set(m, (motivos.get(m) ?? 0) + 1);
    }
    const etiquetaMotivo = (m: MotivoCancelacion): string =>
      this.fx.catalogos.motivos_cancelacion.find((x) => x.valor === m)?.etiqueta ?? m;
    const especialidades = new Map<string, CodigoGlosa>();
    for (const c of citas) {
      especialidades.set(c.especialidad.codigo, c.especialidad);
    }
    return {
      filtros: { desde, hasta, centro_id: centro, especialidad_codigo: esp },
      kpis: {
        citas_programadas: programadas,
        citas_recuperadas: citas.filter((c) => c.origen === 'recuperada').length,
        atendidas: citas.filter((c) => c.estado === 'atendida').length,
        cancelaciones: cancel.length,
        cancelaciones_con_cupo: conCupo.length,
        cancelaciones_tardias: tardias.length,
        no_asistio: noAsistio.length,
        cupos_liberados: cupos.length,
        cupos_recuperados: recuperados.length,
        cupos_perdidos: sinCand.length + expirados.length,
        cupos_en_curso: enCurso.length,
        tasa_recuperacion: cupos.length ? redondear(recuperados.length / cupos.length) : null,
        horas_perdidas: perdidas,
        minutos_perdidos: minutos,
        tasa_perdida: programadas ? redondear(perdidas / programadas) : null,
      },
      causas_perdida: [
        { causa: 'no_asistio', etiqueta: 'No asistió', cantidad: noAsistio.length, minutos: suma(noAsistio) },
        {
          causa: 'cancelacion_tardia',
          etiqueta: 'Cancelación con menos de 60 min',
          cantidad: tardias.length,
          minutos: suma(tardias),
        },
        {
          causa: 'cupo_sin_candidatos',
          etiqueta: 'Cupo sin candidatos elegibles',
          cantidad: sinCand.length,
          minutos: suma(sinCand),
        },
        {
          causa: 'cupo_expirado',
          etiqueta: 'Cupo vencido sin aceptación',
          cantidad: expirados.length,
          minutos: suma(expirados),
        },
      ],
      motivos_cancelacion: [...motivos.entries()]
        .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
        .map(([motivo, cantidad]) => ({ motivo, etiqueta: etiquetaMotivo(motivo), cantidad })),
      ofertas: {
        total: ofertas.length,
        acepta: cuenta('acepta'),
        rechaza: cuenta('rechaza'),
        no_contesta: cuenta('no_contesta'),
        expirada: cuenta('expirada'),
        pendiente: cuenta('pendiente'),
        promedio_ofertas_por_cupo_recuperado: recuperados.length
          ? redondear(ofertas.filter((o) => idsRec.has(o.cupo_id)).length / recuperados.length)
          : null,
      },
      por_especialidad: [...especialidades.values()]
        .sort((a, b) => a.glosa.localeCompare(b.glosa))
        .map((e) => {
          const cs = citas.filter((c) => c.especialidad.codigo === e.codigo);
          const ks = cupos.filter((k) => k.especialidad.codigo === e.codigo);
          const rec = ks.filter((k) => k.estado === 'recuperado').length;
          return {
            especialidad: e,
            citas_programadas: cs.filter((c) => c.origen === 'importada').length,
            no_asistio: cs.filter((c) => c.estado === 'no_asistio').length,
            cupos_liberados: ks.length,
            cupos_recuperados: rec,
            tasa_recuperacion: ks.length ? redondear(rec / ks.length) : null,
          };
        }),
    };
  }
  private serieDiaria(q: URLSearchParams): SerieDiariaItem[] {
    const { desde, hasta } = this.rangoPanel(q);
    const centro = q.get('centro_id');
    const esp = q.get('especialidad_codigo');
    const serie: SerieDiariaItem[] = [];
    const total = Math.min(diasEntre(desde, hasta), 400);
    for (let i = 0; i <= total; i++) {
      const fecha = sumarDias(desde, i);
      const ks = this.cupos.filter(
        (k) =>
          fechaLocal(ms(k.fecha_hora)) === fecha &&
          (!centro || k.centro_id === centro) &&
          (!esp || k.especialidad.codigo === esp),
      );
      serie.push({
        fecha,
        liberados: ks.length,
        recuperados: ks.filter((k) => k.estado === 'recuperado').length,
        perdidos: ks.filter((k) => k.estado === 'sin_candidatos' || k.estado === 'expirado').length,
        no_asistio: this.citas.filter(
          (c) =>
            c.estado === 'no_asistio' &&
            fechaLocal(ms(c.fecha_hora)) === fecha &&
            (!centro || c.centro_id === centro) &&
            (!esp || c.especialidad.codigo === esp),
        ).length,
      });
    }
    return serie;
  }

  // ---------- Recordatorios (§13) ----------
  private ultimoRecordatorio(citaId: string): RecordatorioItem['ultimo_recordatorio'] {
    const l = this.recordatorios.filter((r) => r.cita_id === citaId);
    const u = l[l.length - 1];
    return u ? { resultado: u.resultado, registrado_en: u.registrado_en, usuario: u.usuario } : null;
  }
  private listarRecordatorios(q: URLSearchParams): RecordatorioItem[] {
    const fecha = q.get('fecha') ?? sumarDias(this.fechaRef(), 1);
    const centro = q.get('centro_id') ?? this.usuario?.centro_id ?? this.fx.catalogos.centros[0].centro_id;
    const items = this.citas
      .filter((c) => c.estado === 'agendada' && c.centro_id === centro && fechaLocal(ms(c.fecha_hora)) === fecha)
      .map((c) => {
        this.tocarCita(c);
        return this.vistaCita(c);
      })
      .sort(
        (a, b) =>
          Number(b.riesgo_inasistencia.en_riesgo) - Number(a.riesgo_inasistencia.en_riesgo) ||
          b.riesgo_inasistencia.inasistencias_90d - a.riesgo_inasistencia.inasistencias_90d ||
          ms(a.fecha_hora) - ms(b.fecha_hora) ||
          a.cita_id.localeCompare(b.cita_id),
      );
    return items.map((c, i) => {
      const n = c.riesgo_inasistencia.inasistencias_90d;
      const motivo = c.riesgo_inasistencia.en_riesgo
        ? `Riesgo de inasistencia: ${n} inasistencias en 90 días`
        : n === 1
          ? '1 inasistencia en 90 días'
          : 'Sin inasistencias recientes';
      return { ...c, prioridad_recordatorio: i + 1, motivo, ultimo_recordatorio: this.ultimoRecordatorio(c.cita_id) };
    });
  }
  private registrarRecordatorio(cuerpo: unknown) {
    const b = (cuerpo ?? {}) as { cita_id?: unknown; resultado?: unknown; observacion?: unknown };
    const resultados: ResultadoRecordatorio[] = ['confirma', 'no_contesta', 'mensaje_dejado'];
    if (typeof b.cita_id !== 'string' || !resultados.includes(b.resultado as ResultadoRecordatorio)) {
      throw new ErrorMock(422, 'VALIDACION', "Se requieren 'cita_id' y un 'resultado' válido.");
    }
    const c = this.cita(b.cita_id);
    this.tocarCita(c);
    const rec: RecordatorioInterno = {
      recordatorio_id: this.recordatorios.length + 1,
      cita_id: c.cita_id,
      registrado_en: this.ahoraIso(),
      usuario: this.yo,
      resultado: b.resultado as ResultadoRecordatorio,
      observacion: typeof b.observacion === 'string' ? b.observacion : null,
    };
    this.recordatorios.push(rec);
    if (rec.resultado === 'confirma' && c.estado === 'agendada') {
      this.aplicarTransicion(c, 'confirmada', null, 'Confirmada por recordatorio');
    }
    const { recordatorio_id: _id, ...recordatorio } = rec;
    return { recordatorio, cita: this.vistaCita(c) };
  }

  // ---------- Auditoría (§10.12, §22.7) ----------
  private registrarAuditoria(ruta: Ruta, status: number): void {
    this.auditoria.push({
      id: this.nextAuditoria++,
      registrado_en: aIsoSantiago(Date.now()),
      momento_sistema: this.ahoraIso(),
      usuario_id: this.usuario?.usuario_id ?? null,
      accion: ruta.accion,
      interaccion: ruta.interaccion,
      metodo_http: ruta.metodo,
      ruta: ruta.plantilla,
      http_status: status,
      resultado: status >= 500 ? 8 : status >= 400 ? 4 : 0,
      entidades: [...this.entidades],
      entidades_truncadas: this.entidadesTruncadas,
    });
  }
  private listarAuditoria(q: URLSearchParams) {
    const desde = q.get('desde');
    const hasta = q.get('hasta');
    const usuario = q.get('usuario_id');
    const paciente = q.get('paciente_id');
    const accion = q.get('accion');
    const filtrados = this.auditoria
      .filter(
        (e) =>
          (!desde || fechaLocal(ms(e.registrado_en)) >= desde) &&
          (!hasta || fechaLocal(ms(e.registrado_en)) <= hasta) &&
          (!usuario || String(e.usuario_id) === usuario) &&
          (!paciente || e.entidades.some((x) => x.tipo === 'Patient' && x.id === paciente)) &&
          (!accion || e.accion === accion),
      )
      .sort((a, b) => ms(b.registrado_en) - ms(a.registrado_en) || b.id - a.id);
    const { pagina, tamano, inicio } = this.paginar(q);
    return { total: filtrados.length, pagina, tamano, items: filtrados.slice(inicio, inicio + tamano) };
  }
}
