import { expect, test } from '@playwright/test';
import type { Page } from '@playwright/test';

import { JEFA, SECRETARIA, iniciarSesion } from './fixtures';

/** Abre el tour desde el botón de escritorio o, en móvil, desde el popover del avatar. */
async function abrirTour(page: Page): Promise<void> {
  const escritorio = page.locator('[data-testid="ver-tour"]');
  if (await escritorio.isVisible()) {
    await escritorio.click();
    return;
  }
  await page.locator('[data-testid="avatar-usuario"]').click();
  await page.locator('[data-testid="ver-tour-movil"]').click();
}

for (const [nombre, usuario] of [
  ['secretaria', SECRETARIA],
  ['jefa', JEFA],
] as const) {
  for (const menu of ['expandido', 'colapsado'] as const) {
    test(`tour de ${nombre} completo con el menú ${menu}`, async ({ page }) => {
      await iniciarSesion(page, usuario, menu);
      await page.goto('/agenda');
      await expect(page.locator('ion-title').first()).toBeVisible();
      await abrirTour(page);

      const popover = page.locator('.driver-popover');
      const progreso = page.locator('.driver-popover-progress-text');
      await expect(popover).toBeVisible();
      const total = Number((await progreso.innerText()).split(' de ')[1]);
      expect(total).toBe(nombre === 'jefa' ? 5 : 6);

      for (let paso = 1; paso <= total; paso++) {
        await expect(progreso).toHaveText(`${paso} de ${total}`);
        // El popover siempre queda dentro de la ventana, también con el menú colapsado.
        const caja = await popover.boundingBox();
        const ventana = page.viewportSize()!;
        expect(caja!.x).toBeGreaterThanOrEqual(-1);
        expect(caja!.x + caja!.width).toBeLessThanOrEqual(ventana.width + 1);
        await page.locator('.driver-popover-next-btn').click();
      }
      await expect(popover).toBeHidden();
    });
  }
}
