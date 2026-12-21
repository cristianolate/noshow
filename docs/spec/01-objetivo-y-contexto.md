## 1. Objetivo y contexto

Herramienta web para la **secretaria de admisión** de un centro médico ambulatorio ficticio que permite:

- ver la agenda del día por profesional y por box, con el estado de cada cita;
- registrar llegada, inasistencia, cancelación, etc., respetando una máquina de estados estricta;
- cuando se libera un cupo, saber **a quién ofrecérselo primero y por qué**, registrar la respuesta (aceptó / rechazó / no contestó) y pasar automáticamente a la siguiente persona;
- dejar **registro inmutable** de cada oferta.

Y para la **jefa del centro**: un panel con cupos liberados, recuperados, causas de pérdida e historial de ofertas.

Contexto del problema: se pierde ~1 de cada 5 horas de consulta; la lista de espera supera 6 semanas; hoy no hay orden ni registro de ofertas.

Todos los datos son **100 % ficticios**. Fecha de referencia oficial del dataset: **16-12-2026**. Zona horaria: **America/Santiago**.

---

