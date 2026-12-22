import { readFileSync } from 'node:fs';

import { contraste } from './contraste';

const leer = (ruta: string): string => readFileSync(`${process.cwd()}/${ruta}`, 'utf-8');
const variables = leer('src/theme/variables.scss');
const global = leer('src/global.scss');
const indexHtml = leer('src/index.html');

describe('tema (§23)', () => {
  const esperadas: [string, string][] = [
    ['--ion-color-primary', '#671e75'],
    ['--ion-color-primary-rgb', '103, 30, 117'],
    ['--ion-color-primary-shade', '#5b1a67'],
    ['--ion-color-primary-tint', '#763583'],
    ['--ion-color-secondary', '#1f66c1'],
    ['--ion-color-secondary-shade', '#1b5aaa'],
    ['--ion-color-secondary-tint', '#3575c7'],
    ['--ion-color-tertiary', '#0f766e'],
    ['--ion-color-tertiary-shade', '#0d6861'],
    ['--ion-color-tertiary-tint', '#27847d'],
    ['--app-accent', '#307fe2'],
    ['--app-primary-hover', '#823690'],
    ['--app-primary-soft', '#f1eaf6'],
    ['--ion-background-color', '#f5f5f7'],
    ['--ion-text-color', '#373737'],
  ];
  it.each(esperadas)('define %s = %s', (nombre, valor) => {
    const m = new RegExp(`${nombre}:\\s*([^;]+);`, 'i').exec(variables);
    expect(m?.[1].trim().toLowerCase()).toBe(valor);
  });

  it('no hay modo oscuro', () => {
    expect(global).not.toContain('dark.system');
    expect(indexHtml).not.toContain('light dark');
    expect(variables).not.toContain('prefers-color-scheme: dark');
  });

  it('fuentes locales, sin CDN', () => {
    expect(variables + global + indexHtml).not.toMatch(/fonts\.(googleapis|gstatic)/);
    expect(variables).toContain('@fontsource/montserrat/latin-600.css');
    expect(variables).toContain('@fontsource/inter/latin-400.css');
    expect(variables).toContain('@fontsource/inter/latin-600.css');
  });

  it('no oculta el usuario en móvil y botones sin mayúsculas', () => {
    expect(global).not.toMatch(/\.usuario\s*\{[^}]*display:\s*none/);
    expect(variables).toMatch(/--text-transform:\s*none/);
    expect(variables).toMatch(/min-height:\s*44px/);
    expect(variables).toContain(':focus-visible');
  });

  it('contraste mínimo 4,5:1 de los pares de texto', () => {
    const pares: [string, string][] = [
      ['#373737', '#f5f5f7'],
      ['#373737', '#ffffff'],
      ['#ffffff', '#671e75'],
      ['#ffffff', '#1f66c1'],
      ['#ffffff', '#0f766e'],
      ['#671e75', '#f1eaf6'],
      ['#ffffff', '#823690'],
    ];
    for (const [fg, bg] of pares) {
      expect(contraste(fg, bg), `${fg} sobre ${bg}`).toBeGreaterThanOrEqual(4.5);
    }
  });

  it('el viewport no bloquea el zoom (WCAG 1.4.4)', () => {
    expect(indexHtml).not.toMatch(/user-scalable\s*=\s*no/);
    expect(indexHtml).not.toMatch(/maximum-scale/);
  });

  it('el menú contraído (72 px) solo aplica desde 768 px; en móvil el panel conserva su ancho', () => {
    const scss = leer('src/app/layout/layout.component.scss');
    const fuera = scss.replace(/@media \(min-width: 768px\) \{[\s\S]*?\n\}\n/g, '');
    expect(fuera).not.toMatch(/ion-split-pane\.colapsado/);
  });

  it('el hover morado solo aplica a botones sólidos (contraste en clear/outline)', () => {
    expect(variables).not.toMatch(/ion-button:hover\s*\{/);
    expect(variables).toMatch(/ion-button:not\(\[fill='clear'\]\):not\(\[fill='outline'\]\)/);
  });

  it('respeta prefers-reduced-motion', () => {
    expect(global).toMatch(/prefers-reduced-motion:\s*reduce/);
  });

  it('los componentes usan solo variables de tema definidas', () => {
    for (const ruta of [
      'src/app/compartido/tooltip.component.ts',
      'src/app/compartido/kpi-card.component.ts',
      'src/app/layout/layout.component.scss',
    ]) {
      expect(leer(ruta)).not.toMatch(/--app-(fuente-titulo|radius|shadow|text)\b/);
    }
  });

  it('los chips de estado cumplen el objetivo táctil de 44 px', () => {
    expect(leer('src/app/compartido/chips-estado.component.ts')).toMatch(/min-height:\s*44px/);
  });
});
