# Evidencia issue #7 (S1-06) — Núcleo: servicios, interceptores y guards

## Qué se hizo
- `ApiService`: un método tipado (con `modelos.ts`) por endpoint de §10.3–§10.12; base `environment.apiBaseUrl`; solo envía parámetros definidos; CSV como texto.
- `UsuarioService`: signal `usuarioActual`, persistencia en `localStorage` `noshow.usuario` (valida lo leído).
- `usuarioInterceptor`: añade `X-Usuario-Id` solo si hay usuario.
- `errorInterceptor`: `ion-toast` danger 4 s con `error.mensaje`; con 401 limpia el usuario y navega a `/seleccionar-usuario`.
- `usuarioGuard` y `rolGuard` (roles en `route.data['roles']`).
- `RelojService`: consulta al iniciar y cada 60 s; fijar y reiniciar.
- Interceptores registrados en `main.ts`.

## Archivos
`frontend/src/app/core/{api.service,usuario.service,usuario.interceptor,error.interceptor,usuario.guard,rol.guard,reloj.service}.ts`, `nucleo.spec.ts`, `frontend/src/main.ts`, `docs/DECISIONES.md` (D39).

## Pruebas y resultado
- `nucleo.spec.ts`: cabecera con/sin usuario, toast y 401, guards por rol, 23 endpoints + parámetros.
- `npm run test:unit`: 6 archivos, 55 pruebas en verde. `npm run lint` limpio.
- Prueba primero: spec escrito antes de los servicios.

## Decisiones
D39. No se agregó prueba de `RelojService` (temporizador) ni de las rutas (las páginas llegan en issues posteriores; los guards aún no se aplican a rutas).

## Commits
Ver `git log` (Refs #7).

Resumen para cierre: Núcleo con `ApiService` tipado, interceptores de usuario y error, guards por rol y reloj. Las pruebas de `nucleo.spec.ts` pasan en verde.
