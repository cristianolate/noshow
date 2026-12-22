## 11. Frontend Angular + Ionic

### 11.1 Rutas

| Ruta | Página | Rol | Guard |
|---|---|---|---|
| `/seleccionar-usuario` | Selección de usuario | — | — |
| `/agenda` | Agenda del día | ambos | usuario seleccionado |
| `/cupos/:id` | Detalle de cupo y ofertas | ambos (acciones solo secretaria) | usuario |
| `/recordatorios` | Recordatorios priorizados | secretaria | usuario + rol |
| `/ofertas` | Historial de ofertas | ambos | usuario |
| `/panel` | Panel de la jefa | jefa | usuario + rol |
| `/auditoria` | Registro de auditoría (tabla paginada con filtros de 10.12) | jefa | usuario + rol |
| `**` | redirige a `/agenda` (o a `/seleccionar-usuario` si no hay usuario) | | |

Ruta inicial tras elegir usuario: secretaria → `/agenda`; jefa → `/panel`.

### 11.2 Núcleo (`src/app/core/`)

- `modelos.ts`: interfaces TypeScript idénticas a los esquemas de la API (sección 10).
- `api.service.ts`: un método por endpoint; base URL `environment.apiBaseUrl` (`/api` en ambos entornos; en desarrollo el proxy redirige).
- `usuario.service.ts`: usuario actual en `localStorage` (`noshow.usuario`), signal `usuarioActual`.
- `usuario.interceptor.ts`: añade `X-Usuario-Id`.
- `error.interceptor.ts`: muestra `ion-toast` (color `danger`, 4 s) con `error.mensaje`; si 401 limpia el usuario y navega a `/seleccionar-usuario`.
- `rol.guard.ts`, `usuario.guard.ts`.
- `reloj.service.ts`: consulta `/api/sistema/reloj` al iniciar y cada 60 s.

### 11.3 Layout

- `ion-split-pane` con `ion-menu` lateral: Agenda, Recordatorios (secretaria), Historial de ofertas, Panel (jefa), Auditoría (jefa), Cambiar usuario.
- Pie de página fijo: «Datos 100 % ficticios · Prototipo sin autenticación real · API FHIR R4: /api/fhir/metadata».
- Barra superior: nombre de la página, componente `reloj-sistema` (muestra `ahora` como `Mié 16-12-2026 09:12 (simulado)` y botón que abre `ion-modal` con `ion-datetime` para fijar la hora y botón «Reiniciar»), nombre y rol del usuario.
- Diseño responsive desde 360 px (D101, spec 23): menú oculto bajo 768 px (☰ sobre el contenido), solo íconos de 768 a 991 px y expandido desde 992 px, colapsable con preferencia en `localStorage` (`noshow.menu`). Bajo 768 px la barra superior deja ☰, título y un avatar que abre un popover con usuario, rol, reloj y «Ver tour».

### 11.4 Página Agenda (HU1, HU2)

- Controles: selector de fecha (`ion-datetime` en popover, limitado a `fechas_con_agenda` + fecha de referencia), selector de centro (`ion-select`), `ion-segment` «Por profesional | Por box», buscador por `paciente_id`, filtro por estado (chips múltiples).
- Indicadores: Total de citas, Pacientes en riesgo y Cupos abiertos. Los conteos por estado ya no son tarjetas: van dentro de los chips de filtro («Atendida 39»), D102.
- Lista por grupo (`ion-list` con `ion-item-divider` por profesional/box). Cada cita muestra: hora inicio–fin, `paciente_id`, especialidad (glosa + código N231 en tooltip), box o profesional (el que no es el agrupador), tipo de consulta, `estado-chip` (color por estado), `riesgo-badge` (ícono de alerta naranjo «Riesgo de inasistencia» con tooltip: «2 inasistencias en 90 días: 05-10-2026, 20-11-2026»), badge «Recuperada» si `origen='recuperada'`.
- Acciones (solo secretaria): botones generados **exclusivamente** desde `acciones_permitidas`:
  - `confirmada` → «Confirmar»; `llego` → «Llegó»; `atendida` → «Atendida»; `no_asistio` → «No asistió» (visible solo si `ahora >= fecha_hora`); `cancelada` → «Cancelar» abre `ion-alert` con radio de motivos + campo observación.
- Tras cancelar: si `cupo_liberado` → toast verde «Cupo liberado. ¿Ofrecerlo ahora?» con botón que navega a `/cupos/{id}`; si `MENOS_DE_60_MIN` → toast amarillo «Cancelación con menos de 60 minutos: el cupo no se ofrece.».
- Cita con cupo: chip «Cupo: {estado}» clicable → `/cupos/{id}`.
- Colores de estado: agendada `medium`, confirmada `primary`, llego `tertiary`, atendida `success`, cancelada `dark`, no_asistio `danger`.
- Recarga automática cada 60 s y tras cada acción.

### 11.5 Página Cupo (HU3, HU4)

- Cabecera: especialidad, fecha/hora, duración, profesional, box, centro, estado del cupo, cita de origen, cuenta regresiva hasta la hora del cupo.
- Sección «A quién ofrecer»: texto `criterio_orden`; tabla de candidatos (posición, paciente, prioridad, fecha de ingreso, días en espera, riesgo, motivo). La fila 1 destacada. Toggle «Ver excluidos y por qué».
- Botón principal «Ofrecer a {PAC-xxx}» (solo si no hay oferta pendiente y estado lo permite).
- Tarjeta «Oferta en curso» (si pendiente): paciente, motivo, hora de oferta y tres botones grandes: «Aceptó» (verde), «Rechazó» (rojo), «No contestó» (gris), con campo de observación opcional. Al responder rechaza/no_contesta la UI muestra inmediatamente la `siguiente_oferta` (toast: «Se pasó a {PAC-xxx}»). Si `acepta`: banner verde «Cupo recuperado: cita {REC-…} creada para {PAC-…}».
- Línea de tiempo de ofertas (inmutable, todas): orden, paciente, ofrecida en/por, respuesta, respondida en/por, observación.
- Jefa: misma vista en solo lectura.

### 11.6 Página Recordatorios (S2): sección 13.

### 11.7 Página Historial de ofertas (HU5)

- Filtros: rango de fechas, centro, especialidad, respuesta, paciente. Tabla paginada (`ion-grid`), botón «Exportar CSV» (descarga `export.csv` con los filtros).

### 11.8 Página Panel (S1, HU5): sección 12.

### 11.9 Componentes compartidos

`estado-chip`, `riesgo-badge`, `reloj-sistema`, `kpi-card`, `filtro-fechas`, `tabla-ofertas` (reutilizada en Cupo, Historial y Panel).

---

