# noshow: especificación de rediseño de la UI

21 dic 2026 · @Cristian

## Objetivo y alcance

Rediseñar la interfaz de noshow para que sea moderna, simple y usable desde 360 px, con menú lateral colapsable y una paleta inspirada en la [agenda de UC CHRISTUS](https://agenda.ucchristus.cl/reserva-horas/busqueda). Base: código en `main` de [cristianolate/noshow](https://github.com/cristianolate/noshow) (commit `4d65841`) y revisión de la app local.

- **Incluye:** tema, layout, componentes compartidos y las pantallas Selección de usuario, Agenda, Cupo, Recordatorios, Historial, Panel y Auditoría.
- **No incluye:** cambios de API, base de datos o reglas R1–R7, ni logo o marca de UC CHRISTUS.
- **Se conserva:** Angular standalone, Ionic 8, roles y guards, pie fijo, textos en español de Chile, atributos `data-testid` y `data-cita` (el tour de Driver.js depende de ellos).

Esta especificación cambia dos puntos de §11: el soporte pasa de ≥ 768 px a ≥ 360 px (§11.3) y las tarjetas por estado se integran en los filtros (§11.4). Registrar ambos en `docs/DECISIONES.md` desde D94.

## Sistema visual

Todos los colores se definen como variables en `theme/variables.scss`; ningún componente usa hexadecimales propios.

| Variable | Color | Uso |
| --- | --- | --- |
| `--ion-color-primary` | `#671E75` | Botones principales, ítem activo, estado Confirmada |
| `--ion-color-secondary` | `#1F66C1` | Enlaces y acciones secundarias |
| `--ion-color-tertiary` | `#0F766E` | Estado Llegó, para distinguirlo del primario |
| `--app-accent` | `#307FE2` | Íconos y foco; no usar en texto pequeño |
| `--app-primary-hover` | `#823690` | Hover |
| `--app-primary-soft` | `#F1EAF6` | Selección y fondo del ítem activo |
| `--ion-background-color` | `#F5F5F7` | Fondo de página; tarjetas en blanco |
| `--ion-text-color` | `#373737` | Texto |

```scss
:root {
  --ion-color-primary: #671e75;
  --ion-color-primary-rgb: 103, 30, 117;
  --ion-color-primary-contrast: #ffffff;
  --ion-color-primary-contrast-rgb: 255, 255, 255;
  --ion-color-primary-shade: #5b1a67;
  --ion-color-primary-tint: #763583;

  --ion-color-secondary: #1f66c1;
  --ion-color-secondary-rgb: 31, 102, 193;
  --ion-color-secondary-contrast: #ffffff;
  --ion-color-secondary-contrast-rgb: 255, 255, 255;
  --ion-color-secondary-shade: #1b5aaa;
  --ion-color-secondary-tint: #3575c7;

  --ion-color-tertiary: #0f766e;
  --ion-color-tertiary-rgb: 15, 118, 110;
  --ion-color-tertiary-contrast: #ffffff;
  --ion-color-tertiary-contrast-rgb: 255, 255, 255;
  --ion-color-tertiary-shade: #0d6861;
  --ion-color-tertiary-tint: #27847d;
}
```

- **Tipografía:** Montserrat 600 en títulos e Inter 400/600 en el resto, instaladas localmente (sin CDN). Cuerpo de 14–16 px.
- **Forma:** espaciado en múltiplos de 4 px, radio de 8 px y una sola sombra suave.
- **Modo oscuro:** quitar `dark.system.css` en esta iteración; hoy la app cambia según el sistema y no hay paleta oscura definida.
- **Accesibilidad:** contraste mínimo 4,5:1 en texto, foco visible y ningún estado indicado solo por color.

## Layout, menú y responsive

El menú tiene tres comportamientos según el ancho, sobre el `ion-split-pane` actual (`when="md"`).

| Ancho | Menú | Contenido |
| --- | --- | --- |
| < 768 px | Oculto; se abre con ☰ sobre el contenido | Una columna |
| 768–991 px | Solo íconos (72 px), expandible | Una o dos columnas |
| ≥ 992 px | Expandido (240 px), colapsable a 72 px | Ancho máximo 1.280 px, centrado |

**Menú colapsable** (`layout.component.*`):

- Botón «Colapsar menú» / «Expandir menú» al pie del menú, con `aria-expanded`.
- Cambia `--side-width`, `--side-min-width` y `--side-max-width` del `ion-split-pane`.
- Colapsado: íconos centrados, con `title` y `aria-label`; el ítem activo usa fondo suave y barra primaria de 3 px.
- La preferencia se guarda en `localStorage` (`noshow.menu`), con `try/catch`.

**Barra superior:** ☰ (solo móvil), título, reloj, «Ver tour» y usuario. Bajo 768 px quedan ☰, título y un botón de avatar. Ese botón abre un popover con usuario, rol, reloj y «Ver tour».

El título siempre es visible y el reloj conserva el indicador «(simulado)». Hoy `global.scss` oculta el usuario en móvil; esa regla se elimina.

## Componentes compartidos

Viven en `frontend/src/app/compartido/` y evitan repetir estilos en cada página.

| Componente | Cambio | Comportamiento |
| --- | --- | --- |
| `barra-filtros` | Nuevo | Una fila en ≥ 768 px; en móvil, botón «Filtros (n)» que abre un modal. Incluye «Limpiar». |
| `kpi-card` | Ajuste | Grilla de columnas iguales: 2 en móvil, 3 o más en escritorio. |
| `chips-estado` | Nuevo | Chips de filtro con contador y `aria-pressed`; conservan `filtro-estados` y `filtro-<estado>`. |
| `estado-chip` | Ajuste | Solo informativo, sin apariencia de botón. |
| `tabla-datos` | Nuevo o estilo común | Tabla en ≥ 768 px; tarjetas etiqueta–valor bajo 768 px. |
| `filtro-fechas` | Ajuste | «Desde» y «Hasta» en la misma fila cuando caben. |

Toda vista con datos define cuatro estados: cargando, vacío (con qué hacer), error (con «Reintentar») y con datos. Las áreas táctiles miden al menos 44 × 44 px. Los botones van sin mayúsculas sostenidas (`text-transform: none`).

## Requisitos y criterios de aceptación

Cada pantalla se da por terminada cuando cumple sus criterios en 390, 820 y 1440 px, sin desplazamiento horizontal de la página.

### Layout y tema

- [ ] El menú se colapsa y expande, y recuerda el estado al recargar.
- [ ] Todo el menú se usa con teclado y muestra foco visible.
- [ ] El título y el acceso a usuario, reloj y tour están disponibles en los tres anchos.

### Selección de usuario

- [ ] Tarjetas centradas (ancho máximo 480 px) con nombre, rol e ícono.

### Agenda

- [ ] Fecha, centro, agrupación y búsqueda quedan en una fila en ≥ 992 px.
- [ ] Quedan 3 indicadores: Total de citas, Pacientes en riesgo y Cupos abiertos.
- [ ] Los conteos por estado aparecen en los chips («Atendida 39»).
- [ ] En 1366 × 768 se ven al menos 4 citas sin desplazar.
- [ ] La búsqueda dice «Buscar por código de paciente».
- [ ] En móvil, las acciones de cada cita van bajo sus datos, sin cortarse.

### Cupo

- [ ] Cabecera resumida en una tarjeta; «Ofrecer a …» es la única acción primaria.
- [ ] La tabla de candidatos pasa a tarjetas en móvil y destaca la primera.
- [ ] «Aceptó», «Rechazó» y «No contestó» se apilan bajo 768 px.

### Recordatorios

- [ ] Cada fila muestra prioridad, hora, paciente, especialidad, motivo y último intento.
- [ ] «Confirmó» es la acción principal; las otras dos son secundarias.

### Historial de ofertas

- [ ] Usa `barra-filtros`; «Exportar CSV» queda junto al total de resultados.
- [ ] La paginación no queda cortada por el pie.

### Panel

- [ ] Los indicadores forman una grilla alineada.
- [ ] Los gráficos usan la paleta del tema, se adaptan al ancho y van de dos en dos en ≥ 1200 px.

### Auditoría

- [ ] La columna Usuario muestra el nombre. Hoy siempre muestra «—»: el backend envía `usuario: {usuario_id, nombre}` y el frontend lee `usuario_id` (ajustar `modelos.ts` y `auditoria.page.ts`).
- [ ] La fecha se muestra como `21-12-2026 20:02`.
- [ ] «Entidades» muestra la cantidad («45 entidades») y se despliega al pulsar.

## Implementación y pruebas

Conviene hacerlo antes del Sprint 3, para que el despliegue y el README muestren la interfaz final. Rama sugerida: `mejora-ui`, con PR para tu aprobación.

| Issue | Contenido | Depende de |
| --- | --- | --- |
| UI-1 | Corregir usuario en Auditoría | — |
| UI-2 | Tema, tipografía y estilos globales | — |
| UI-3 | Layout, menú colapsable y barra superior | UI-2 |
| UI-4 | Componentes compartidos | UI-2 |
| UI-5 | Agenda y Cupo | UI-3, UI-4 |
| UI-6 | Recordatorios e Historial | UI-3, UI-4 |
| UI-7 | Panel, Auditoría y Selección de usuario | UI-1, UI-4 |
| UI-8 | Pruebas responsive, tour y actualización de §11 | UI-5 a UI-7 |

**Pruebas:**

- Mantener en verde las pruebas unitarias y ajustar las de Agenda y componentes compartidos.
- Reemplazar `e2e/app.spec.ts`: aún busca el texto de la plantilla inicial de Ionic.
- Agregar proyectos Playwright de 390, 820 y 1440 px (hoy solo hay Pixel 7).
- Recorrer el tour en ambos roles, con el menú expandido y colapsado.

**Solicitud para Claude Code** (exporta este documento a `docs/spec/23-rediseno-ui.md`, abre modo Plan y pega):

```text
Lee docs/spec/23-rediseno-ui.md y planifica el rediseño de la UI.
Sigue CLAUDE.md: rama mejora-ui, issues UI-1 a UI-8, prueba primero y PR para mi aprobación.
No cambies la API, la base de datos ni las reglas R1–R7, y conserva los data-testid.
Registra las decisiones nuevas desde D94. Antes de implementar, preséntame el plan.
```
