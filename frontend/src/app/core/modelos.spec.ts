import { describe, expect, it } from 'vitest';

import type { ErrorApi, KpisPanel, TransicionRespuesta } from './modelos';

describe('contratos modelos.ts (§10)', () => {
  it('acepta el error de ejemplo de §10.1', () => {
    const e: ErrorApi = {
      error: {
        codigo: 'TRANSICION_INVALIDA',
        mensaje: "No se puede pasar de 'atendida' a 'no_asistio'.",
        detalle: { estado_actual: 'atendida', permitidos: [] },
      },
    };
    expect(e.error.codigo).toBe('TRANSICION_INVALIDA');
  });

  it('cancelaciones_sin_registro es un KPI obligatorio (D55)', () => {
    const k: KpisPanel = {
      citas_programadas: 150,
      citas_recuperadas: 4,
      atendidas: 60,
      cancelaciones: 12,
      cancelaciones_con_cupo: 7,
      cancelaciones_tardias: 5,
      cancelaciones_sin_registro: 3,
      no_asistio: 14,
      cupos_liberados: 7,
      cupos_recuperados: 4,
      cupos_perdidos: 2,
      cupos_en_curso: 1,
      tasa_recuperacion: 0.571,
      horas_perdidas: 21,
      minutos_perdidos: 630,
      tasa_perdida: 0.14,
    };
    expect(k.cancelaciones_sin_registro).toBe(3);
  });

  it('transición sin liberar cupo (§10.5)', () => {
    const t: TransicionRespuesta = {
      cita: null as never,
      cupo_liberado: false,
      cupo: null,
      motivo_no_liberado: 'MENOS_DE_60_MIN',
    };
    expect(t.cupo).toBeNull();
  });
});
