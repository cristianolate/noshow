import { registerLocaleData } from '@angular/common';
import localeEsCl from '@angular/common/locales/es-CL';

export const LOCALE_APP = 'es-CL';

/** Registra el locale es-CL (formatos de fecha y número de Chile). */
export function registrarLocale(): void {
  registerLocaleData(localeEsCl, LOCALE_APP);
}
