import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import type { Observable } from 'rxjs';

import { environment } from '../../environments/environment';

import type {
  Agenda,
  CandidatosRespuesta,
  Catalogos,
  Cita,
  ConsultaAgenda,
  ConsultaAuditoria,
  ConsultaCandidatos,
  ConsultaCupos,
  ConsultaOfertas,
  ConsultaPanel,
  ConsultaRecordatorios,
  Cupo,
  CupoDetalle,
  HistorialEstadoCita,
  OfrecerEntrada,
  OfrecerRespuesta,
  PaginaAuditoria,
  PaginaOfertas,
  PanelResumen,
  RecordatorioEntrada,
  RecordatorioItem,
  RecordatorioRespuesta,
  Reloj,
  RelojEntrada,
  ResponderOfertaEntrada,
  ResponderOfertaRespuesta,
  RiesgoPaciente,
  Salud,
  SerieDiariaItem,
  TransicionEntrada,
  TransicionRespuesta,
  Usuario,
} from './modelos';

type Consulta = object;

function params(consulta?: Consulta): HttpParams {
  let p = new HttpParams();
  for (const [k, v] of Object.entries(consulta ?? {})) {
    if (v !== undefined && v !== null && v !== '') p = p.set(k, String(v));
  }
  return p;
}

/** Un método por endpoint de la API (§10). Base: `environment.apiBaseUrl`. */
@Injectable({ providedIn: 'root' })
export class ApiService {
  private readonly http = inject(HttpClient);
  private readonly base = environment.apiBaseUrl;

  // §10.3 Sistema, usuarios, catálogos
  salud(): Observable<Salud> {
    return this.http.get<Salud>(`${this.base}/salud`);
  }
  listarUsuarios(): Observable<Usuario[]> {
    return this.http.get<Usuario[]>(`${this.base}/usuarios`);
  }
  obtenerReloj(): Observable<Reloj> {
    return this.http.get<Reloj>(`${this.base}/sistema/reloj`);
  }
  fijarReloj(entrada: RelojEntrada): Observable<Reloj> {
    return this.http.put<Reloj>(`${this.base}/sistema/reloj`, entrada);
  }
  reiniciarReloj(): Observable<Reloj> {
    return this.http.post<Reloj>(`${this.base}/sistema/reloj/reiniciar`, {});
  }
  obtenerCatalogos(): Observable<Catalogos> {
    return this.http.get<Catalogos>(`${this.base}/catalogos`);
  }

  // §10.4 Agenda
  obtenerAgenda(consulta?: ConsultaAgenda): Observable<Agenda> {
    return this.http.get<Agenda>(`${this.base}/agenda`, { params: params(consulta) });
  }

  // §10.5 Citas
  obtenerCita(citaId: string): Observable<Cita> {
    return this.http.get<Cita>(`${this.base}/citas/${encodeURIComponent(citaId)}`);
  }
  historialCita(citaId: string): Observable<HistorialEstadoCita[]> {
    return this.http.get<HistorialEstadoCita[]>(`${this.base}/citas/${encodeURIComponent(citaId)}/historial`);
  }
  transicionarCita(citaId: string, entrada: TransicionEntrada): Observable<TransicionRespuesta> {
    return this.http.post<TransicionRespuesta>(
      `${this.base}/citas/${encodeURIComponent(citaId)}/transiciones`,
      entrada,
    );
  }

  // §10.6 Cupos y §10.7 Candidatos
  listarCupos(consulta?: ConsultaCupos): Observable<Cupo[]> {
    return this.http.get<Cupo[]>(`${this.base}/cupos`, { params: params(consulta) });
  }
  obtenerCupo(cupoId: number): Observable<CupoDetalle> {
    return this.http.get<CupoDetalle>(`${this.base}/cupos/${cupoId}`);
  }
  obtenerCandidatos(cupoId: number, consulta?: ConsultaCandidatos): Observable<CandidatosRespuesta> {
    return this.http.get<CandidatosRespuesta>(`${this.base}/cupos/${cupoId}/candidatos`, { params: params(consulta) });
  }

  // §10.8 Ofrecer y §10.9 Responder
  ofrecerCupo(cupoId: number, entrada: OfrecerEntrada = {}): Observable<OfrecerRespuesta> {
    return this.http.post<OfrecerRespuesta>(`${this.base}/cupos/${cupoId}/ofertas`, entrada);
  }
  responderOferta(ofertaId: number, entrada: ResponderOfertaEntrada): Observable<ResponderOfertaRespuesta> {
    return this.http.post<ResponderOfertaRespuesta>(`${this.base}/ofertas/${ofertaId}/respuesta`, entrada);
  }

  // §10.10 Historial de ofertas
  listarOfertas(consulta?: ConsultaOfertas): Observable<PaginaOfertas> {
    return this.http.get<PaginaOfertas>(`${this.base}/ofertas`, { params: params(consulta) });
  }
  /** CSV UTF-8 con BOM; se entrega como texto sin convertir. */
  exportarOfertasCsv(consulta?: Omit<ConsultaOfertas, 'pagina' | 'tamano'>): Observable<string> {
    return this.http.get(`${this.base}/ofertas/export.csv`, { params: params(consulta), responseType: 'text' });
  }

  // §10.11 Panel, riesgo y recordatorios
  obtenerPanelResumen(consulta?: ConsultaPanel): Observable<PanelResumen> {
    return this.http.get<PanelResumen>(`${this.base}/panel/resumen`, { params: params(consulta) });
  }
  obtenerPanelSerieDiaria(consulta?: ConsultaPanel): Observable<SerieDiariaItem[]> {
    return this.http.get<SerieDiariaItem[]>(`${this.base}/panel/serie-diaria`, { params: params(consulta) });
  }
  obtenerRiesgoPaciente(pacienteId: string, fechaReferencia?: string): Observable<RiesgoPaciente> {
    return this.http.get<RiesgoPaciente>(`${this.base}/pacientes/${encodeURIComponent(pacienteId)}/riesgo`, {
      params: params({ fecha_referencia: fechaReferencia }),
    });
  }
  listarRecordatorios(consulta?: ConsultaRecordatorios): Observable<RecordatorioItem[]> {
    return this.http.get<RecordatorioItem[]>(`${this.base}/recordatorios`, { params: params(consulta) });
  }
  registrarRecordatorio(entrada: RecordatorioEntrada): Observable<RecordatorioRespuesta> {
    return this.http.post<RecordatorioRespuesta>(`${this.base}/recordatorios`, entrada);
  }

  // §10.12 Auditoría
  listarAuditoria(consulta?: ConsultaAuditoria): Observable<PaginaAuditoria> {
    return this.http.get<PaginaAuditoria>(`${this.base}/auditoria`, { params: params(consulta) });
  }
}
