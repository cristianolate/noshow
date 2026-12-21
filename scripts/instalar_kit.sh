#!/usr/bin/env bash
# Prepara el repositorio noshow para trabajar con el kit (ejecutar UNA vez, en Git Bash, desde la raíz del repo).
set -euo pipefail

echo "== Verificando herramientas =="
for h in git python gh node npm psql; do
  if command -v "$h" >/dev/null 2>&1; then echo "  ok  $h"; else echo "  FALTA $h"; fi
done
python --version
node --version || true
psql --version || echo "  (psql no está en el PATH: agrega C:\\Program Files\\PostgreSQL\\<versión>\\bin)"

echo "== Git =="
git rev-parse --is-inside-work-tree >/dev/null || { echo "Ejecuta este script dentro del repo clonado"; exit 1; }
git config core.autocrlf false      # el repo usa LF (ver .gitattributes)
git config pull.rebase false
echo "  remoto: $(git remote get-url origin)"

echo "== GitHub CLI =="
gh auth status || { echo "Ejecuta 'gh auth login' y vuelve a correr este script"; exit 1; }
python scripts/gh_issues.py etiquetas

echo "== Archivos de registro del proceso =="
mkdir -p docs/proceso .logs
touch docs/proceso/prompts.jsonl docs/proceso/cambios.jsonl

echo "== Especificación dividida =="
python scripts/dividir_spec.py

echo "== Prueba de hooks =="
echo '{"tool_name":"Read","tool_input":{"file_path":"frontend/node_modules/x.js"}}' \
  | python .claude/hooks/guardia.py && echo "  ERROR: guardia no bloqueó" || echo "  ok  guardia bloquea lecturas pesadas"

cat <<'EOF'

Listo. Pasos manuales recomendados:
 1. Proteger main en GitHub: Settings > Branches > Add rule "main" > Require a pull request before merging.
 2. Copiar .env.example a .env y completar credenciales de PostgreSQL local (nunca se versiona).
 3. git add -A && git commit -m "chore: kit de desarrollo con Claude Code" && git push   (este primer commit va a main)
 4. Abrir VS Code en la carpeta, abrir Claude Code y seguir README-KIT.md (Sprint 1).
EOF
