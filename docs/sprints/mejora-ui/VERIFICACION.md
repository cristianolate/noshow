# Verificación — Sprint «Mejora UI» (rama mejora-ui)

Fecha: 2026-12-22. Solo frontend; no se modificó código. `NOSHOW_API_PORT=8001`.

| Verificación | Comando | Resultado | Evidencia |
|---|---|---|---|
| Lint (eslint + typecheck e2e + prettier) | `npm run lint` | Pasa, 0 errores | "All files pass linting"; Prettier OK |
| Build | `npx ng build` | Pasa; sin warnings de presupuesto; inicial 1.22 MB raw / 236 kB transfer | salida del build |
| Pruebas unitarias | `npx ng test --watch=false` (Vitest 4.1.12) | 150 pasadas / 0 falladas, 19 archivos | solo avisos jsdom de canvas (ruido de ng2-charts) |
| E2E | `npx playwright test` | 39 pasadas / 0 falladas (390, 820, 1440 px) | responsive + tour |
| Evidencias #38–#45 | `ls docs/sprints/mejora-ui/evidencias` | 8/8 existen (issue-38.md a issue-45.md), no vacías | carpeta evidencias |
| Decisiones D95–D104 | grep en docs/DECISIONES.md | 10/10 presentes | DECISIONES.md |
| Cobertura / p95 | no aplica (sprint solo frontend; backend no ejecutado) | no verificable | — |

Totales: unitarias 150/150, E2E 39/39.

## Criterios spec §23

| Criterio | Estado | Evidencia |
|---|---|---|
| Menú colapsa/expande y persiste al recargar | Cumple (unitaria) | layout.spec: alterna, persiste `noshow.menu`, recuerda al recargar, falla de localStorage. E2E de persistencia tras recarga NO existe |
| Menú usable por teclado con foco visible | Parcial | CSS `:focus-visible` en layout.component.scss; sin prueba E2E de teclado |
| Título y acceso a usuario/reloj/tour en 3 anchos | Cumple | e2e responsive "barra superior" x3 anchos |
| Selección de usuario: tarjetas centradas, máx. 480 px | Cumple | e2e x3 anchos |
| Sin scroll horizontal en cada pantalla y ancho | Cumple | e2e responsive (agenda, cupo, recordatorios, historial, panel, auditoría) |
| Tour completo en ambos roles, menú expandido/colapsado | Cumple | e2e tour 12/12 |
| Agenda: 3 KPIs, conteos en chips, placeholder «Buscar por código de paciente» | Cumple (unitaria) | agenda.spec / agenda.page.ts |
| Agenda: filtros en una fila ≥ 992 px | No verificable automáticamente | sin prueba de layout; requiere revisión visual |
| Agenda: ≥ 4 citas visibles en 1366×768 | No verificable | no hay prueba E2E a 1366×768 (el PLAN la exigía) |
| Agenda móvil: acciones bajo los datos | No verificable | sin captura/prueba específica |
| Cupo: una acción primaria, candidatos en tarjetas en móvil, botones apilados < 768 px | No verificable / unitaria parcial | cupo.spec según PLAN; sin prueba visual |
| Recordatorios: «Confirmó» principal | Cumple según D98 y evidencia #43; sin E2E | issue-43.md |
| Historial: barra-filtros, exportar junto al total, paginación no cortada | No verificable visualmente | evidencia #43 |
| Panel: grilla alineada, paleta del tema, 2 por fila ≥ 1200 px | No verificable visualmente | D100, evidencia #44 |
| Auditoría: nombre de usuario, fecha dd-mm-aaaa hh:mm, «N entidades» desplegable | Cumple (unitaria) | auditoria.spec (8 coincidencias) |
| Contrato modelos.ts vs OpenAPI | No verificado (backend fuera del alcance pedido) | PLAN lo exige vía `tareas.py test` |

## Fallas / brechas
Ninguna falla de ejecución. Brechas de cobertura respecto al PLAN §UI-8:
1. Falta E2E de persistencia del menú tras recarga y de navegación por teclado (solo unitaria y CSS).
2. Falta prueba de ≥ 4 citas visibles en 1366×768 (issue probable: #45).
3. Criterios visuales (filas, grillas, apilado móvil) sin verificación automática; requieren recorrido manual en 390/820/1440 px.
4. Backend/contrato no ejecutados; el sprint no se marca como completamente verificado en esos puntos.
