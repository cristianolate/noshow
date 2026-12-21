# Issue #10 — S1-09 Página Seleccionar usuario

## Qué se hizo
Página `/seleccionar-usuario` que lista `GET /api/usuarios`, guarda el usuario elegido y redirige por rol (secretaria `/agenda`, jefa `/panel`). Ruta `**` con redirección a `/agenda` o `/seleccionar-usuario` según haya usuario. «Cambiar usuario» del menú ya apuntaba a esta ruta (S1-07).

## Archivos
- `frontend/src/app/seleccionar-usuario/seleccionar-usuario.page.ts`
- `frontend/src/app/seleccionar-usuario/seleccionar-usuario.spec.ts`
- `frontend/src/app/app.routes.ts`
- `docs/DECISIONES.md` (D42)

## Pruebas
`python scripts/resumen_pruebas.py -- npm run test:unit`: 71 pruebas pasan (incluye redirección por rol y comodín). ESLint y Prettier sin errores en el área.

## Decisiones
D42.

Resumen para cierre: Selección de usuario con redirección por rol y comodín. Las pruebas de la fase pasan en verde.
