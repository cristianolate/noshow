# Evidencia #54 (S3-06): fhir-validate (H14)

## Qué se hizo
- `scripts/fhir_validar.py` + objetivo `fhir-validate` en `scripts/tareas.py`: descarga con caché el validador HL7 (v7.0.10), exporta un recurso por tipo desde `/api/fhir`, valida contra FHIR 4.0.1 (CL Core opcional con `FHIR_IG`) y anota errores/advertencias por tipo en `build/fhir/resultado.md`.
- `Makefile` delgado (D112) con los objetivos de `tareas.py`.
- Job `fhir-validate` en `.github/workflows/ci.yml` (Java 17, API real, artefacto `fhir-validate` + resumen en la ejecución).
- Pruebas estáticas en `backend/tests/test_despliegue.py` (Makefile delega, job con Java 17).

## Pruebas
- `pytest tests/test_despliegue.py`: 8 passed. ruff check/format: OK.
- Ejecución local real (Java 17.0.14, Windows): `python scripts/tareas.py fhir-validate` terminó OK. Resultado FHIR 4.0.1 base:
  Appointment 2 err/3 adv · ServiceRequest 1 err/2 adv · AuditEvent, Location, Organization, Patient, Practitioner, PractitionerRole, Schedule, Slot, Task 0 errores.
  Los 3 errores son extensiones propias (`noshow.example.cl/...`) desconocidas para el validador base: brecha a documentar en el README (S3-07). Sin CL Core, ningún `meta.profile`.
- CI: pendiente de la primera ejecución en GitHub.

## Decisiones
D117 (en `docs/DECISIONES.md`).

## Commits
Ver `git log` (feat(fhir) Refs #54).

Resumen para cierre: fhir-validate disponible en tareas.py y como job de CI con Java 17. El resultado local tiene 3 errores en extensiones propias, documentados como brecha frente a CL Core.
