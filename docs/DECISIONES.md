# Registro de decisiones

Fuente para la sección «Decisiones» del README. Formato: número, decisión, justificación, origen (spec / kit / sprint-N / usuario), fecha.

## Heredadas de la especificación
D1–D25: ver `docs/spec/19-registro-de-decisiones-y-supuestos.md` (vigentes salvo que una decisión posterior las modifique explícitamente).

## Del kit de desarrollo

| # | Decisión | Justificación | Origen | Fecha |
|---|---|---|---|---|
| K1 | Tres sprints: S1 frontend (con API simulada), S2 backend + integración, S3 documentación, despliegue y CI/CD | Pedido del usuario; ver H12 | usuario | 2026-12-21 |
| K2 | GitHub Flow con una rama por sprint y PR a `main` aprobado y fusionado por el usuario | Pedido del usuario | usuario | 2026-12-21 |
| K3 | Desarrollo local sin Docker (PostgreSQL local, Git Bash); Docker solo en producción | Entorno del usuario; ver H11 | usuario | 2026-12-21 |
| K4 | Opus planifica (modo Plan); Sonnet implementa, revisa y prueba (modo Auto); Haiku documenta | Pedido del usuario | usuario | 2026-12-21 |
| K5 | Tour guiado con Driver.js en el frontend | Pedido del usuario | usuario | 2026-12-21 |

## Tomadas durante los sprints
<!-- /sprint-planificar y la implementación agregan filas aquí: | D26 | … | … | sprint-1 | AAAA-MM-DD | -->
| # | Decisión | Justificación | Origen | Fecha |
|---|---|---|---|---|
| D26 | `RELOJ_INICIAL = 2026-12-16T12:00:00-03:00` en el simulador y en el backend (el LEEME prevalece sobre el 08:00 de §9) | A las 08:00 las citas del 16-12 entre 09:00 y 11:30 estarían «atendidas» en el futuro (H1) | sprint-1 / usuario | 2026-12-21 |
| D27 | Guion de demo §14.7 corregido: reloj 16-12 12:00 → cancelar CIT-0068 (17-12 10:00, Cardiología) → libera → PAC-022 rechaza → PAC-014 acepta → REC visible; paso 6: reloj 17-12 09:31 → cancelar CIT-0069 → no libera; paso 8: PAC-052 en CIT-0049 | CIT-0017/0018 ya están `atendida` (H4); coincide con CA1–CA3 de `ejemplos_aceptacion.json` | sprint-1 / usuario | 2026-12-21 |
| D28 | La API simulada del frontend replica en memoria el flujo de demo completo (R1, R2, R3/R4 con motivo, R5, R7, recordatorios, panel, auditoría propia); no es la implementación oficial de las reglas y se retira en S2 | Frontend antes que backend (H12); permite recorrer CA1–CA5 y el tour sin backend | sprint-1 / usuario | 2026-12-21 |
| D29 | Versiones fijadas sin `^`: `@ionic/angular` 8.8.x, Angular 21.x, `ng2-charts` 10.x, `chart.js` 4.x, `driver.js` 1.4.x | La spec pide Ionic 8 (npm `latest` ya es 9.1); ng2-charts 11 exige Angular 22 | sprint-1 / usuario | 2026-12-21 |
| D30 | Runner de pruebas del frontend: el que genere la plantilla de Ionic (lo esperado es Karma + Jasmine con ChromeHeadless); si trae Vitest, se ajusta `test-front` en `scripts/tareas.py` | §4.3 / §14.6 | sprint-1 / usuario | 2026-12-21 |
| D31 | CEN-02 se mantiene sin agenda; la UI muestra un estado vacío explicativo | Demuestra el filtro por centro R4.3 (H10) | sprint-1 | 2026-12-21 |
| D32 | Fixtures del simulador generados por `scripts/generar_fixtures.py` (solo stdlib) desde `data/` hacia `frontend/src/app/mock/fixtures.json` (versionado), con glosas oficiales N231 por código | Fuente única de datos; anticipa H8 | sprint-1 | 2026-12-21 |
| D33 | `fechas_con_agenda` = fechas reales de `agenda.csv` (16, 17 y 18-12), no el ejemplo 15–17 de §10.3 | LEEME: citas del 16 al 18-12 | sprint-1 | 2026-12-21 |
| D34 | H7 se decide en S2; en S1 `modelos.ts` declara `cancelaciones_sin_registro?` como opcional y el panel lo muestra solo si viene | Evita fijar un contrato aún abierto | sprint-1 | 2026-12-21 |
| D35 | Runner de pruebas del frontend: Vitest (`ng test --no-watch`, builder `@angular/build:unit-test`), sin Karma ni ChromeHeadless; `test-front` ejecuta `npm run test:unit`. `vitest.config.mts` procesa `@ionic/*` con Vite (`server.deps.inline`) porque Ionic 8 importa directorios ESM | D30: la plantilla trae Vitest | sprint-1 / S1-02 | 2026-12-21 |
| D36 | Se elimina `capacitor.config.ts` y la dependencia `@capacitor/core` (solo web); `npm start` fija puerto 8100 y `proxy.conf.json`; `@angular/cdk` 21.2.14 fijado por peer de ng2-charts 10; ESLint 10 (exigido por `@ionic/eslint-config`, compatible con angular-eslint 21) | §4.3 / D29 | sprint-1 / S1-02 | 2026-12-21 |
| D37 | Simulador: lógica en `SimuladorApi` (clase pura, sin Angular) en `frontend/src/app/mock/`; el interceptor `mockApiInterceptor` solo la adapta a `HttpClient`. Reloj en `reloj-simulado.ts` (offset en `localStorage`, clave `noshow.reloj.offset_ms`) | Probar R1–R7 del simulador sin TestBed y poder retirarlo en S2 | sprint-1 | 2026-12-21 |
| D38 | Simulador: `ofrecer` sobre un cupo con `ahora >= fecha_hora` aún abierto responde `CUPO_VENCIDO` (y lo expira); sobre uno ya `expirado`/`recuperado`, `CUPO_NO_DISPONIBLE`. Auditoría: `registrado_en` usa el reloj real y `momento_sistema` el simulado; excluye salud, reloj GET, usuarios y catálogos (§22.7) | §8.5 pide expirar antes de validar, lo que volvería inalcanzable `CUPO_VENCIDO` | sprint-1 | 2026-12-21 |
| D39 | Interceptores funcionales encadenados `[usuarioInterceptor, errorInterceptor, mockApiInterceptor]`. `rol.guard` lee los roles permitidos de `route.data['roles']` y, si el rol no corresponde, redirige a `/agenda` (sin usuario, a `/seleccionar-usuario`). Sin `error.mensaje` en la respuesta, el toast usa un texto genérico en español | §11.2 no fija cómo se declaran los roles ni el destino de un rol no autorizado | sprint-1 / S1-06 | 2026-12-21 |
| D40 | Layout: `LayoutComponent` es la ruta raíz con las páginas como hijas; menú por rol en `layout/menu.ts` (rutas `/agenda`, `/recordatorios`, `/historial`, `/panel`, `/auditoria`, `/seleccionar-usuario`). Reloj formateado con `Intl` en America/Santiago; al fijar hora se conserva el desfase de `reloj.ahora` | §11.3 no fija rutas ni zona de formato | sprint-1 / S1-07 | 2026-12-21 |
| D41 | Componentes compartidos en `frontend/src/app/compartido/`; fechas con `formato-fecha.ts` (dd-mm-aaaa sin zonas horarias; fecha-hora en America/Santiago). `tabla-ofertas` recibe `Oferta[]` y usa `ion-grid`; `filtro-fechas` emite `{desde, hasta}` ISO | §11.9 no define entradas/salidas | sprint-1 / S1-08 | 2026-12-21 |
| D42 | `/seleccionar-usuario` queda fuera del `LayoutComponent` (pantalla completa, sin menú). `**` redirige con función (`redirigirComodin`): `/agenda` con usuario, `/seleccionar-usuario` sin él. Destino por rol en `rutaPorRol`: secretaria `/agenda`, jefa `/panel` | §11.1 no indica si la página lleva el layout | sprint-1 / S1-09 | 2026-12-21 |
| D43 | Agenda: selector de fecha como `ion-select` con `fechas_con_agenda` + fecha de referencia (en lugar de `ion-datetime` en popover, que no restringe bien a una lista). Cancelar usa dos `ion-alert` encadenados (radio de motivos, luego textarea de observación) porque Ionic no mezcla radios y textarea. Centro inicial: el del usuario o el primero del catálogo. Filtros por estado y por `paciente_id` se aplican en el cliente. Ruta `/` redirige a `/agenda` | §11.4 pide `ion-datetime` en popover y un único alert con radio + observación | sprint-1 / S1-10 | 2026-12-21 |
| D44 | Cupo: «Ofrecer a {PAC}» solo con rol secretaria, estado `disponible`, sin oferta pendiente, cupo no vencido (`fecha_hora` > reloj) y con candidato (fila 1). Lógica de visibilidad pura en `cupo/visibilidad.ts`. Los 409 `PACIENTE_CON_CITA_A_ESA_HORA` y `BOX_OCUPADO` al aceptar muestran aviso persistente en la página (además del toast del interceptor) indicando registrar «Rechazó» con observación. Candidatos se piden siempre con `incluir_excluidos=true`; el toggle solo los muestra | §11.5 dice «si el estado lo permite» sin precisar; §10.9 no define el manejo en UI | sprint-1 / S1-11 | 2026-12-21 |
| D45 | Historial: el CSV se descarga con Blob re-anteponiendo el BOM (`asegurarBom`) porque XHR de texto lo descarta; filtros reinician a página 1, tamaño 50; los filtros viven en `historial/consulta.ts` (función pura `construirConsulta`) | El BOM es requisito de §10.10 y se perdía al leer como texto | sprint-1 | 2026-12-21 |
| D46 | Recordatorios: sin fecha el frontend deja que la API use el día siguiente a la referencia; «Confirmó» saca la cita de la lista y renumera, los otros resultados la dejan y actualizan «último intento»; ruta con `rolGuard` (solo secretaria) | §13: las `confirmada` no requieren recordatorio | sprint-1 | 2026-12-21 |
