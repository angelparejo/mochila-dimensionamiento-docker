"""Fase 2: lee con docker inspect los límites aplicados y comprueba que su suma no supere W."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from extras.fase2.dimensionar import CARPETA


def docker(*args):
    return subprocess.run(["docker", *args], check=True, capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--servicios", default=CARPETA / "servicios.json", type=Path)
    ap.add_argument("--compose", default=CARPETA / "docker-compose.yml", type=Path)
    args = ap.parse_args()

    host = json.loads(args.servicios.read_text())["host"]
    W = host["ram_fisica_mb"] - host["reserva_sistema_mb"]

    ids = docker("compose", "-f", str(args.compose), "ps", "-q").split()
    if not ids:
        sys.exit("No hay contenedores corriendo. Ejecuta primero: docker compose -f fase2/docker-compose.yml up -d")
    info = json.loads(docker("inspect", *ids))

    total = 0
    print(f"{'contenedor':40} {'memoria (MB)':>12} {'cpus':>6}  estado")
    for c in info:
        mem = c["HostConfig"]["Memory"] // (1024 * 1024)
        cpus = c["HostConfig"]["NanoCpus"] / 1e9
        total += mem
        print(f"{c['Name'].lstrip('/'):40} {mem:12} {cpus:6.2f}  {c['State']['Status']}")
        if mem == 0:
            sys.exit(f"{c['Name']} no tiene límite de memoria aplicado")

    print(f"\nSuma de límites: {total} MB | W = {W} MB")
    if total > W:
        sys.exit("FALLA: la suma de límites supera W")
    print("CORRECTO: la suma de límites aplicados por Docker Engine no supera W")


if __name__ == "__main__":
    main()
