#!/usr/bin/env bash
# Sirve el panel de Lupa 0/1 sin Docker, solo lectura, en http://localhost:8080
set -euo pipefail
cd "$(dirname "$0")"
[ -f experiments/resultados/panel.json ] || { echo "Primero corre: bash run_all.sh"; exit 1; }
SITIO="$(mktemp -d)"
ln -s "$PWD/panel/index.html" "$SITIO/index.html"
ln -s "$PWD/experiments/resultados" "$SITIO/resultados"
ln -s "$PWD/logs" "$SITIO/logs"
echo "Panel en http://localhost:8080  (Ctrl+C para detener)"
python -m http.server "${PUERTO:-8080}" --bind 127.0.0.1 --directory "$SITIO"
