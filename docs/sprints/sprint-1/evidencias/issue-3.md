# Issue #3 — [S1-02] Proyecto Ionic Angular standalone con versiones fijadas

## Qué se hizo
- `frontend/` creado con `@ionic/cli start blank --type=angular-standalone --no-git`; la plantilla vigente traía Angular 22/Ionic 9, así que se bajó a las versiones de D29 y se fijaron todas sin `^`/`~`: Angular 21.2.28, `@ionic/angular` 8.8.21, `ng2-charts` 10.0.0, `chart.js` 4.6.3, `driver.js` 1.4.0.
- Imports de Ionic cambiados a `@ionic/angular/standalone` (requisito de Ionic 8).
- Locale `es-CL` (`src/app/core/locale.ts`) registrado en `main.ts` con `LOCALE_ID`.
- `proxy.conf.json` (/api → http://localhost:8000); `npm start` en puerto 8100.
- Environments con `apiBaseUrl='/api'` y `useMock` (true en desarrollo, false en producción).
- `scripts/tareas.py`: `test-front` ajustado a Vitest.

## Archivos
`frontend/**` (nuevo), `scripts/tareas.py`, `docs/DECISIONES.md`.

## Pruebas
- `src/app/core/locale.spec.ts` (DatePipe `dd-MM-yyyy`, `HH:mm`, mes en español, environment): fallaba sin el locale/environment, pasa luego.
- `python scripts/tareas.py test-front`: 3 archivos, 5 pruebas OK (incluye prueba por defecto de AppComponent).
- `npm run build`: OK. `npm run lint`: OK. `npm start`: responde 200 en :8100 y `/api` pasa por el proxy (500 por backend apagado, esperado).
- `npm ls` muestra las versiones de D29.

## Decisiones
D35 (Vitest) y D36 (sin Capacitor, cdk, ESLint 10).

## Commits
8a49e84 feat(frontend): proyecto Ionic Angular standalone con versiones fijadas (Refs #3)

Resumen para cierre: Proyecto Ionic 8 y Angular 21 con versiones fijadas sin `^`, locale es-CL, proxy a :8000 y `npm start` en :8100. Build, lint y pruebas por defecto en verde.
