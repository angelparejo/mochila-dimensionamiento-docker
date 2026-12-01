"""Fase 1: resuelve la mochila con fase2/servicios.json y escribe fase2/docker-compose.yml. W = RAM física - reserva."""

import argparse
import json
from pathlib import Path

from algorithms.knapsack import mochila_pd, voraz_densidad, voraz_valor

CARPETA = Path(__file__).parent
ALGORITMOS = {"pd": mochila_pd, "densidad": voraz_densidad, "valor": voraz_valor}


def dimensionar(config, algoritmo="pd"):
    host = config["host"]
    W = host["ram_fisica_mb"] - host["reserva_sistema_mb"]
    servicios = config["servicios"]
    w = [s["memoria_mb"] for s in servicios]
    v = [s["criticidad"] for s in servicios]
    V, S = ALGORITMOS[algoritmo](w, v, W)
    elegidos = [servicios[i] for i in S]
    excluidos = [s for i, s in enumerate(servicios) if i not in S]
    return W, V, elegidos, excluidos


def compose_yaml(config, W, V, algoritmo, elegidos, excluidos):
    usados = sum(s["memoria_mb"] for s in elegidos)
    L = [
        "# Generado por fase2/dimensionar.py. No editar a mano.",
        f"# Algoritmo: {algoritmo} | W = {W} MB | memoria usada = {usados} MB | criticidad = {V}",
        f"# Excluidos: {', '.join(s['nombre'] for s in excluidos) or 'ninguno'}",
        "name: dimensionamiento",
        "services:",
    ]
    for s in elegidos:
        L += [
            f"  {s['nombre']}:",
            f"    image: {config['imagen']}",
            '    command: ["sleep", "infinity"]',
            "    labels:",
            f'      criticidad: "{s["criticidad"]}"',
            "    deploy:",
            "      resources:",
            "        limits:",
            f"          memory: {s['memoria_mb']}M",
            f'          cpus: "{s["cpus"]:.2f}"',
        ]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--servicios", default=CARPETA / "servicios.json", type=Path)
    ap.add_argument("--algoritmo", choices=list(ALGORITMOS), default="pd")
    ap.add_argument("--salida", default=CARPETA / "docker-compose.yml", type=Path)
    args = ap.parse_args()

    config = json.loads(args.servicios.read_text())
    W, V, elegidos, excluidos = dimensionar(config, args.algoritmo)
    args.salida.write_text(compose_yaml(config, W, V, args.algoritmo, elegidos, excluidos))

    usados = sum(s["memoria_mb"] for s in elegidos)
    print(f"W = {W} MB | algoritmo = {args.algoritmo}")
    print(f"Elegidos ({usados} MB, criticidad {V}): {', '.join(s['nombre'] for s in elegidos)}")
    print(f"Excluidos: {', '.join(s['nombre'] for s in excluidos) or 'ninguno'}")
    print(f"Archivo escrito: {args.salida}")


if __name__ == "__main__":
    main()
