# Sprint 3 — Documentación, despliegue en GCP y CI/CD

Rama: `sprint-3-docs-deploy` · Milestone: «Sprint 3 — Docs y despliegue» · Etiqueta: `sprint-3`

## Objetivo
URL pública HTTPS en la capa más económica de GCP (e2-micro Always Free), CI/CD con GitHub Actions y README completo según §17.

## Secciones de la spec a leer
§14.7, §15, §16, §17, §20, §21, §22.1, §22.8. Más `docs/DECISIONES.md`, `docs/HALLAZGOS.md`, `docs/proceso/BITACORA.md`.

## Backlog sugerido
| Clave | Issue | Criterio de término | Modelo |
|---|---|---|---|
| S3-01 | `backend/Dockerfile`, `docker-compose.prod.yml`, `deploy/Caddyfile` (§16.2) | Construye en CI (no se requiere Docker local) | Sonnet |
| S3-02 | `deploy/setup-vm.sh` y `deploy/DESPLIEGUE.md` con comandos exactos `gcloud` (§16.3) | Revisados por el usuario antes de ejecutar | Sonnet |
| S3-03 | CI en GitHub Actions: lint (ruff, eslint), pruebas backend con servicio `postgres:15`, pruebas y build del frontend; en PR y push | Check verde obligatorio en PR | Sonnet |
| S3-04 | CD: al fusionar en `main`, build del front en Actions, copia de `www` y despliegue en la VM por SSH; autenticación con Workload Identity Federation (sin llaves JSON) o, como alternativa, llave SSH en secreto de GitHub | Despliegue reproducible; secretos fuera del repo | Sonnet |
| S3-05 | `fhir-validate` en CI (Java 17 en el runner) — H14 | Resultado anotado | Sonnet |
| S3-06 | Ejecución del despliegue (el **usuario** crea los recursos GCP con los comandos de S3-02) e importación de datos | `https://<ip>.sslip.io/api/salud` ok | Usuario + Sonnet |
| S3-07 | README §17 completo (incluye tabla R1–R7, CA, decisiones, qué quedó fuera, estándares, 5.000 personas con números medidos, uso de IA desde `BITACORA.md`) | Revisión del usuario | **Haiku** |
| S3-08 | Verificación de afirmaciones normativas (H13) y checklist de privacidad §22.8 | Fuentes citadas | Sonnet (búsqueda) + Haiku (redacción) |
| S3-09 | Verificación final: guion de demo en la URL pública, matriz de trazabilidad §21 | Evidencia (capturas/GIF) en el PR | Sonnet |

## Costos y seguridad (a presentar en la planificación)
- Confirmar condiciones vigentes del nivel Always Free antes de crear recursos (región `us-central1`, disco pd-standard ≤ 30 GB, una e2-micro).
- Crear alerta de presupuesto en la cuenta de facturación (p. ej., USD 1) para detectar cobros.
- GitHub Actions es gratuito en repositorios públicos; si el repo es privado, revisar minutos incluidos.
- Pasos que crean recursos o cobran: los ejecuta el usuario, no Claude.
