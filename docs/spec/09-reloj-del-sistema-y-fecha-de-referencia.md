## 9. Reloj del sistema y fecha de referencia

Necesario porque el dataset está fechado en diciembre de 2026 y R2/R7 dependen de «ahora».

- `app/reloj.py` expone `class Reloj: def ahora(self) -> datetime` (aware, America/Santiago) y la dependencia FastAPI `get_reloj()`.
- Variable `CLOCK_MODE`:
  - `simulado` (por defecto en local y en la demo desplegada): `ahora = now_real + offset`, con `offset` leído de `configuracion.reloj_offset_segundos`. El reloj **avanza** en tiempo real desde el instante fijado.
  - `real`: `ahora = now_real` (offset ignorado; el endpoint PUT responde 409 `RELOJ_NO_EDITABLE`).
- `RELOJ_INICIAL` (default `2026-12-16T08:00:00-03:00`): el importador fija el offset para que `ahora` sea ese instante al terminar la importación.
- Endpoints: `GET /api/sistema/reloj`, `PUT /api/sistema/reloj` (`{"ahora": "2026-12-16T09:30:00-03:00"}`), `POST /api/sistema/reloj/reiniciar` (vuelve a `RELOJ_INICIAL`).
- En pruebas, `get_reloj` se reemplaza con `dependency_overrides` por un reloj fijo.
- La UI muestra el reloj simulado en la barra superior con un botón «Cambiar hora (demo)».

---

