# Atajos para quien tenga make (Linux, macOS, WSL). En Windows sin make: bash run_all.sh
.PHONY: all p1 pruebas agente medicion panel panel-local
all p1: ; bash run_all.sh
pruebas: ; python -m pytest -q
agente: ; python -m agent auditar
medicion: ; python -m experiments.entorno --modo rapido && python -m experiments.benchmark --modo rapido && python -m experiments.analizar --modo rapido && python -m experiments.graficar --modo rapido
panel: ; docker compose up --build
panel-local: ; bash ver_panel.sh
