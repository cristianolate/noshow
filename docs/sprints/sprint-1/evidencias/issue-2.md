# Issue #2 — [S1-01] Andamiaje del repositorio para el frontend

## Qué se hizo
- `.editorconfig` (UTF-8, LF, 2 espacios; 4 en Python; `data/` sin normalizar; `.ps1` en CRLF).
- Docstrings en los objetivos `front-install`, `front`, `test-front` y `build-front` para que `ayuda` los describa.
- README: requisitos (Node, npm, Chrome) y comandos `tareas.py` del frontend.

## Archivos
`.editorconfig`, `README.md`, `scripts/tareas.py`.

## Pruebas
Manual en Git Bash: `python scripts/tareas.py ayuda` lista los cuatro objetivos front con descripción. Resultado: OK.

## Decisiones
Ninguna nueva.

Resumen para cierre: Andamiaje listo: `.editorconfig`, objetivos front documentados en `tareas.py` y README mínimo. `python scripts/tareas.py ayuda` lista los cuatro objetivos front en Git Bash.
