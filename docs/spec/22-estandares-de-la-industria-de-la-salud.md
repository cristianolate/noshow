## 22. Estándares de la industria de la salud

### 22.1 Estándares y normas considerados

| Estándar / norma | Aplicación en este proyecto | Estado |
|---|---|---|
| **HL7 FHIR R4 (4.0.1)** | Fachada REST de solo lectura con los recursos de agenda (22.4–22.5) | Implementado |
| **Guía CL Core (HL7 Chile)**, perfiles nacionales sobre FHIR R4 | Identificadores, terminología y elementos de Patient/Practitioner/Organization/Location alineados en lo que los datos ficticios permiten | Alineado (sin declarar conformidad, ver 22.6) |
| **NT N°231 (MINSAL)** | Códigos de especialidad (clave del modelo), tipo de consulta, tipo de identificador, región y comuna, también dentro de cada `coding` FHIR | Implementado |
| **IHE ATNA / FHIR AuditEvent** | Registro inmutable de quién accedió o cambió qué y cuándo | Implementado (registro propio exportable como AuditEvent) |
| **Ley 20.584** (derechos y deberes de los pacientes) y **Ley 21.668** (interoperabilidad de fichas clínicas, modifica la 20.584) | Confidencialidad de la información de pacientes; FHIR como lenguaje de interoperabilidad. La app **no** es una ficha clínica | Considerado en diseño |
| **Ley 19.628** (vigente) y **Ley 21.719** (nueva ley de datos personales) | Datos de salud = datos sensibles: minimización, control de acceso, trazabilidad, seguridad | Considerado en diseño (22.8) |
| **Decreto 41/2012** (reglamento de fichas clínicas) | No aplica: no se registra información clínica | Fuera de alcance |
| **HL7 v2 (mensajes SIU de agenda)** | No se implementa; FHIR cubre la necesidad de interoperabilidad | Fuera de alcance |

Notas para el README:

- La Ley 21.668 se publicó en el Diario Oficial el 28-05-2024 y modificó la Ley 20.584 para establecer la interoperabilidad de las fichas clínicas.
- La Ley 21.855, publicada el 23-11-2026, posterga al **15-10-2027** la entrada en vigencia de la Ley 21.719 (antes prevista para el 01-12-2026), sin cambiar sus principios ni obligaciones. Por eso el diseño sigue sus principios desde ya.
- La guía CL Core de HL7 Chile es una guía de implementación sobre FHIR R4 (con paquete también para R4B); su versión 2.0.0 está en etapa de ballot. Antes de implementar, revisar la versión publicada vigente y anotarla en el README.

### 22.2 Principios de diseño

1. El modelo interno (sección 7) sigue siendo la fuente de verdad; **todas** las reglas R1–R7 viven allí. FHIR es una vista.
2. Cada concepto interno tiene **un** mapeo FHIR definido en `app/fhir/mapeos.py` (tablas, no `if` dispersos).
3. Todo `CodeableConcept` incluye `coding` con `system`, `code` y `display`, y `text` en español.
4. Todo recurso lleva `identifier` con el ID de negocio (sistemas de 22.4.1) además del `id` lógico.
5. Fechas FHIR en ISO 8601 con offset; duraciones en minutos (`minutesDuration`).
6. Nada de inventar datos: si un elemento no tiene origen en los datos, se omite (no se rellena con valores ficticios nuevos).

### 22.3 Alcance de la fachada FHIR

- Base URL: `/api/fhir` (mismo origen; no requiere cambios en Caddy ni en el proxy).
- Interacciones: `read`, `search-type` y `capabilities`. **No** hay `create`, `update`, `patch`, `delete`, `history` ni `transaction`.
- Formato: solo JSON. Responde `Content-Type: application/fhir+json; charset=utf-8`. Acepta `Accept: application/json` o `application/fhir+json`; `_format=xml` → 406 con `OperationOutcome`.
- Exige la misma cabecera `X-Usuario-Id` que el resto de la API.

### 22.4 Mapeo del modelo interno a FHIR R4

#### 22.4.1 Sistemas (URIs) — `app/fhir/sistemas.py`

| Constante | URI | Uso |
|---|---|---|
| `SID_CITA` | `https://noshow.example.cl/fhir/sid/cita` | `Appointment.identifier` |
| `SID_PACIENTE` | `https://noshow.example.cl/fhir/sid/paciente` | `Patient.identifier` |
| `SID_PROFESIONAL` | `https://noshow.example.cl/fhir/sid/profesional` | `Practitioner.identifier` |
| `SID_BOX` | `https://noshow.example.cl/fhir/sid/box` | `Location.identifier` (valor `{centro_id}/{box}`) |
| `SID_CENTRO` | `https://noshow.example.cl/fhir/sid/centro` | `Organization.identifier` |
| `SID_DEIS` | `https://noshow.example.cl/fhir/sid/deis` | `Organization.identifier` (código DEIS inventado) |
| `SID_LISTA_ESPERA` | `https://noshow.example.cl/fhir/sid/lista-espera` | `ServiceRequest.identifier` |
| `CS_NT231_ESPECIALIDAD` | `https://noshow.example.cl/fhir/CodeSystem/nt231-especialidad` | especialidad |
| `CS_NT231_TIPO_CONSULTA` | `https://noshow.example.cl/fhir/CodeSystem/nt231-tipo-consulta` | tipo de consulta |
| `CS_NT231_TIPO_IDENTIFICADOR` | `https://noshow.example.cl/fhir/CodeSystem/nt231-tipo-identificador` | tipo de identificador |
| `CS_NT231_REGION` / `CS_NT231_COMUNA` | `https://noshow.example.cl/fhir/CodeSystem/nt231-region` / `-comuna` | dirección |
| `CS_ESTADO_CITA` | `https://noshow.example.cl/fhir/CodeSystem/estado-cita` | estado interno exacto (extensión) |
| `CS_ESTADO_OFERTA` | `https://noshow.example.cl/fhir/CodeSystem/estado-oferta` | `Task.businessStatus` |
| `CS_MOTIVO_CANCELACION` | `https://noshow.example.cl/fhir/CodeSystem/motivo-cancelacion` | `Appointment.cancelationReason` |
| `EXT_PRIORIDAD_CLINICA` | `https://noshow.example.cl/fhir/StructureDefinition/prioridad-clinica-lista-espera` | extensión en `ServiceRequest` |
| `EXT_ESTADO_CITA` | `https://noshow.example.cl/fhir/StructureDefinition/estado-cita-interno` | extensión en `Appointment` |
| `EXT_RIESGO` | `https://noshow.example.cl/fhir/StructureDefinition/riesgo-inasistencia` | extensión en `Appointment` (valueBoolean + conteo) |

Regla de sustitución: si la guía CL Core vigente o MINSAL publican un `system` canónico para un mismo catálogo (por ejemplo, especialidades o tipos de identificador) **y** sus códigos coinciden con los de `CODIGOS_N231.md`, usar ese URI en lugar del local y documentarlo. Si los códigos no coinciden, mantener el URI local. El dominio `noshow.example.cl` es deliberadamente ficticio.

#### 22.4.2 Recursos

| Concepto interno | Recurso FHIR | Mapeo obligatorio |
|---|---|---|
| `centro` | `Organization` (+ `Location` del centro) | `identifier` [SID_CENTRO, SID_DEIS]; `name`; `type` = prov (`http://terminology.hl7.org/CodeSystem/organization-type`); `address.state`/`district` con códigos NT N°231 en extensión `coding` o `text`; Location del centro con `managingOrganization` |
| box | `Location` | `id` = `{centro_id}-{box}`; `identifier` SID_BOX; `physicalType` = `ro` (room, `http://terminology.hl7.org/CodeSystem/location-physical-type`); `partOf` → Location del centro; `managingOrganization` → Organization |
| `profesional` | `Practitioner` + `PractitionerRole` | Practitioner: `identifier` SID_PROFESIONAL, sin nombre (no existe en los datos). PractitionerRole: `practitioner`, `organization`, `specialty` (NT N°231) |
| agenda de un profesional en un centro | `Schedule` | `id` = `{centro_id}-{profesional_id}`; `actor` [Practitioner, Location del centro]; `specialty`; `active=true` |
| `paciente` | `Patient` | `identifier`: `system` SID_PACIENTE, `value` = `paciente_id`, `type.coding` con el tipo de identificador NT N°231 (si existe). Sin nombre, RUN, sexo ni fecha de nacimiento (no existen en los datos ficticios) |
| `cita` | `Appointment` | ver tabla de estados abajo; `identifier` SID_CITA; `start`/`end`/`minutesDuration`; `specialty` (NT N°231); `appointmentType`.`text` + `serviceType` con tipo de consulta NT N°231; `participant`: Patient, Practitioner, Location (box), cada uno con `required=required` y su `status`; `cancelationReason` (solo `cancelled`); `created` (si se conoce); `slot` y `basedOn` (solo citas recuperadas); extensiones EXT_ESTADO_CITA y EXT_RIESGO |
| `cupo` | `Slot` | `schedule` → Schedule; `start`/`end`; `specialty`; `status` según tabla; `comment` = «Liberado por cancelación de {cita_origen_id}» |
| `lista_espera` | `ServiceRequest` | `identifier` SID_LISTA_ESPERA; `status` = `active` (activa) / `completed` (asignada); `intent=order`; `subject` → Patient; `authoredOn` = `fecha_ingreso`; `performerType` = especialidad NT N°231; `locationReference` → Location del centro; `priority` según tabla; extensión EXT_PRIORIDAD_CLINICA con el valor exacto |
| `oferta` | `Task` | `identifier` = `oferta_id`; `status` + `businessStatus` según tabla; `intent=proposal`; `code.text` = «Oferta de cupo liberado»; `focus` → Slot; `for` → Patient; `basedOn` → ServiceRequest; `authoredOn` = `ofrecida_en`; `lastModified` = `respondida_en`; `description` = `motivo`; `note` = observación; `requester.display` = nombre del usuario |
| `historial_estado_cita` | `Provenance` | Opcional: no se expone en la fachada (se consulta por la API propia) |
| `evento_auditoria` | `AuditEvent` | ver 22.7 |

Tabla de estados de cita (`app/fhir/mapeos.py`):

| Estado interno | `Appointment.status` | `participant[Patient].status` |
|---|---|---|
| `agendada` | `pending` | `needs-action` |
| `confirmada` | `booked` | `accepted` |
| `llego` | `arrived` | `accepted` |
| `atendida` | `fulfilled` | `accepted` |
| `cancelada` | `cancelled` | `declined` |
| `no_asistio` | `noshow` | `accepted` |

La cadena R1 (`agendada → confirmada → llego → atendida`) corresponde exactamente al ciclo FHIR `pending → booked → arrived → fulfilled`. Este paralelismo se explica en el README.

Tabla de estados de cupo → `Slot.status`:

| Cupo | Slot |
|---|---|
| `disponible` | `free` |
| `ofreciendo` | `busy-tentative` |
| `sin_candidatos` | `free` |
| `recuperado` | `busy` |
| `expirado` | `busy-unavailable` |

Tabla de respuestas de oferta → `Task`:

| Oferta | `Task.status` | `businessStatus.coding.code` |
|---|---|---|
| `pendiente` | `requested` | `pendiente` |
| `acepta` | `completed` | `acepta` |
| `rechaza` | `rejected` | `rechaza` |
| `no_contesta` | `failed` | `no_contesta` |
| `expirada` | `cancelled` | `expirada` |

Prioridad de lista de espera → `ServiceRequest.priority`: `Alta → urgent`, `Media → routine`, `Baja → routine`. Como FHIR no distingue Media de Baja, el valor exacto va siempre en EXT_PRIORIDAD_CLINICA (`valueCoding` con `Alta|Media|Baja`). El orden R3 **no** se calcula desde `priority` FHIR.

### 22.5 Endpoints FHIR

| Método y ruta | Parámetros de búsqueda soportados | Respuesta |
|---|---|---|
| `GET /api/fhir/metadata` | — | `CapabilityStatement` (`fhirVersion` `4.0.1`, `format` `json`, `kind` `instance`, recursos e interacciones de esta tabla, `software.name` `noshow`) |
| `GET /api/fhir/Appointment` | `date` (`eq`, `ge`, `le` sobre `start`, admite `YYYY-MM-DD`), `status`, `patient`, `practitioner`, `location`, `specialty`, `_count`, `_offset` | `Bundle` searchset |
| `GET /api/fhir/Appointment/{id}` | — | `Appointment` |
| `GET /api/fhir/Slot` | `schedule`, `status`, `start` (`ge`/`le`), `specialty` | `Bundle` |
| `GET /api/fhir/Slot/{id}` | — | `Slot` |
| `GET /api/fhir/Schedule`, `/{id}` | `actor`, `specialty` | `Bundle` / `Schedule` |
| `GET /api/fhir/Patient/{id}` y `Patient?identifier=` | `identifier` (`system|value`) | `Patient` / `Bundle` |
| `GET /api/fhir/Practitioner/{id}`, `PractitionerRole?practitioner=&specialty=` | — | recurso / `Bundle` |
| `GET /api/fhir/Organization`, `/{id}` | — | `Bundle` / `Organization` |
| `GET /api/fhir/Location`, `/{id}` | `organization`, `partof` | `Bundle` / `Location` |
| `GET /api/fhir/ServiceRequest` | `patient`, `status`, `performer-type`, `_sort` (solo `authored`) | `Bundle` |
| `GET /api/fhir/Task` | `focus`, `patient`, `status`, `authored-on` | `Bundle` |
| `GET /api/fhir/AuditEvent` (solo jefa) | `date`, `agent`, `entity`, `action` | `Bundle` |

Reglas comunes:

- `Bundle.type = searchset`, `total` exacto, `link` `self` y `next` (paginación por `_count` default 50, máximo 200, y `_offset`), `entry.fullUrl` absoluto, `entry.search.mode = match`.
- Las referencias usan la forma relativa `Tipo/id`.
- Errores: `OperationOutcome` con `issue.severity`, `issue.code` (`not-found`, `not-supported`, `invalid`, `forbidden`, `security`) y `diagnostics` en español. Códigos HTTP: 400, 401, 403, 404, 405, 406.
- Parámetro desconocido → 400 `not-supported` (comportamiento estricto, sin ignorar en silencio).
- `GET /api/fhir/Appointment` llama antes a `expirar_vencidos()` (igual que la agenda).

### 22.6 CL Core: regla de alineamiento y declaración

- Implementar los elementos de CL Core que existen en los datos: identificadores de paciente con tipo de documento, especialidades del prestador, organización con identificador de establecimiento, ubicación con `partOf`.
- Los datos ficticios no traen nombre, RUN, sexo, fecha de nacimiento ni dirección de pacientes, que CL Core suele requerir o marcar como *Must Support*. Por eso **no** se agrega `meta.profile` de CL Core por defecto.
- Si `make fhir-validate` se configura con el paquete de CL Core y un tipo de recurso pasa la validación sin errores, solo entonces se agrega el `meta.profile` de ese tipo. Documentar el resultado en el README como «Brechas frente a CL Core».

### 22.7 Auditoría (enfoque IHE ATNA / FHIR AuditEvent)

- `middleware_auditoria.py` registra **un** evento por cada request a `/api/*`, incluidas las respuestas de error. Exclusiones: `GET /api/salud`, `GET /api/sistema/reloj`, `GET /api/usuarios`, `GET /api/catalogos`.
- El evento se escribe en una **transacción separada** de la del caso de uso, para que también quede registrado cuando el caso de uso falla y hace rollback.
- Mapeo de acción: `GET` → `R` (`read` si la ruta tiene id, si no `search-type`); `POST` que crea → `C` (`create`); `POST` de transición o respuesta → `U` (`update`); `PUT` → `U`; otras → `E` (`operation`).
- `resultado`: 2xx → 0 (éxito); 4xx → 4 (fallo menor); 5xx → 8 (fallo grave).
- `entidades`: los servicios agregan en `request.state.entidades_auditoria` los recursos tocados o expuestos (al menos cada `Patient` cuyos datos aparecen en la respuesta, y la `Appointment`/`Slot`/`Task` modificada). Máximo 500; si hay más, `entidades_truncadas=true`.
- `ruta` = plantilla de ruta (`/api/citas/{cita_id}/transiciones`), **nunca** la query string ni el cuerpo.
- Conversión a FHIR `AuditEvent`: `type` = `rest` (`http://terminology.hl7.org/CodeSystem/audit-event-type`); `subtype` = interacción (`http://hl7.org/fhir/restful-interaction`); `action`; `recorded` = `registrado_en`; `outcome` = `resultado`; `agent[0]` con `who.identifier` = `usuario_id`, `who.display` = nombre, `requestor=true`, `network.address` = IP; `source.observer.display` = `noshow-api`; `entity[].what` = referencias de `entidades`.
- La tabla es append-only (trigger). No existe endpoint para borrar ni editar eventos.

### 22.8 Privacidad y seguridad (checklist obligatorio en el README)

| # | Control | Implementación |
|---|---|---|
| P1 | Minimización | Solo los datos del enunciado; sin nombres, RUN, teléfonos ni información clínica. Ningún campo de texto libre pide datos clínicos (la observación muestra la ayuda «No registrar información clínica»). |
| P2 | Control de acceso por rol | Matriz de 10.2 y 10.12, aplicada en el backend (no solo ocultando botones). |
| P3 | Trazabilidad | `evento_auditoria`, `historial_estado_cita` y `oferta`, todas append-only a nivel de BD. |
| P4 | Cifrado en tránsito | HTTPS obligatorio en producción (Caddy con redirección 80→443 y cabecera HSTS). |
| P5 | Cifrado en reposo | Disco persistente de GCP (cifrado por defecto); respaldos `pg_dump` con permisos `600`. |
| P6 | Sin datos personales en URLs ni logs | Logs de aplicación sin cuerpos de request/response; la auditoría guarda la ruta sin query string. Los `paciente_id` son seudónimos ficticios. |
| P7 | Secretos | Contraseñas solo en `.env.prod` (fuera de git, permisos `600`); `.env.example` sin secretos reales. |
| P8 | Cabeceras de seguridad | En Caddy: `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY`, `Content-Security-Policy` restrictiva para la SPA. |
| P9 | Base de datos no expuesta | PostgreSQL sin puerto publicado en producción; usuario de aplicación sin privilegios de superusuario. |
| P10 | Limitación declarada | Sin autenticación real (fuera de alcance según el enunciado). El README debe decir explícitamente que un uso con datos reales exigiría autenticación fuerte (p. ej., OAuth2/OIDC o SMART on FHIR), gestión de consentimiento y evaluación de impacto. |
