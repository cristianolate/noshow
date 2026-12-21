# noshow — Cupos que no se pierden

Herramienta web para la agenda ambulatoria: registra estados de citas, recupera cupos liberados ofreciéndolos en orden a la lista de espera y entrega un panel a la jefa del centro. **Datos 100 % ficticios** (fecha de referencia 16-12-2026).

> Este README se completa sprint a sprint con `/documentar` (estructura de la sección 17 de `ESPECIFICACION.md`).
> Para trabajar en el proyecto con Claude Code, ver [`README-KIT.md`](README-KIT.md).

## Estado
Ver `docs/sprints/ESTADO.md`.

## Frontend: requisitos y comandos
Requisitos (Windows 10 + Git Bash, sin `make`, sin Docker): Node.js LTS (con npm), Python 3.11 y Google Chrome (para las pruebas con ChromeHeadless).

Todos los comandos se ejecutan desde la raíz del repositorio:

| Comando | Qué hace |
|---|---|
| `python scripts/tareas.py ayuda` | Lista los objetivos disponibles |
| `python scripts/tareas.py front-install` | Instala dependencias (`npm ci`) |
| `python scripts/tareas.py front` | Levanta el frontend en desarrollo |
| `python scripts/tareas.py test-front` | Corre las pruebas (ChromeHeadless) |
| `python scripts/tareas.py build-front` | Compila para producción |
