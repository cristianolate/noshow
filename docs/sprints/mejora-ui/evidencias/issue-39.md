# Evidencia — #39 [UI-2] Tema, tipografía y estilos globales

## Cambios
- `frontend/src/theme/variables.scss`: paleta §23 (primary/secondary/tertiary con rgb/contrast/shade/tint, `--app-accent`, `--app-primary-hover`, `--app-primary-soft`, fondo y texto), fuentes locales, espaciado de 4 px, radio de 8 px, una sombra, botones sin mayúsculas, áreas táctiles de 44 px y `:focus-visible`.
- `frontend/src/global.scss`: se quita `dark.system.css` y la regla que ocultaba `.usuario` en móvil.
- `frontend/src/index.html`: `color-scheme` pasa a `light`.
- `frontend/package.json`: `@fontsource/montserrat` 5.3.1 y `@fontsource/inter` 5.3.2 (instaladas localmente, sin CDN).
- `frontend/tsconfig.spec.json`: tipos `node` para leer los SCSS en la prueba.
- Nuevos: `frontend/src/theme/tema.spec.ts`, `frontend/src/theme/contraste.ts`.

## Prueba primero
- `tema.spec.ts` falló antes (variables ausentes, `dark.system` presente, sin fuentes). Después: 124/124 pruebas de frontend pasan; `ng build` y `npm run lint` OK.

## Contraste (WCAG)
| Par | Razón |
| --- | --- |
| #373737 sobre #f5f5f7 | 10,93:1 |
| #373737 sobre #ffffff | 11,90:1 |
| #ffffff sobre #671e75 | 10,40:1 |
| #ffffff sobre #1f66c1 | 5,63:1 |
| #ffffff sobre #0f766e | 5,47:1 |
| #671e75 sobre #f1eaf6 | 8,83:1 |
| #ffffff sobre #823690 | 7,29:1 |

## Decisiones
- D95 (fuentes `@fontsource`, sin modo oscuro, accesibilidad) en `docs/DECISIONES.md`.

## Pendiente
- La regla `.usuario` de `layout.component.scss` (solo margen y tamaño) se rediseña en UI-3. Hexadecimales en componentes (`riesgo-badge`, `cupo`, `recordatorios`, `home.page.scss`) se migran en las issues de cada pantalla.

Resumen para cierre: Tema §23 con paleta, fuentes locales y sin modo oscuro; el contraste WCAG de siete pares de la paleta queda entre 5,47:1 y 11,90:1.
