"""Registra el ambiente de medición en resultados/<modo>/entorno.json."""

import argparse
import json
import os
import platform
import sys
from datetime import datetime
from pathlib import Path


def _cpu():
    try:
        for linea in Path("/proc/cpuinfo").read_text().splitlines():
            if linea.startswith("model name"):
                return linea.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or platform.machine()


def _ram_gb():
    try:
        for linea in Path("/proc/meminfo").read_text().splitlines():
            if linea.startswith("MemTotal"):
                return round(int(linea.split()[1]) / 1024 / 1024, 1)
    except OSError:
        pass
    try:
        return round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024**3, 1)
    except (ValueError, OSError, AttributeError):
        return None


def entorno():
    return {
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "cpu": _cpu(),
        "nucleos": os.cpu_count(),
        "ram_gb": _ram_gb(),
        "sistema": platform.platform(),
        "python": sys.version.split()[0],
        "implementacion": platform.python_implementation(),
        "en_docker": Path("/.dockerenv").exists(),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modo", default="piloto")
    args = ap.parse_args()
    destino = Path(__file__).parent / "resultados" / args.modo
    destino.mkdir(parents=True, exist_ok=True)
    datos = entorno()
    (destino / "entorno.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False))
    for k, v in datos.items():
        print(f"{k:15} {v}")


if __name__ == "__main__":
    main()
