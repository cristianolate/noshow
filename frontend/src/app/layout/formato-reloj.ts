import type { ModoReloj } from '../core/modelos';

const ZONA = 'America/Santiago';
const DIAS = ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb'];

/** «Mié 16-12-2026 12:00 (simulado)»: hora de Santiago, independiente de la zona del navegador. */
export function formatearReloj(ahora: string, modo: ModoReloj = 'simulado'): string {
  const partes = new Intl.DateTimeFormat('en-GB', {
    timeZone: ZONA,
    weekday: 'short',
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  }).formatToParts(new Date(ahora));
  const p = (t: string) => partes.find((x) => x.type === t)?.value ?? '';
  const dia = DIAS[['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(p('weekday'))];
  const txt = `${dia} ${p('day')}-${p('month')}-${p('year')} ${p('hour')}:${p('minute')}`;
  return modo === 'simulado' ? `${txt} (simulado)` : txt;
}
