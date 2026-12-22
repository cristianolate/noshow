import { expect, test } from '@playwright/test';

import { SECRETARIA, iniciarSesion } from './fixtures';

/** Ajustes de interfaz: botón del menú en la barra superior, contenido sin hueco y filtros de Agenda. */
test('el botón de colapsar está en la barra superior y el contenido llega al borde derecho en ambos estados', async ({
  page,
}) => {
  await iniciarSesion(page, SECRETARIA, 'expandido');
  await page.goto('/agenda');
  await page.locator('ion-title').first().waitFor();
  const boton = page.locator('[data-testid="alternar-menu-lateral"]');
  test.skip(!(await boton.isVisible()), 'En móvil el menú es un panel superpuesto');

  await expect(page.locator('#principal ion-header [data-testid="alternar-menu-lateral"]')).toBeVisible();
  const derecha = (): Promise<number> =>
    page.evaluate(() => Math.round(document.querySelector('#principal')!.getBoundingClientRect().right));
  const ancho = page.viewportSize()!.width;

  expect(await derecha()).toBe(ancho);
  await boton.click();
  await expect(boton).toHaveAttribute('aria-expanded', 'false');
  await expect.poll(derecha).toBe(ancho);
  await expect
    .poll(() => page.evaluate(() => Math.round(document.querySelector('ion-menu')!.getBoundingClientRect().width)))
    .toBe(72);
  await boton.click();
  await expect(boton).toHaveAttribute('aria-expanded', 'true');
  await expect.poll(derecha).toBe(ancho);
});

test('Agenda: fecha, centro y búsqueda en una fila; pestañas completas y visibles', async ({ page }) => {
  await iniciarSesion(page, SECRETARIA, 'expandido');
  await page.goto('/agenda');
  const pestanas = page.locator('ion-segment-button');
  await expect(pestanas).toHaveCount(2);
  for (const b of await pestanas.all()) {
    await expect(b).toBeInViewport();
    expect(await b.evaluate((e) => e.scrollWidth <= e.clientWidth + 1)).toBe(true);
  }
  const ancho = page.viewportSize()!.width;
  if (ancho >= 1200) {
    const top = async (s: string): Promise<number> => Math.round((await page.locator(s).first().boundingBox())!.y);
    const y = await top('[data-testid="selector-fecha"]');
    expect(await top('[data-testid="selector-centro"]')).toBe(y);
    expect(Math.abs((await top('[data-testid="buscador"]')) - y)).toBeLessThanOrEqual(12);
  }
});
