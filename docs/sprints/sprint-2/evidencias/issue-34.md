# Issue #34 — S2-15 Integración: retiro del simulador, contrato y demo real

## Qué se hizo
- Eliminados `frontend/src/app/mock/` (simulador, interceptor, reloj simulado, `fixtures.json`, su spec), `scripts/generar_fixtures.py`, la tarea `fixtures` y `useMock` (D61). `main.ts` sin `mockApiInterceptor`; `locale.spec.ts` ajustado. Ninguna otra prueba dependía del simulador (usan dobles de servicio).
- `modelos.ts`: `cancelaciones_sin_registro` obligatorio (D55); panel muestra siempre la tarjeta; specs ajustados.
- `backend/tests/contrato/test_contrato_frontend.py` (D62/D89): 5 interfaces de entrada vs `app.openapi()`, detección con nombre de campo, y códigos de error backend ⊆ `CodigoError`.
- `scripts/demo_d27.py` + `tareas.py demo`: guion D27 automatizado contra la API real.

## Pruebas
- `pytest tests/contrato`: 3 pasan. `test-front`: 104/104. `build-front`: sin warnings de presupuesto. `npm run lint`: limpio. ruff: limpio.
- Guion D27 (API real en puerto 8001, BD dev): 14/14 pasos OK (CIT-0068 libera; PAC-022 rechaza; PAC-014 acepta; REC-000001 visible; CIT-0069 a las 09:31 no libera, MENOS_DE_60_MIN; atendida→no_asistio 409; CIT-0049/PAC-052 en riesgo; 18 recordatorios del 17-12; Patricia ve panel y auditoría). BD reimportada después.

## Limitaciones
- No hubo recorrido en navegador ni del tour (D49) con la API real: el puerto 8000 está ocupado por Manager.exe y no había navegador automatizable; el tour no depende del simulador (solo `data-testid`). Queda como verificación manual: `api` + `front` con el proxy apuntando a un puerto libre.
- Mensajes específicos opcionales no implementados (D90).

## Decisiones
D89, D90 (en `docs/DECISIONES.md`).

## Commits
320c842

Resumen para cierre: Simulador retirado (D61), prueba de contrato (D62) y guion D27 automatizado en `scripts/demo_d27.py`: 14/14 pasos OK contra la API real. El recorrido en navegador queda pendiente.
