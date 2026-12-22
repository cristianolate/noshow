/**
 * Contratos de la API (spec §10, §12, §13). Nombres de campos idénticos al backend.
 * Compartido por los servicios; validado contra `app.openapi()` (D62). Fechas y horas viajan como ISO 8601 (string).
 */

// ---------- Tipos literales ----------
export type EstadoCita = 'agendada' | 'confirmada' | 'llego' | 'atendida' | 'cancelada' | 'no_asistio';
export type OrigenCita = 'importada' | 'recuperada';
export type MotivoCancelacion = 'paciente_avisa' | 'enfermedad' | 'trabajo' | 'transporte' | 'otro' | 'sin_informacion';
export type EstadoCupo = 'disponible' | 'ofreciendo' | 'recuperado' | 'sin_candidatos' | 'expirado';
export type RespuestaOferta = 'pendiente' | 'acepta' | 'rechaza' | 'no_contesta' | 'expirada';
/** Respuestas que envía la secretaria (POST /api/ofertas/{id}/respuesta). */
export type RespuestaOfertaEnviable = 'acepta' | 'rechaza' | 'no_contesta';
export type Prioridad = 'Alta' | 'Media' | 'Baja';
export type MotivoNoLiberado = 'MENOS_DE_60_MIN' | 'NO_ASISTIO_NO_LIBERA';
export type MotivoExclusion =
  'TIENE_CITA_A_ESA_HORA' | 'YA_OFRECIDO_EN_ESTE_CUPO' | 'OFERTA_PENDIENTE_EN_CUPO_SIMULTANEO';
export type RolUsuario = 'secretaria' | 'jefa';
export type AgruparPor = 'profesional' | 'box';
export type ModoReloj = 'simulado' | 'real';
export type ResultadoRecordatorio = 'confirma' | 'no_contesta' | 'mensaje_dejado';
export type CausaPerdida = 'no_asistio' | 'cancelacion_tardia' | 'cupo_sin_candidatos' | 'cupo_expirado';

export type CodigoError =
  | 'USUARIO_REQUERIDO'
  | 'USUARIO_INVALIDO'
  | 'ROL_NO_AUTORIZADO'
  | 'NO_ENCONTRADO'
  | 'TRANSICION_INVALIDA'
  | 'BOX_OCUPADO'
  | 'CUPO_NO_DISPONIBLE'
  | 'CUPO_VENCIDO'
  | 'OFERTA_PENDIENTE_EXISTENTE'
  | 'OFERTA_YA_RESPONDIDA'
  | 'PACIENTE_CON_CITA_A_ESA_HORA'
  | 'RELOJ_NO_EDITABLE'
  | 'OFERTA_INMUTABLE'
  | 'LISTA_ESPERA_NO_ACTIVA'
  | 'VALIDACION';

// ---------- §10.1 Errores ----------
export interface ErrorApi {
  error: {
    codigo: CodigoError;
    mensaje: string;
    detalle?: Record<string, unknown> | null;
  };
}

// ---------- Comunes ----------
export interface CodigoGlosa {
  codigo: string;
  glosa: string;
}
export interface UsuarioRef {
  usuario_id: number;
  nombre: string;
}

// ---------- §10.3 Sistema, usuarios, catálogos ----------
/** GET /api/salud */
export interface Salud {
  estado: string;
  bd: string;
}
/** GET /api/usuarios */
export interface Usuario {
  usuario_id: number;
  nombre: string;
  rol: RolUsuario;
  centro_id: string | null;
}
/** GET/PUT /api/sistema/reloj y POST /api/sistema/reloj/reiniciar */
export interface Reloj {
  ahora: string;
  fecha_referencia: string;
  modo: ModoReloj;
  editable: boolean;
}
/** Body de PUT /api/sistema/reloj */
export interface RelojEntrada {
  ahora: string;
}
export interface Centro {
  centro_id: string;
  nombre: string;
  codigo_deis: string;
  region: CodigoGlosa;
  comuna: CodigoGlosa;
}
export interface OpcionCatalogo<V extends string = string> {
  valor: V;
  etiqueta: string;
}
/** GET /api/catalogos */
export interface Catalogos {
  centros: Centro[];
  especialidades: CodigoGlosa[];
  estados_cita: OpcionCatalogo<EstadoCita>[];
  motivos_cancelacion: OpcionCatalogo<MotivoCancelacion>[];
  fechas_con_agenda: string[];
}

// ---------- Riesgo de inasistencia ----------
export interface RiesgoInasistencia {
  en_riesgo: boolean;
  inasistencias_90d: number;
  fechas: string[];
  fecha_referencia: string;
}

// ---------- §10.4 Agenda / §10.5 Citas ----------
export interface CupoResumen {
  cupo_id: number;
  estado: EstadoCupo;
}
export interface PacienteRef {
  paciente_id: string;
  tipo_identificador: CodigoGlosa | null;
}
export interface Cita {
  cita_id: string;
  fecha_hora: string;
  fecha_hora_fin: string;
  duracion_min: number;
  profesional_id: string;
  box: string;
  centro_id: string;
  especialidad: CodigoGlosa;
  tipo_consulta: CodigoGlosa | null;
  paciente: PacienteRef;
  estado: EstadoCita;
  origen: OrigenCita;
  riesgo_inasistencia: RiesgoInasistencia;
  acciones_permitidas: EstadoCita[];
  cupo: CupoResumen | null;
}
export interface ResumenAgenda {
  total: number;
  por_estado: Partial<Record<EstadoCita, number>>;
  cupos_abiertos: number;
  pacientes_en_riesgo: number;
}
export interface GrupoAgenda {
  clave: string;
  etiqueta: string;
  citas: Cita[];
}
/** GET /api/agenda */
export interface Agenda {
  fecha: string;
  centro_id: string;
  agrupado_por: AgruparPor;
  ahora: string;
  fecha_referencia: string;
  resumen: ResumenAgenda;
  grupos: GrupoAgenda[];
}
export interface ConsultaAgenda {
  fecha?: string;
  centro_id?: string;
  agrupar_por?: AgruparPor;
}

/** GET /api/citas/{cita_id}/historial (cada ítem) */
export interface HistorialEstadoCita {
  estado_origen: EstadoCita | null;
  estado_destino: EstadoCita;
  momento: string;
  usuario: UsuarioRef | null;
  observacion: string | null;
}
/** Body de POST /api/citas/{cita_id}/transiciones */
export interface TransicionEntrada {
  estado_destino: EstadoCita;
  motivo_cancelacion?: MotivoCancelacion;
  observacion?: string | null;
}
/** 200 de POST /api/citas/{cita_id}/transiciones */
export interface TransicionRespuesta {
  cita: Cita;
  cupo_liberado: boolean;
  cupo: CupoResumen | null;
  motivo_no_liberado: MotivoNoLiberado | null;
}

// ---------- §10.6 Cupos ----------
export interface OfertaPendienteRef {
  oferta_id: number;
  paciente_id: string;
}
/** GET /api/cupos (cada ítem) */
export interface Cupo {
  cupo_id: number;
  cita_origen_id: string;
  fecha_hora: string;
  duracion_min: number;
  profesional_id: string;
  box: string;
  especialidad: CodigoGlosa;
  estado: EstadoCupo;
  ofertas_realizadas: number;
  oferta_pendiente: OfertaPendienteRef | null;
}
export interface ConsultaCupos {
  fecha?: string;
  centro_id?: string;
  estado?: EstadoCupo;
}
/** GET /api/cupos/{id} */
export interface CupoDetalle extends Cupo {
  ofertas: Oferta[];
  cita_recuperada: Cita | null;
}

// ---------- §10.7 Candidatos ----------
export interface Candidato {
  posicion: number;
  lista_espera_id: number;
  paciente_id: string;
  prioridad: Prioridad;
  fecha_ingreso: string;
  dias_en_espera: number;
  riesgo_inasistencia: RiesgoInasistencia;
  motivo: string;
}
export interface CandidatoExcluido {
  lista_espera_id: number;
  paciente_id: string;
  prioridad: Prioridad;
  fecha_ingreso: string;
  motivo_exclusion: MotivoExclusion;
}
/** GET /api/cupos/{id}/candidatos */
export interface CandidatosRespuesta {
  cupo: Cupo;
  criterio_orden: string;
  total_elegibles: number;
  candidatos: Candidato[];
  excluidos: CandidatoExcluido[];
}
export interface ConsultaCandidatos {
  limite?: number;
  incluir_excluidos?: boolean;
}

// ---------- §10.8 Ofrecer / §10.9 Responder ----------
/** Oferta completa */
export interface Oferta {
  oferta_id: number;
  cupo_id: number;
  paciente_id: string;
  lista_espera_id: number;
  orden_en_cupo: number;
  prioridad: Prioridad;
  fecha_ingreso: string;
  motivo: string;
  ofrecida_en: string;
  ofrecida_por: UsuarioRef;
  respuesta: RespuestaOferta;
  respondida_en: string | null;
  respondida_por: UsuarioRef | null;
  observacion: string | null;
}
/** Body (opcional) de POST /api/cupos/{id}/ofertas */
export interface OfrecerEntrada {
  observacion?: string | null;
}
/** 201 (oferta) o 200 sin elegibles (oferta null) de POST /api/cupos/{id}/ofertas */
export interface OfrecerRespuesta {
  oferta: Oferta | null;
  cupo: Cupo;
}
/** Body de POST /api/ofertas/{id}/respuesta */
export interface ResponderOfertaEntrada {
  respuesta: RespuestaOfertaEnviable;
  observacion?: string | null;
}
/** 200 de POST /api/ofertas/{id}/respuesta */
export interface ResponderOfertaRespuesta {
  oferta: Oferta;
  cupo: Cupo;
  siguiente_oferta: Oferta | null;
  cita_creada: Cita | null;
}

// ---------- §10.10 Historial de ofertas ----------
export interface CupoEnOferta {
  fecha_hora: string;
  profesional_id: string;
  box: string;
  especialidad: CodigoGlosa;
}
export interface OfertaHistorial extends Oferta {
  cupo: CupoEnOferta;
}
/** GET /api/ofertas */
export interface PaginaOfertas {
  total: number;
  pagina: number;
  tamano: number;
  items: OfertaHistorial[];
}
/** Filtros de GET /api/ofertas y /api/ofertas/export.csv (estos dos últimos sin pagina/tamano) */
export interface ConsultaOfertas {
  desde?: string;
  hasta?: string;
  centro_id?: string;
  especialidad_codigo?: string;
  respuesta?: RespuestaOferta;
  paciente_id?: string;
  pagina?: number;
  tamano?: number;
}

// ---------- §12 Panel ----------
export interface FiltrosPanel {
  desde: string;
  hasta: string;
  centro_id: string | null;
  especialidad_codigo: string | null;
}
export interface KpisPanel {
  citas_programadas: number;
  citas_recuperadas: number;
  atendidas: number;
  cancelaciones: number;
  cancelaciones_con_cupo: number;
  cancelaciones_tardias: number;
  /** D55: canceladas importadas sin `cancelada_en` ni cupo. */
  cancelaciones_sin_registro: number;
  no_asistio: number;
  cupos_liberados: number;
  cupos_recuperados: number;
  cupos_perdidos: number;
  cupos_en_curso: number;
  tasa_recuperacion: number | null;
  horas_perdidas: number;
  minutos_perdidos: number;
  tasa_perdida: number | null;
}
export interface CausaPerdidaItem {
  causa: CausaPerdida;
  etiqueta: string;
  cantidad: number;
  minutos: number;
}
export interface MotivoCancelacionItem {
  motivo: MotivoCancelacion;
  etiqueta: string;
  cantidad: number;
}
export interface EmbudoOfertas {
  total: number;
  acepta: number;
  rechaza: number;
  no_contesta: number;
  expirada: number;
  pendiente: number;
  promedio_ofertas_por_cupo_recuperado: number | null;
}
export interface PanelPorEspecialidad {
  especialidad: CodigoGlosa;
  citas_programadas: number;
  no_asistio: number;
  cupos_liberados: number;
  cupos_recuperados: number;
  tasa_recuperacion: number | null;
}
/** GET /api/panel/resumen */
export interface PanelResumen {
  filtros: FiltrosPanel;
  kpis: KpisPanel;
  causas_perdida: CausaPerdidaItem[];
  motivos_cancelacion: MotivoCancelacionItem[];
  ofertas: EmbudoOfertas;
  por_especialidad: PanelPorEspecialidad[];
}
/** GET /api/panel/serie-diaria (cada ítem) */
export interface SerieDiariaItem {
  fecha: string;
  liberados: number;
  recuperados: number;
  perdidos: number;
  no_asistio: number;
}
export interface ConsultaPanel {
  desde?: string;
  hasta?: string;
  centro_id?: string;
  especialidad_codigo?: string;
}

// ---------- §10.11 Riesgo ----------
/** GET /api/pacientes/{paciente_id}/riesgo */
export type RiesgoPaciente = RiesgoInasistencia;

// ---------- §13 Recordatorios ----------
export interface UltimoRecordatorio {
  resultado: ResultadoRecordatorio;
  registrado_en: string;
  usuario: UsuarioRef;
}
/** GET /api/recordatorios (cada ítem) */
export interface RecordatorioItem extends Cita {
  prioridad_recordatorio: number;
  motivo: string;
  ultimo_recordatorio: UltimoRecordatorio | null;
}
export interface ConsultaRecordatorios {
  fecha?: string;
  centro_id?: string;
}
/** Body de POST /api/recordatorios */
export interface RecordatorioEntrada {
  cita_id: string;
  resultado: ResultadoRecordatorio;
  observacion?: string | null;
}
export interface Recordatorio {
  cita_id: string;
  registrado_en: string;
  usuario: UsuarioRef;
  resultado: ResultadoRecordatorio;
  observacion: string | null;
}
/** 201 de POST /api/recordatorios */
export interface RecordatorioRespuesta {
  recordatorio: Recordatorio;
  cita: Cita;
}

// ---------- §10.12 Auditoría ----------
export interface EntidadAuditoria {
  tipo: string;
  id: string;
}
export type AccionAuditoria = 'C' | 'R' | 'U' | 'D' | 'E';
/** GET /api/auditoria (cada ítem; solo jefa) */
export interface EventoAuditoria {
  id: number;
  registrado_en: string;
  momento_sistema: string;
  usuario: UsuarioRef | null;
  accion: AccionAuditoria;
  interaccion: string;
  metodo_http: string;
  ruta: string;
  http_status: number;
  resultado: 0 | 4 | 8 | 12;
  entidades: EntidadAuditoria[];
  entidades_truncadas: boolean;
}
export interface PaginaAuditoria {
  total: number;
  pagina: number;
  tamano: number;
  items: EventoAuditoria[];
}
export interface ConsultaAuditoria {
  desde?: string;
  hasta?: string;
  usuario_id?: number;
  paciente_id?: string;
  accion?: AccionAuditoria;
  pagina?: number;
  tamano?: number;
}
