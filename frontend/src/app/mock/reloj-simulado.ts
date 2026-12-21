/**
 * Simulador de desarrollo; no es la implementación oficial de las reglas (ver S2).
 *
 * Reloj simulado (spec §9, D26): `ahora = ahora_real + offset`. Avanza en tiempo real desde el
 * instante fijado y guarda el offset en `localStorage`. «Reiniciar» vuelve a RELOJ_INICIAL.
 */

export const RELOJ_INICIAL_ISO = '2026-12-16T12:00:00-03:00';
export const ZONA_HORARIA = 'America/Santiago';
const CLAVE_OFFSET = 'noshow.reloj.offset_ms';

interface AlmacenClaveValor {
  getItem(clave: string): string | null;
  setItem(clave: string, valor: string): void;
  removeItem(clave: string): void;
}

const formateador = new Intl.DateTimeFormat('en-CA', {
  timeZone: ZONA_HORARIA,
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit',
  hourCycle: 'h23',
});

function partes(ms: number): Record<string, string> {
  const r: Record<string, string> = {};
  for (const p of formateador.formatToParts(new Date(ms))) {
    r[p.type] = p.value;
  }
  return r;
}

/** Fecha local (America/Santiago) YYYY-MM-DD de un instante. */
export function fechaLocal(ms: number): string {
  const p = partes(ms);
  return `${p['year']}-${p['month']}-${p['day']}`;
}

/** Hora local HH:MM de un instante. */
export function horaLocal(ms: number): string {
  const p = partes(ms);
  return `${p['hour']}:${p['minute']}`;
}

/** ISO 8601 con el offset de Santiago (p. ej. `-03:00`), sin milisegundos. */
export function aIsoSantiago(ms: number): string {
  const p = partes(ms);
  const comoUtc = Date.UTC(+p['year'], +p['month'] - 1, +p['day'], +p['hour'], +p['minute'], +p['second']);
  const offsetMin = Math.round((comoUtc - Math.floor(ms / 1000) * 1000) / 60000);
  const signo = offsetMin < 0 ? '-' : '+';
  const abs = Math.abs(offsetMin);
  const hh = String(Math.floor(abs / 60)).padStart(2, '0');
  const mm = String(abs % 60).padStart(2, '0');
  return `${p['year']}-${p['month']}-${p['day']}T${p['hour']}:${p['minute']}:${p['second']}${signo}${hh}:${mm}`;
}

export class RelojSimulado {
  private offsetMs: number;

  constructor(
    private readonly almacen: AlmacenClaveValor | null = null,
    private readonly ahoraReal: () => number = () => Date.now(),
  ) {
    const guardado = this.almacen?.getItem(CLAVE_OFFSET);
    const n = guardado === null || guardado === undefined ? NaN : Number(guardado);
    this.offsetMs = Number.isFinite(n) ? n : Date.parse(RELOJ_INICIAL_ISO) - this.ahoraReal();
    if (!Number.isFinite(n)) {
      this.persistir();
    }
  }

  /** Instante simulado en milisegundos desde epoch. */
  ahoraMs(): number {
    return this.ahoraReal() + this.offsetMs;
  }

  /** Fija el reloj; devuelve false si `iso` no es una fecha válida. */
  fijar(iso: string): boolean {
    const ms = Date.parse(iso);
    if (Number.isNaN(ms)) {
      return false;
    }
    this.offsetMs = ms - this.ahoraReal();
    this.persistir();
    return true;
  }

  reiniciar(): void {
    this.offsetMs = Date.parse(RELOJ_INICIAL_ISO) - this.ahoraReal();
    this.persistir();
  }

  private persistir(): void {
    this.almacen?.setItem(CLAVE_OFFSET, String(this.offsetMs));
  }
}
