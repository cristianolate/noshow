# Informe del Sprint «Mejora UI» — rediseño de la interfaz

Fecha: 2026-12-22 · Rama: `mejora-ui` · Spec: `docs/spec/23-rediseno-ui.md` · Fuentes: `PLAN.md`, `REVISION.md`, `VERIFICACION.md`, `issues.json`, `evidencias/`, `docs/DECISIONES.md`, `docs/proceso/CORRECCIONES.md`, `docs/proceso/BITACORA.md` y `git log main..HEAD`.

## Resumen

- Rediseño solo de frontend (Angular + Ionic): tema §23 con paleta y fuentes locales, menú lateral colapsable, componentes compartidos y rediseño de Agenda, Cupo, Recordatorios, Historial, Panel, Auditoría y Selección de usuario. Sin cambios de API, BD ni reglas R1–R7.
- 8 issues (#38–#45) terminados, con 14 commits en la rama y una evidencia por issue en `evidencias/`. Decisiones nuevas D95–D104 (10) en `docs/DECISIONES.md`.
- Revisión: 12 hallazgos (2 altos, 5 medios, 5 bajos). 10 corregidos; 2 diferidos (B3 y B5).
- Verificación: lint, build, pruebas unitarias (150/150) y E2E (39/39) en verde. Backend y contrato `modelos.ts`↔OpenAPI no ejecutados.
- Criterios §23 verificados solo en parte: 8 cumplen (4 de ellos sin prueba E2E), 1 parcial, 6 no verificables automáticamente, 1 no verificado. Pendiente: recorrido en navegador real.

## Issues

| Clave | # | Título | Estado | Evidencia |
|---|---|---|---|---|
| UI-1 | 38 | Corregir usuario en Auditoría | Terminado (`16f79c2`) | `evidencias/issue-38.md` |
| UI-2 | 39 | Tema, tipografía y estilos globales | Terminado (`2e4d80c`, `15de634`) | `evidencias/issue-39.md` |
| UI-3 | 40 | Layout, menú colapsable y barra superior | Terminado (`0b446fd`, `3ca03ae`) | `evidencias/issue-40.md` |
| UI-4 | 41 | Componentes compartidos | Terminado (`4b3aeca`) | `evidencias/issue-41.md` |
| UI-5 | 42 | Agenda y Cupo | Terminado (`727bf29`) | `evidencias/issue-42.md` |
| UI-6 | 43 | Recordatorios e Historial | Terminado (`af0692c`) | `evidencias/issue-43.md` |
| UI-7 | 44 | Panel, Auditoría y Selección de usuario | Terminado (`c8fcd77`) | `evidencias/issue-44.md` |
| UI-8 | 45 | Pruebas responsive, tour y actualización de §11 | Terminado (`02706da`, `0b00d1f`) | `evidencias/issue-45.md` |

Nota: `15de634` lleva `Refs #39` y contiene también el menú colapsable y los tooltips, que el PLAN asignaba a UI-3. Es un tema de trazabilidad, no de funcionalidad. Estado de cierre de los issues en GitHub: pendiente de verificar.

## Decisiones tomadas

- **D95** (UI-2): fuentes locales `@fontsource` (Montserrat 600, Inter 400/600), sin modo oscuro, foco visible y botones de 44 px.
- **D96** (UI-5): Agenda y Cupo sin `ion-list`; filas propias y tarjetas móviles por CSS.
- **D97** (UI-4): `barra-filtros` proyecta el mismo contenido en fila (≥ 768 px) o en `ion-modal` («Filtros (n)»).
- **D98** (UI-6): «Confirmó» como única acción primaria en Recordatorios; «Exportar CSV» junto al total en Historial.
- **D99** (UI-3): preferencia de menú en `noshow.menu`; colapsado por defecto entre 768 y 991 px.
- **D100** (UI-7): gráficos con la paleta del tema; dos por fila desde 1.200 px; tarjetas de selección de usuario.
- **D101** (UI-8): §11.3 pasa a soporte responsive desde 360 px (`docs/spec/11-frontend-angular-ionic.md`).
- **D102** (UI-8): §11.4 sin tarjetas de estado; conteos en los chips y 3 indicadores.
- **D103** (UI-8): E2E con Playwright y API mockeada, en 390, 820 y 1440 px.
- **D104** (revisión): retiro de `src/app/mock/*` y `useMock`; modal de filtros en móvil no resaltado en el tour (aceptado); hover morado solo en botones sólidos; `prefers-reduced-motion`.

No consta en la documentación del sprint una decisión D94 en `docs/DECISIONES.md`. `docs/sprints/ESTADO.md` la menciona como puerto configurable (PR #37 abierto). Pendiente de verificar.

## Hallazgos de revisión

Fuente: `docs/sprints/mejora-ui/REVISION.md`. Revisión por patrones en Agenda, Panel y Auditoría, no línea a línea.

**Corregidos (10):**
- Altos: A1 (rail de 72 px también bajo 768 px) y A2 (`maximum-scale=1.0, user-scalable=no` bloqueaba el zoom, WCAG 1.4.4). Commit `3ca03ae`.
- Medios: M1 (chips de 32 px bajo 44 px), M2 («Ver tour» no cerraba el popover), M3 (listener `matchMedia` sin liberar), M4 (modal sin `aria-labelledby`), M5 (hover morado en botones `clear` y `outline`). Commit `0b00d1f`.
- Bajos: B1 (variables CSS inexistentes en el tooltip), B2 (`--app-fuente-titulo` inexistente), B4 (transiciones sin `prefers-reduced-motion`). Commit `0b00d1f`.

**Diferidos (2):**
- B3: `aria-describedby` ausente en el tooltip directive.
- B5: íconos importados sin uso en `layout.component.ts`.

Observaciones:
- La bitácora registra que el usuario pidió «corrige los medios y los bajos que propones». B3 y B5 siguen diferidos en `REVISION.md` sin motivo escrito. Pendiente de verificar con el usuario.
- M4 figura como corregido, pero D104 (2) acepta que el tour no resalte los controles de filtros en móvil con el modal cerrado. Pendiente de confirmar.
- La revisión señaló que el retiro de `mock` no estaba en `DECISIONES.md`. Quedó registrado en D104 (1).
- REVISION señala que falta un E2E a 390 px que abra ☰ y compruebe las etiquetas del menú. No consta que se haya agregado. Pendiente de verificar.

## Resultados de verificación

Fuente: `docs/sprints/mejora-ui/VERIFICACION.md` (2026-12-22). Solo frontend; no se modificó código.

| Verificación | Resultado |
|---|---|
| Lint (`npm run lint`: eslint, typecheck e2e, prettier) | Pasa, 0 errores |
| Build (`npx ng build`) | Pasa, sin warnings de presupuesto; inicial 1,22 MB raw / 236 kB transfer |
| Pruebas unitarias (Vitest 4.1.12) | 150 pasadas / 0 falladas, 19 archivos |
| E2E (Playwright, 390, 820 y 1440 px) | 39 pasadas / 0 falladas |
| Evidencias #38–#45 | 8/8 presentes y no vacías |
| Decisiones D95–D104 | 10/10 en `DECISIONES.md` |
| Backend y contrato `modelos.ts`↔OpenAPI | No ejecutados (fuera del alcance pedido) |
| Cobertura y p95 | No aplica en este sprint |

Las cifras de cada evidencia son parciales (por ejemplo, #45 registra 143 unitarias); las finales son las de `VERIFICACION.md`.

Criterios §23 (16 criterios en `VERIFICACION.md`):
- Cumple: 8. De ellos, 4 solo con prueba unitaria o por decisión (menú persistente, auditoría, recordatorios, agenda KPIs); los 4 restantes tienen E2E.
- Parcial: 1 (navegación por teclado, sin prueba E2E).
- No verificable automáticamente: 6 (filtros de agenda en una fila, ≥ 4 citas en 1366×768, agenda móvil, cupo, historial, panel). Requieren revisión visual.
- No verificado: 1 (contrato con backend).

Brechas frente al PLAN §UI-8: falta E2E de persistencia del menú tras recarga y de teclado, y falta la prueba de ≥ 4 citas visibles en 1366×768.

## Uso de IA en el sprint

**Solicitudes** (`docs/proceso/BITACORA.md`, 26 entradas de la rama): 9 mensajes libres del usuario, 11 comandos `/` (8 `/issue-implementar`, `/revisar`, `/verificar`, `/documentar`), 2 aperturas de archivo desde el IDE, 1 error pegado (`WinError 10013`) y 3 notificaciones de subagentes. La solicitud de planificación en modo plan (2026-12-21 20:17) quedó registrada bajo la rama `fix-puerto-api-configurable`.

**Modelos por fase:** según `CLAUDE.md` y las skills, planificación Opus (modo plan); implementación, revisión y verificación Sonnet; documentación Haiku. El modelo efectivo por solicitud no queda registrado. Pendiente de verificar.

**Correcciones del usuario** (de los mensajes libres en `prompts.jsonl`):
1. 2026-12-21 23:11: el menú debe colapsarse dejando a la vista íconos y logo.
2. 2026-12-21 23:16: componente de tooltip y íconos del menú más grandes (texto truncado en la bitácora).
3. 2026-12-22 00:13: «Aún no veo que se pueda expandir el menú lateral»; debe expandirse y contraerse.
4. 2026-12-22 01:55: orden de implementación (#41 antes que #43).
5. 2026-12-22 03:52: aprobación para corregir medios y bajos de la revisión.

`docs/proceso/CORRECCIONES.md` no tiene filas: ninguna corrección quedó registrada con `/registrar-correccion`. Pendiente de decidir. Commits del usuario en la rama: ninguno (los 4 de la bitácora son anteriores).

**Errores de la IA detectados:**
- Dos altos de revisión en la UI-3: rail de 72 px bajo 768 px y zoom bloqueado (corregidos en `3ca03ae`).
- Auditoría desbordaba 31 px a 820 px en el primer E2E (corregido, D103).
- Issue #41: pruebas escritas junto con el componente, sin fase roja explícita (`evidencias/issue-41.md`). No cumple «prueba primero» de `CLAUDE.md`.
- Brechas frente al PLAN (E2E de persistencia y teclado, prueba de 1366×768) que no se entregaron.

**Registro incompleto:** `docs/proceso/cambios.jsonl` tiene solo 2 ediciones de Claude en esta rama, mientras `git diff main...HEAD` toca 219 archivos (58 en `frontend/`). Causa pendiente de verificar. La bitácora refleja ese conteo.

**Incidente de entorno:** el puerto 8000 lo ocupa otro servicio (`WinError 10013`, bitácora 2026-12-21 22:50). El cambio local a 8001 no está en los commits de la rama (ver Pendientes).

## Pendientes para el siguiente sprint

1. Recorrido manual en navegador real a 390, 820 y 1440 px, con el tour en ambos roles (heredado de #45 y del Sprint 2).
2. Completar las pruebas faltantes: persistencia del menú tras recarga, navegación por teclado, ≥ 4 citas visibles en 1366×768 y E2E a 390 px con ☰.
3. Ejecutar `python scripts/tareas.py test` (backend y contrato `modelos.ts`↔OpenAPI).
4. Decidir B3 y B5 (diferidos) y confirmar M4 frente a D104 (2).
5. Hallazgos heredados del Sprint 2 sin decisión: 7 medios y 6 bajos (`docs/sprints/sprint-2/REVISION.md`, según `ESTADO.md`).
6. Puerto de la API: el cambio a 8001 está sin commit en `scripts/tareas.py`, `frontend/proxy.conf.json` y `frontend/angular.json`. `NOSHOW_API_PORT` que menciona `ESTADO.md` no existe en el código. Decidir y registrar (D94 pendiente de verificar).
7. PR `mejora-ui` → `main`: el número y el estado no constan en el repositorio. Pendiente de verificar; lo fusiona el usuario.
8. Registrar en `docs/proceso/CORRECCIONES.md` las correcciones de la sección anterior, si el usuario lo decide.
9. Sprint 3 (`sprint-3-docs-deploy`): README completo, despliegue y cierre.
