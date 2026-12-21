# Issue #18 — Accesibilidad, responsive y presupuesto de build

## Qué se hizo
- `index.html`: `lang="es-CL"` y título «noshow» (antes `en` / «Ionic App»).
- Botones de ícono con etiqueta accesible: menú (`aria-label="Abrir menú"`) y cambiar hora (`aria-label` en el botón; ícono `aria-hidden`).
- `global.scss`: tablas y grillas con `overflow-x: auto` (usable a 768 px); en < 768 px se oculta el texto de usuario de la barra (el menú lateral pasa a colapsable, split-pane de Ionic en 768 px).
- Revisión de textos: sin textos en inglés visibles (fechas con `formato-fecha.ts` dd-mm-aaaa, locale es-CL).

## Archivos
`frontend/src/index.html`, `frontend/src/global.scss`, `frontend/src/app/layout/layout.component.html`, `frontend/src/app/layout/reloj-sistema.component.ts`.

## Pruebas
- `python scripts/tareas.py build-front`: producción OK, sin warnings de presupuesto (inicial 1,36 MB bruto < 2 MB).
- `test-front`: 16 archivos, 116 pruebas, todas verdes.
- Revisión manual por lectura de código: botones con texto visible tienen nombre accesible; el único botón de solo ícono ya está etiquetado. No se verificó contraste ni 768 px en navegador real (pendiente de verificación visual en `/verificar`).

## Decisiones
D50: `lang="es-CL"` en el documento y tablas con scroll horizontal en vez de rediseño para tablet.

Resumen para cierre: Accesibilidad básica (`lang` es-CL, `aria-label` y tablas con scroll) y build sin warnings. La revisión en navegador a 768 px queda pendiente de verificar.
