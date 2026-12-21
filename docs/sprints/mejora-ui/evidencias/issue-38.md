# Evidencia — #38 [UI-1] Corregir usuario en Auditoría

## Cambios
- `frontend/src/app/core/modelos.ts`: `EventoAuditoria.usuario: UsuarioRef | null` reemplaza a `usuario_id` (el backend, `backend/app/servicios/auditoria.py`, envía `usuario: {usuario_id, nombre}`).
- `frontend/src/app/auditoria/auditoria.page.ts`: columna Usuario con el nombre (`—` si no hay usuario); «Registrado» con `fechaHoraCl` (`dd-mm-aaaa HH:mm`, America/Santiago); «Entidades» como `<details>` con resumen «N entidades» (`+` si el backend truncó la lista; `—` si no hay entidades). Nueva función `textoEntidades`.

## Prueba primero
- `auditoria.spec.ts` › «muestra el nombre del usuario, la fecha dd-mm-aaaa HH:mm y el conteo de entidades».
- Antes del cambio: falla en compilación (`TS2353: 'usuario' does not exist in type 'EventoAuditoria'`).
- Después: 6/6 pasadas en `auditoria.spec.ts`.

## Criterios
- [x] La columna Usuario muestra el nombre
- [x] La fecha se muestra como `21-12-2026 20:02`
- [x] «Entidades» muestra la cantidad y se despliega al pulsar
- [x] Contrato `modelos.ts` ↔ OpenAPI: `backend/tests/contrato` en verde; frontend 105/105, lint OK

Resumen para cierre: Auditoría muestra el nombre del usuario, la fecha `dd-mm-aaaa HH:mm` y las entidades como «N entidades» desplegable; tipo `EventoAuditoria` alineado con la respuesta del backend.
