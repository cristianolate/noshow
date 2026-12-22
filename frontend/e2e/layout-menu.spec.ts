import { expect, test } from '@playwright/test';

import { JEFA, SECRETARIA, iniciarSesion } from './fixtures';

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

test('Auditoría: con muchas entidades el detalle no ensancha la tabla', async ({ page }) => {
  await iniciarSesion(page, JEFA, 'expandido');
  const muchas = Array.from({ length: 80 }, (_, i) => ({
    tipo: 'Cita',
    id: `CIT-${String(i).padStart(6, '0')}-LARGO`,
  }));
  await page.route('**/api/auditoria**', (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        total: 1,
        pagina: 1,
        tamano: 20,
        items: [
          {
            id: 1,
            registrado_en: '2026-12-16T15:00:00Z',
            momento_sistema: '2026-12-16T12:00:00-03:00',
            usuario: { usuario_id: 1, nombre: 'Secretaria Demo' },
            accion: 'R',
            interaccion: 'agenda',
            metodo_http: 'GET',
            ruta: '/api/agenda',
            http_status: 200,
            resultado: 0,
            entidades: muchas,
            entidades_truncadas: true,
          },
        ],
      }),
    }),
  );
  await page.goto('/auditoria');
  const tabla = page.locator('[data-testid="tabla-auditoria"]');
  await tabla.waitFor();
  const ancho = (): Promise<number> => tabla.evaluate((e) => Math.round(e.getBoundingClientRect().width));
  const antes = await ancho();
  await page.locator('[data-testid="tabla-auditoria"] summary').first().click();
  const lista = page.locator('[data-testid="lista-entidades"]').first();
  await expect(lista).toBeVisible();
  expect(Math.abs((await ancho()) - antes)).toBeLessThanOrEqual(1);
  // las demás columnas conservan un ancho legible (antes quedaban de un carácter)
  const ancho2 = await page
    .locator('[data-testid="tabla-auditoria"] tbody tr')
    .first()
    .locator('td')
    .nth(1)
    .evaluate((e) => e.getBoundingClientRect().width);
  if (page.viewportSize()!.width >= 768) expect(ancho2).toBeGreaterThan(80);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  expect(await lista.evaluate((e) => e.scrollHeight > e.clientHeight)).toBe(true);
});
