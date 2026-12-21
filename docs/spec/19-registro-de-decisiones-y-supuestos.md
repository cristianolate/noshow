## 19. Registro de decisiones y supuestos

| # | Decisión | Justificación |
|---|---|---|
| D1 | Cadena lineal estricta; no existe `agendada → llego` | Lectura literal de R1 («cualquier otro cambio se rechaza») |
| D2 | Exactamente 60 min de anticipación libera cupo | R2 dice «60 minutos o más» |
| D3 | Desempate final de R3 por `paciente_id` ascendente | Orden determinista y reproducible; el enunciado no lo define |
| D4 | El riesgo no altera el orden de la lista de espera | R3 define el orden de forma exclusiva; el riesgo solo informa |
| D5 | Se ofrece siempre al primer elegible; la secretaria no puede saltarse a nadie | R3/R5 y trazabilidad |
| D6 | Al rechazar/no contestar se crea automáticamente la siguiente oferta | R5 «el cupo pasa a la siguiente» y CA2 |
| D7 | R4 «otra cita a esa hora» = solape de intervalos con cita en estado ocupante, en cualquier centro | Interpretación natural de la regla |
| D8 | Excluir de un cupo a quien tiene oferta pendiente en un cupo simultáneo | Evita ofrecer dos horas a la vez; no contradice ninguna regla |
| D9 | Cita recuperada nace en `confirmada` | La persona confirmó por teléfono al aceptar |
| D10 | Ventana R7 inclusiva [ref−90, ref], unión de historial y citas, sin duplicar el mismo día | R7 + evitar doble conteo |
| D11 | Fecha de referencia = fecha del reloj del sistema (inicial 16-12-2026) | LEEME + demo coherente |
| D12 | Reloj simulado editable en demo | Dataset fechado en dic-2026; permite probar R2 y R7 |
| D13 | Citas canceladas importadas no generan cupo | No se conoce el momento de cancelación |
| D14 | Filas que violan R6 en la importación se rechazan y reportan | R6 se cumple también sobre datos de origen |
| D15 | Ofertas y historial de estados inmutables a nivel de BD (triggers) | R5 «no se puede borrar» reforzado más allá de la API |
| D16 | `no_asistio` no exige que la hora haya pasado en el backend (solo ayuda visual en UI) | No es una regla explícita; evita rechazar casos válidos |
| D17 | Panel solo para jefa; operaciones solo para secretaria | Roles del enunciado |
| D18 | e2-micro Always Free + Docker Compose en lugar de Cloud Run + Cloud SQL | Requisito de «capa más económica» |
| D19 | SQLAlchemy síncrono | Simplicidad de MVP; carga baja |
| D20 | Sin pandas: `csv` de la stdlib | Volumen pequeño, imagen más liviana |
| D21 | FHIR como **fachada de solo lectura** sobre el modelo relacional, no como modelo de persistencia | Mantiene el MVP simple y las reglas R1–R7 en un solo lugar; FHIR queda como interfaz de interoperabilidad |
| D22 | Lista de espera → `ServiceRequest` (no `Appointment` con `status=waitlist`) | Una Appointment `waitlist` sin `start/end` viola la invariante de FHIR R4 que solo permite omitirlos en `proposed`/`cancelled` |
| D23 | Oferta de cupo → `Task` | Sus estados (requested/completed/rejected/failed/cancelled) representan 1:1 el ciclo de la oferta |
| D24 | `meta.profile` de CL Core solo si el validador oficial lo confirma | No declarar una conformidad que no se haya verificado |
| D25 | Auditoría registra hora real del servidor además del reloj simulado | Un registro de auditoría no puede depender de un reloj editable |

---

