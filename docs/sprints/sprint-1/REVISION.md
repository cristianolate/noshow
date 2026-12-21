# Revisión Sprint 1 (frontend)

## Revisión 2026-12-21

Alcance: `git diff main...HEAD` en `sprint-1-frontend` (issues #2–#18). Revisión estática: no se ejecutaron pruebas ni la aplicación.

Resumen: 0 críticos, 0 altos, 3 medios, 5 bajos.

### Medio

| Id | Hallazgo | Ubicación | Corrección sugerida | Estado |
|---|---|---|---|---|
| R1 | `/agenda` y `/home` sin `usuarioGuard`. Sin usuario hay parpadeo y llamadas innecesarias que terminan en 401. §11.1 pide redirigir en todas las rutas salvo `/seleccionar-usuario`. | `app.routes.ts:~28-50` | Poner `canActivate: [usuarioGuard]` en el padre `LayoutComponent`. | corregido (9c1d8df) |
| R2 | Todas las exportaciones se llaman `export.csv` y el `<a>` no se agrega al DOM antes de `click()`. | `historial/historial.page.ts:181-186` | Nombre `ofertas_AAAA-MM-DD.csv` con la fecha del reloj, agregar y quitar el `<a>` del `body`, y una prueba de que el Blob empieza con `\uFEFF`. | corregido (7ecb2b4) |
| R3 | D43 (`ion-select` en vez de `ion-datetime`, dos alertas) y D47 (`/historial` en vez de `/ofertas`) se apartan de §11.4 y solo están en DECISIONES. | `docs/DECISIONES.md` | Registrarlas también en `docs/HALLAZGOS.md` para que se aprueben en el PR. | corregido (efee236) |

### Bajo

| Id | Hallazgo | Ubicación | Corrección sugerida | Estado |
|---|---|---|---|---|
| R4 | El rol en `localStorage` es manipulable y los guards son solo de cliente. Aceptable sin login (§10.2). | `core/usuario.service.ts:24-28`, `core/rol.guard.ts` | Anotar que los guards son solo UX. En S2 el backend debe validar el rol por `X-Usuario-Id`. | diferido |
| R5 | Un 403 solo muestra toast, sin redirección. | `core/error.interceptor.ts:~22-27` | Opcional: navegar a `/agenda`. | diferido |
| R6 | El simulador (1256 líneas) y `fixtures.json` van en el bundle de producción aunque `useMock=false`. Datos ficticios, sin riesgo de privacidad. | `mock/mock-api.interceptor.ts:12-13` | Opcional: `import()` dinámico solo con `useMock`. | diferido |
| R7 | `ofrecer()` no muestra mensaje específico para `OFERTA_PENDIENTE_EXISTENTE` ni `CUPO_NO_DISPONIBLE`, solo el toast genérico. | `cupo/cupo.page.ts:265-271` | Opcional: mostrar `error.mensaje`. | diferido |
| R8 | Accesibilidad parcial: falta confirmar `label` o `aria-label` en cada `ion-select`, y los `<canvas>` del panel no tienen alternativa textual. | `agenda`, `historial`, `panel`, `auditoria` | `role="img"` y `aria-label` en los canvas, o una tabla de apoyo. | corregido (575230b) |

### Verificado sin hallazgos

- **Guards:** `rolGuard` y `usuarioGuard` según §11.1 y §10.2. `recordatorios` solo secretaria. `panel` y `auditoria` solo jefa.
- **Header `X-Usuario-Id`:** se añade solo con usuario.
- **XSS:** sin `innerHTML` ni `bypassSecurityTrust*`.
- **Secretos y datos clínicos:** ninguno. `localStorage` guarda solo el usuario ficticio y el offset del reloj.
- **Parámetros HTTP:** se omiten los vacíos y se codifican los segmentos de ruta.
- **CSV:** `;`, 18 columnas en el orden de §10.10, BOM restituido (D45). Queda para S2 prefijar con `'` los valores de `observacion` que empiecen con `=`, `+`, `-` o `@`.
- **Tipos de #4:** `CandidatoExcluido`, `Candidato`, `Recordatorio`, `RecordatorioItem` y `EventoAuditoria` coinciden con §10.7, §13 y el DDL de auditoría. Duda menor: `Recordatorio.usuario` es objeto y el DDL tiene `usuario_id`; es coherente con `ultimo_recordatorio` de §13.
- **Flujo del cupo (§11.5, D44):** funciones puras en `cupo/visibilidad.ts` y avisos persistentes en los 409.
- **Acciones de la agenda:** salen solo de `acciones_permitidas`. «No asistió» exige `ahora >= fecha_hora`.
- **Zona horaria:** `America/Santiago` con `es-CL`.
