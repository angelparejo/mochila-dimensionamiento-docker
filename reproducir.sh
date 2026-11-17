#!/usr/bin/env bash
# Uso: bash reproducir.sh [piloto|parte2|rapido]
set -euo pipefail
MODO="${1:-piloto}"

echo "== 1. Pruebas"
python -m pytest -q

echo "== 2. Ambiente"
python -m experiments.entorno --modo "$MODO"

echo "== 3. Medición ($MODO)"
python -m experiments.benchmark --modo "$MODO"

echo "== 4. Análisis"
python -m experiments.analizar --modo "$MODO"

echo "== 5. Gráficas"
python -m experiments.graficar --modo "$MODO"

echo "== 6. Verificación"
if [ -f "experiments/referencia/$MODO.json" ]; then
  python -m experiments.verificar --modo "$MODO"
else
  echo "Sin referencia para $MODO; se omite (créala con: python -m experiments.verificar --modo $MODO --crear-referencia)"
fi
echo "Listo. Resultados en experiments/resultados/$MODO/"
