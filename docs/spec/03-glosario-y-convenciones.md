## 3. Glosario y convenciones

| Término | Definición |
|---|---|
| Cita | Hora agendada para un paciente con un profesional, en un box, en una especialidad. |
| Estado de cita | Uno de: `agendada`, `confirmada`, `llego`, `atendida`, `cancelada`, `no_asistio` (identificadores sin tildes; en UI: «Agendada», «Confirmada», «Llegó», «Atendida», «Cancelada», «No asistió»). |
| Estados ocupantes | `agendada`, `confirmada`, `llego`, `atendida`. Son los que ocupan box y bloquean al paciente a esa hora. `cancelada` y `no_asistio` no ocupan. |
| Cupo | Hueco de agenda generado por una cancelación con ≥ 60 min de anticipación (R2). Hereda centro, profesional, box, especialidad, hora y duración de la cita cancelada. |
| Oferta | Registro inmutable de que se ofreció un cupo a una persona de la lista de espera, y su respuesta. |
| Lista de espera | Personas que esperan una especialidad en un centro, con prioridad clínica y fecha de ingreso. |
| Reloj del sistema / «ahora» | Instante actual según la sección 9 (simulado en demo, real en producción si se configura). |
| Fecha de referencia | Fecha local (America/Santiago) del reloj del sistema. Al iniciar la demo es **2026-12-16**. |
| Riesgo de inasistencia | Marca de pacientes con ≥ 2 `no_asistio` en los 90 días anteriores a la fecha de referencia (R7). |

Convenciones de código:

- Idioma del dominio: **español** (nombres de tablas, columnas, endpoints, mensajes). Código auxiliar puede estar en inglés.
- Fechas en API: ISO 8601 con offset (`2026-12-16T10:00:00-03:00`); fechas sin hora: `YYYY-MM-DD`. En UI: formato chileno `dd-mm-aaaa` y `HH:mm`.
- Toda fecha-hora se almacena como `TIMESTAMPTZ`. Toda conversión a fecha local usa `America/Santiago`.
- Todo texto visible en la UI en español de Chile.

---

