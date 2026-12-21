## 2. Alcance

### 2.1 Obligatorio (historias de usuario)

| ID | Historia | Sección |
|---|---|---|
| HU1 | Secretaria ve la agenda del día por profesional y box, con estado de cada cita | 10.4, 11.4 |
| HU2 | Secretaria registra que alguien llegó, no asistió o canceló | 8.1, 10.5 |
| HU3 | Al liberarse un cupo, secretaria ve a quién ofrecerlo primero y por qué | 8.3–8.4, 10.7 |
| HU4 | Secretaria registra aceptó / rechazó / no contestó y pasa a la siguiente | 8.5, 10.8–10.9 |
| HU5 | Jefa ve cupos liberados, recuperados e historial de ofertas | 12, 10.10–10.11 |

### 2.2 «Suma si…» (TODO es obligatorio en este proyecto)

| ID | Ítem | Sección |
|---|---|---|
| S1 | Panel de la jefa con cupos liberados y recuperados | 12 |
| S2 | Recordatorios priorizados según riesgo de inasistencia | 13 |
| S3 | Uso en el modelo de los códigos oficiales de especialidad de la Norma Técnica N°231 | 6.3, 7 |
| S4 | URL desplegada para probar | 16 |

### 2.2 bis Requisito adicional del cliente: estándares de salud

| ID | Ítem | Sección |
|---|---|---|
| E1 | Fachada **HL7 FHIR R4** de solo lectura (Appointment, Slot, Schedule, Patient, Practitioner, PractitionerRole, Organization, Location, ServiceRequest, Task, AuditEvent) con mapeo explícito del modelo interno | 22.3–22.5 |
| E2 | Alineamiento con la **Guía de Implementación CL Core (HL7 Chile)** en lo que los datos permitan, sin declarar conformidad no verificada | 22.2, 22.6 |
| E3 | Terminología oficial **NT N°231 (MINSAL)** en todos los `CodeableConcept` de especialidad, tipo de consulta, tipo de identificador, región y comuna | 6.3, 22.4 |
| E4 | **Registro de auditoría** inmutable de accesos y cambios, compatible con FHIR AuditEvent (enfoque IHE ATNA) | 22.7 |
| E5 | Controles de **privacidad y seguridad** acordes al marco legal chileno de datos de salud | 22.8 |

### 2.3 Entregables obligatorios

1. Aplicación con interfaz (frontend) y API (backend).
2. Pruebas de las transiciones de estado y de la regla de la lista de espera (más las de la sección 14).
3. `README.md` con: cómo ejecutar, decisiones, qué quedó fuera, cómo se usó y validó la IA (sección 17).

### 2.4 Fuera de alcance (NO implementar)

- Login real: el usuario **elige su nombre de una lista** (sección 10.2). Sin contraseñas, sin JWT.
- Envío real de llamadas, SMS, WhatsApp o correos. Las llamadas/recordatorios solo se **registran**.
- Integración con ficha clínica.
- Creación/edición de pacientes, profesionales, boxes o de la lista de espera desde la UI (vienen de la importación).
- Agendamiento de citas nuevas desde la UI **excepto** la cita que se crea automáticamente al aceptar una oferta (sección 8.5).
- Escritura vía FHIR (create/update/delete), operaciones `$book`/`$find`, SMART on FHIR/OAuth2, mensajería HL7 v2 (SIU) y conectividad con servidores FHIR externos. La fachada FHIR es **solo lectura** (sección 22).
- Certificación formal de conformidad con perfiles CL Core (ver regla de `meta.profile` en 22.6).

---

