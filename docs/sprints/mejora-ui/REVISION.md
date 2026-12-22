# Revisión — sprint Mejora UI (2026-12-22)

Alcance: `git diff main...HEAD`, frontend (Angular + Ionic). Sin hallazgos de seguridad ni privacidad (sin `innerHTML`, secretos ni datos clínicos; `localStorage` solo guarda `noshow.menu`).
Limitación: Agenda, Panel y Auditoría se revisaron por búsqueda de patrones, no línea a línea.

## Alto
| # | Archivo | Hallazgo | Estado |
|---|---|---|---|
| A1 | `layout/layout.component.scss` | El rail contraído de 72 px se aplicaba también bajo 768 px, donde el menú es un panel superpuesto y el botón de alternar está oculto. | corregido (fix(ui): zoom y rail móvil) |
| A2 | `src/index.html` | `maximum-scale=1.0, user-scalable=no` bloqueaba el zoom (WCAG 1.4.4). | corregido (fix(ui): zoom y rail móvil) |

## Medio
| # | Archivo | Hallazgo | Estado |
|---|---|---|---|
| M1 | `compartido/chips-estado.component.ts` | `ion-chip` de 32 px, bajo el objetivo táctil de 44 px. | corregido (fix(ui): hallazgos medios y bajos) |
| M2 | `layout/layout.component.html` (popover) | «Ver tour» no cierra el popover antes de iniciar el tour. | corregido (fix(ui): hallazgos medios y bajos) |
| M3 | `compartido/barra-filtros.component.ts` | El listener `matchMedia` nunca se quita (fuga). | corregido (fix(ui): hallazgos medios y bajos) |
| M4 | `compartido/barra-filtros.component.ts` | El modal móvil no tiene `aria-labelledby`; el tour no encuentra los controles de filtros con el modal cerrado. | corregido (fix(ui): hallazgos medios y bajos) |
| M5 | `theme/variables.scss` | `ion-button:hover` pinta fondo morado también en botones `clear` y `outline` (contraste). | corregido (fix(ui): hallazgos medios y bajos) |

## Bajo
| # | Archivo | Hallazgo | Estado |
|---|---|---|---|
| B1 | `compartido/tooltip.component.ts` | Variables inexistentes (`--app-radius`, `--app-shadow`, `--app-text`) y colores fijos. | corregido (fix(ui): hallazgos medios y bajos) |
| B2 | `layout/layout.component.scss` | `--app-fuente-titulo` no existe (es `--app-font-titulo`). | corregido (fix(ui): hallazgos medios y bajos) |
| B3 | `compartido/tooltip.directive.ts` | Sin `aria-describedby`; no se actualiza si el texto cambia con el tooltip visible. | diferido (pasa al INFORME) |
| B4 | `layout/layout.component.scss` | Las transiciones de 600 ms no respetan `prefers-reduced-motion`. | corregido (fix(ui): hallazgos medios y bajos) |
| B5 | `layout/layout.component.ts` | Íconos importados y sin uso (`chevronBack/Forward`, `menu`). | diferido (pasa al INFORME) |

## Notas
- La eliminación de `src/app/mock/*` y de `useMock` no figura en `DECISIONES.md`; conviene registrarla.
- Falta un e2e a 390 px que abra ☰ y compruebe que las etiquetas del menú son visibles.
