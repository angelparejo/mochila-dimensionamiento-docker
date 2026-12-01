#!/usr/bin/env bash
# Lupa 0/1 · comando único (Producto 1). Reproduce pruebas, ciclo del agente y medición preliminar.
# Uso: bash run_all.sh          (en Docker: docker compose up --build)
set -euo pipefail
cd "$(dirname "$0")"

echo "== 1. Pruebas (pytest + Hypothesis + validadores con pruebas negativas + mutantes)"
python -m pytest -q

echo "== 2. Registros de IA (logs/ia): formato y huellas"
python -m agent.ia_importar || echo "AVISO: hay registros de IA con campos por completar"

echo "== 3. Ciclo del agente: proponer -> ejecutar -> verificar -> corregir"
python -m agent auditar

echo "== 4. Medición preliminar (modo rápido: 3 tamaños, 3 instancias, 5 repeticiones)"
python -m experiments.entorno --modo rapido
python -m experiments.benchmark --modo rapido
python -m experiments.analizar --modo rapido
python -m experiments.graficar --modo rapido

echo
echo "Listo."
echo "  Matriz de detección:  experiments/resultados/deteccion/matriz.md"
echo "  Registro del agente:  logs/agent.jsonl"
echo "  Medición preliminar:  experiments/resultados/rapido/"
echo "  Panel (Lupa 0/1):     experiments/resultados/panel.json  ->  docker compose up  ->  http://localhost:8080"
