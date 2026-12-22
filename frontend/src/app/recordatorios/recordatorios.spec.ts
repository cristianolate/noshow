import { TestBed } from '@angular/core/testing';
import { of } from 'rxjs';

import { ApiService } from '../core/api.service';
import type { Cita, RecordatorioItem } from '../core/modelos';

import { LEYENDA_ORDEN, RecordatoriosPage, textoUltimo } from './recordatorios.page';

function item(id: string, prioridad: number, enRiesgo: boolean): RecordatorioItem {
  return {
    cita_id: id,
    fecha_hora: '2026-12-17T13:00:00Z',
    paciente: { paciente_id: 'PAC-' + id, tipo_identificador: null },
    especialidad: { codigo: '101', glosa: 'Medicina interna' },
    riesgo_inasistencia: { en_riesgo: enRiesgo, inasistencias_90d: enRiesgo ? 2 : 0, fechas: [] },
    estado: 'agendada',
    prioridad_recordatorio: prioridad,
    motivo: enRiesgo ? 'Riesgo de inasistencia: 2 inasistencias en 90 días' : 'Sin inasistencias recientes',
    ultimo_recordatorio: null,
  } as unknown as RecordatorioItem;
}

describe('RecordatoriosPage', () => {
  it('muestra el orden recibido (CIT-0054 primero) y la leyenda sin mensajes reales', () => {
    const listarRecordatorios = vi.fn().mockReturnValue(of([item('CIT-0054', 1, true), item('CIT-0001', 2, false)]));
    TestBed.configureTestingModule({ providers: [{ provide: ApiService, useValue: { listarRecordatorios } }] });
    const f = TestBed.createComponent(RecordatoriosPage);
    f.detectChanges();
    const el = f.nativeElement as HTMLElement;
    const filas = Array.from(el.querySelectorAll('[data-testid="recordatorio-fila"]'));
    expect(filas.map((x) => x.getAttribute('data-cita'))).toEqual(['CIT-0054', 'CIT-0001']);
    expect(filas[0].querySelector('[data-testid="prioridad"]')?.textContent?.trim()).toBe('1');
    expect(el.querySelector('[data-testid="leyenda-orden"]')?.textContent).toContain('No se envían mensajes reales.');
    expect(LEYENDA_ORDEN.endsWith('No se envían mensajes reales.')).toBe(true);
  });

  it('cada fila muestra hora, paciente, especialidad, motivo y último intento; «Confirmó» es la primaria', () => {
    const listarRecordatorios = vi.fn().mockReturnValue(of([item('CIT-0054', 1, true)]));
    TestBed.configureTestingModule({ providers: [{ provide: ApiService, useValue: { listarRecordatorios } }] });
    const f = TestBed.createComponent(RecordatoriosPage);
    f.detectChanges();
    const fila = (f.nativeElement as HTMLElement).querySelector('[data-testid="recordatorio-fila"]') as HTMLElement;
    expect(fila.textContent).toContain('PAC-CIT-0054');
    expect(fila.textContent).toContain('Medicina interna');
    expect(fila.querySelector('[data-testid="hora"]')?.textContent?.trim()).toMatch(/\d{2}:\d{2}/);
    expect(fila.querySelector('[data-testid="motivo"]')?.textContent).toContain('Riesgo de inasistencia');
    expect(fila.querySelector('[data-testid="ultimo-intento"]')?.textContent).toContain('Sin intentos');
    expect(fila.querySelector('[data-testid="btn-confirmo"]')?.getAttribute('fill')).not.toBe('outline');
    expect(fila.querySelector('[data-testid="btn-confirmo"]')?.textContent).toContain('Confirmó');
    expect(fila.querySelector('[data-testid="btn-no-contesto"]')?.getAttribute('fill')).toBe('outline');
    expect(fila.querySelector('[data-testid="btn-mensaje"]')?.getAttribute('fill')).toBe('outline');
  });

  it('«Confirmó» registra y saca la cita de la lista', () => {
    const listarRecordatorios = vi.fn().mockReturnValue(of([item('CIT-0054', 1, true), item('CIT-0001', 2, false)]));
    const registrarRecordatorio = vi
      .fn()
      .mockReturnValue(of({ recordatorio: {}, cita: { cita_id: 'CIT-0054', estado: 'confirmada' } as Cita }));
    TestBed.configureTestingModule({
      providers: [{ provide: ApiService, useValue: { listarRecordatorios, registrarRecordatorio } }],
    });
    const f = TestBed.createComponent(RecordatoriosPage);
    f.detectChanges();
    const el = f.nativeElement as HTMLElement;
    (el.querySelector('[data-testid="btn-confirmo"]') as HTMLElement).click();
    f.detectChanges();
    expect(registrarRecordatorio).toHaveBeenCalledWith({ cita_id: 'CIT-0054', resultado: 'confirma' });
    expect(
      Array.from(el.querySelectorAll('[data-testid="recordatorio-fila"]')).map((x) => x.getAttribute('data-cita')),
    ).toEqual(['CIT-0001']);
  });

  it('«No contestó» deja la cita y actualiza el último intento', () => {
    const listarRecordatorios = vi.fn().mockReturnValue(of([item('CIT-0054', 1, true)]));
    const registrarRecordatorio = vi.fn().mockReturnValue(
      of({
        recordatorio: {
          cita_id: 'CIT-0054',
          registrado_en: '2026-12-16T12:00:00Z',
          usuario: { usuario_id: 1, nombre: 'Ana' },
          resultado: 'no_contesta',
          observacion: null,
        },
        cita: { cita_id: 'CIT-0054', estado: 'agendada' } as Cita,
      }),
    );
    TestBed.configureTestingModule({
      providers: [{ provide: ApiService, useValue: { listarRecordatorios, registrarRecordatorio } }],
    });
    const f = TestBed.createComponent(RecordatoriosPage);
    f.detectChanges();
    const el = f.nativeElement as HTMLElement;
    (el.querySelector('[data-testid="btn-no-contesto"]') as HTMLElement).click();
    f.detectChanges();
    expect(el.querySelectorAll('[data-testid="recordatorio-fila"]').length).toBe(1);
    expect(el.querySelector('[data-testid="ultimo-intento"]')?.textContent).toContain('No contestó');
  });

  it('textoUltimo sin intentos', () => {
    expect(textoUltimo(null)).toBe('Sin intentos');
  });
});
