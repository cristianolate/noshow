## 17. README requerido

`README.md` en español con estas secciones, en este orden:

1. **Qué es** (2–3 líneas) y **URL desplegada**.
2. **Cómo ejecutar** (local rápido, prod-like, pruebas, rendimiento).
3. **Guion de demo** (sección 14.7).
4. **Cómo se cumplen las reglas** (tabla R1–R7 → archivo/función → prueba).
5. **Criterios de aceptación** (CA1–CA5 → test).
6. **Decisiones** (incluir todas las de la sección 19 + las de la verificación de datos 6.2).
7. **Qué dejé fuera** (sección 2.4 + cualquier recorte).
7 bis. **Estándares de salud**: tabla 22.1 con el estado de cada estándar (implementado / alineado / fuera de alcance), tabla de mapeo a FHIR (22.4), ejemplos de `curl` a `/api/fhir/*`, resultado de `make fhir-validate` y brechas conocidas frente a CL Core.
8. **Pregunta de defensa: 5.000 personas** (sección 20, con resultado medido de `make test-perf`).
9. **Uso y validación de la IA**: qué se generó con Claude Code, qué se revisó manualmente, cómo se validó (pruebas que fallaban antes de implementar, revisión de SQL con `EXPLAIN`, verificación contra `ejemplos_aceptacion.json`, revisión de cada regla contra el enunciado), errores de la IA detectados y corregidos.
10. **Datos**: aviso de datos 100 % ficticios y fecha de referencia 16-12-2026.

---

