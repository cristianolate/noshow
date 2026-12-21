/** 'AAAA-MM-DD' (o ISO con hora) -> 'dd-mm-aaaa', sin pasar por zonas horarias. */
export function fechaCl(iso: string): string {
  const [a, m, d] = iso.slice(0, 10).split('-');
  return `${d}-${m}-${a}`;
}

/** Instante ISO -> 'dd-mm-aaaa HH:mm' en America/Santiago. */
export function fechaHoraCl(iso: string): string {
  const p = new Intl.DateTimeFormat('es-CL', {
    timeZone: 'America/Santiago',
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hourCycle: 'h23',
  }).formatToParts(new Date(iso));
  const g = (t: string) => p.find((x) => x.type === t)?.value ?? '';
  return `${g('day')}-${g('month')}-${g('year')} ${g('hour')}:${g('minute')}`;
}
