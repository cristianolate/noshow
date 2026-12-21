# Evidencia issue #6 (S1-05) — API simulada en memoria (`mock-api`)

## Qué se hizo
Simulador de desarrollo (encabezado «no es la implementación oficial de las reglas, ver S2») que responde los endpoints de §10 con estado en memoria inicializado desde `fixtures.json`: R1 (máquina de estados y `acciones_permitidas`), R2 (>= 60 min libera), R3/R4 (orden, elegibilidad 1–6, excluidos y texto de motivo §8.4), R5 (ofrecer, siguiente automática, aceptar crea `REC-000001` confirmada, expiración), R7 (ventana 90 días inclusive), recordatorios §13, panel §12 + serie diaria, auditoría con eventos propios y export CSV (BOM, `;`, columnas §10.10). Errores en formato §10.1 y matriz de permisos §10.2 (401/403). Reloj simulado que avanza en tiempo real, con offset en `localStorage`; PUT y POST reiniciar (vuelve a D26).
El interceptor se registra en `main.ts` (`provideHttpClient(withInterceptors([...]))`) y solo actúa con `environment.useMock`.

## Archivos
- `frontend/src/app/mock/simulador-api.ts`, `reloj-simulado.ts`, `mock-api.interceptor.ts`, `simulador-api.spec.ts`
- `frontend/src/main.ts`, `frontend/tsconfig.json` (`resolveJsonModule`)
- `docs/DECISIONES.md` (D37, D38)

## Pruebas y resultado
- `simulador-api.spec.ts`: 15 pruebas (CA1–CA5, R2 en el borde de 60 min, aceptar/REC-000001/OFERTA_YA_RESPONDIDA, 401/403/404, reloj y persistencia, recordatorios, panel y serie, expiración, historial y CSV, auditoría).
- `python scripts/resumen_pruebas.py -- bash -c "cd frontend && npm run test:unit"`: 5 archivos, 24 pruebas en verde. `npm run lint` limpio (eslint, tsc e2e, prettier).
- Prueba primero: el spec se escribió antes que el simulador (no compilaba sin los módulos); pasó tras implementar.

## Decisiones
- D37 (arquitectura: clase pura + interceptor delgado) y D38 (CUPO_VENCIDO y fechas de auditoría).
- FHIR (§22.5) queda fuera: no lo cita el issue; las rutas no definidas responden 404 `NO_ENCONTRADO`.

## Commits
Ver `git log` (Refs #6).

Resumen para cierre: Simulador en memoria con CA1 a CA5, permisos 401 y 403 y reloj D26. Sus 15 pruebas pasan en verde.
