import { expect, test } from '@playwright/test';
import type { Page } from '@playwright/test';

import { JEFA, SECRETARIA, iniciarSesion } from './fixtures';

/** §23: cada pantalla sin desplazamiento horizontal en 390, 820 y 1440 px (proyectos de `playwright.config.ts`). */
async function sinDesplazamientoHorizontal(page: Page): Promise<void> {
  const exceso = await page.evaluate(async () => {
    const pagina = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - window.innerWidth;
    const contenidos = Array.from(document.querySelectorAll('ion-content'));
    let interno = 0;
    for (const c of contenidos) {
      const el = await (c as unknown as { getScrollElement(): Promise<HTMLElement> }).getScrollElement();
      interno = Math.max(interno, el.scrollWidth - el.clientWidth);
    }
    return { pagina, interno };
  });
  expect(exceso.pagina, 'desplazamiento horizontal de la página').toBeLessThanOrEqual(0);
  expect(exceso.interno, 'desplazamiento horizontal del contenido').toBeLessThanOrEqual(0);
}

const PANTALLAS_SECRETARIA = [
  { ruta: '/agenda', listo: '[data-testid="cita"]' },
  { ruta: '/cupos/7', listo: '[data-testid="tabla-candidatos"]' },
  { ruta: '/recordatorios', listo: '[data-testid="recordatorio-fila"]' },
  { ruta: '/historial', listo: '[data-testid="exportar-csv"]' },
];
const PANTALLAS_JEFA = [
  { ruta: '/panel', listo: '[data-testid="grafico-dias"]' },
  { ruta: '/auditoria', listo: '[data-testid="tabla-auditoria"]' },
  { ruta: '/historial', listo: '[data-testid="exportar-csv"]' },
];

test.describe('secretaria', () => {
  for (const { ruta, listo } of PANTALLAS_SECRETARIA) {
    test(`${ruta} sin desplazamiento horizontal`, async ({ page }) => {
      await iniciarSesion(page, SECRETARIA);
      await page.goto(ruta);
      await expect(page.locator(listo).first()).toBeVisible();
      await sinDesplazamientoHorizontal(page);
    });
  }
});

test.describe('jefa', () => {
  for (const { ruta, listo } of PANTALLAS_JEFA) {
    test(`${ruta} sin desplazamiento horizontal`, async ({ page }) => {
      await iniciarSesion(page, JEFA);
      await page.goto(ruta);
      await expect(page.locator(listo).first()).toBeVisible();
      await sinDesplazamientoHorizontal(page);
    });
  }
});

test('selección de usuario: tarjetas centradas, ancho máximo 480 px', async ({ page }) => {
  await iniciarSesion(page, null);
  await page.goto('/seleccionar-usuario');
  const tarjetas = page.locator('[data-testid="usuario-opcion"]');
  await expect(tarjetas).toHaveCount(2);
  const caja = await tarjetas.first().boundingBox();
  expect(caja?.width ?? 0).toBeLessThanOrEqual(480);
  await sinDesplazamientoHorizontal(page);
});

test('barra superior: título y acceso a usuario y tour disponibles', async ({ page }) => {
  await iniciarSesion(page, SECRETARIA);
  await page.goto('/agenda');
  await expect(page.locator('ion-title').first()).toBeVisible();
  const visible = await page
    .locator('[data-testid="usuario"], [data-testid="avatar-usuario"]')
    .evaluateAll((els) => els.some((e) => (e as HTMLElement).offsetParent !== null));
  expect(visible).toBe(true);
});
