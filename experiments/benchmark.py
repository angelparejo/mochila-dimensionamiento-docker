"""Mide tiempo y calidad de cada algoritmo (y memoria en la Parte 2). Uso: python -m experiments.benchmark --modo piloto"""

import argparse
import csv
import gc
import statistics
import time
import tracemalloc
from pathlib import Path

from algorithms.config import CALENTAMIENTO, MODOS, REPETICIONES, SEED
from algorithms.generador import instancias_punto
from algorithms.knapsack import ALGORITMOS, mochila_pd, mochila_pd_una_fila

RAIZ = Path(__file__).parent / "resultados"

ALGS_SERIE = {
    "A": ["pd", "densidad", "valor"],
    "B": ["pd", "densidad", "valor"],
    "C": ["pd", "fuerza_bruta"],
}


def medir(funcion, w, v, W):
    for _ in range(CALENTAMIENTO):
        funcion(w, v, W)
    tiempos = []
    gc.disable()
    try:
        for _ in range(REPETICIONES):
            t0 = time.perf_counter()
            resultado = funcion(w, v, W)
            tiempos.append(time.perf_counter() - t0)
    finally:
        gc.enable()
    return resultado, tiempos


def comprobar(w, v, W, resultado):
    V, S = resultado
    assert sum(w[i] for i in S) <= W, "solución infactible"
    assert sum(v[i] for i in S) == V, "valor inconsistente"


def pico_memoria(funcion, w, v, W):
    gc.collect()
    tracemalloc.start()
    funcion(w, v, W)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return pico


def correr(modo):
    cfg = MODOS[modo]
    destino = RAIZ / modo
    destino.mkdir(parents=True, exist_ok=True)

    filas = []
    for serie in ("A", "B", "C"):
        tipos = cfg["tipos"] if serie != "C" else ["no_correlacionada"]
        for tipo in tipos:
            for n, W in cfg[f"serie_{serie}"]:
                insts = instancias_punto(SEED, serie, tipo, n, W, cfg["instancias"])
                for k, (w, v) in enumerate(insts):
                    for nombre in ALGS_SERIE[serie]:
                        res, tiempos = medir(ALGORITMOS[nombre], w, v, W)
                        comprobar(w, v, W, res)
                        filas.append({
                            "serie": serie, "tipo": tipo, "n": n, "W": W,
                            "instancia": k, "algoritmo": nombre, "valor": res[0],
                            "mediana_ms": round(statistics.median(tiempos) * 1000, 6),
                            "cv": round(statistics.pstdev(tiempos) / statistics.mean(tiempos), 4),
                        })
                print(f"serie {serie} {tipo:18} n={n:<5} W={W:<5} listo")

    with open(destino / "tiempos.csv", "w", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)

    if cfg["memoria"]:
        medir_memoria(cfg, destino)


def medir_memoria(cfg, destino):
    """H4: memoria pico y tiempo de la PD completa frente a la PD de una fila."""
    variantes = {"pd": mochila_pd, "pd_una_fila": mochila_pd_una_fila}
    filas = []
    for n, W in cfg["serie_B"]:
        insts = instancias_punto(SEED, "B", "no_correlacionada", n, W, cfg["instancias"])
        for k, (w, v) in enumerate(insts):
            for nombre, funcion in variantes.items():
                _, tiempos = medir(funcion, w, v, W)
                filas.append({
                    "n": n, "W": W, "instancia": k, "algoritmo": nombre,
                    "pico_kb": round(pico_memoria(funcion, w, v, W) / 1024, 1),
                    "mediana_ms": round(statistics.median(tiempos) * 1000, 6),
                })
        print(f"memoria n={n} W={W} listo")
    with open(destino / "memoria.csv", "w", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modo", choices=list(MODOS), default="piloto")
    args = ap.parse_args()
    t0 = time.perf_counter()
    correr(args.modo)
    print(f"Terminado en {time.perf_counter() - t0:.1f} s. Resultados en {RAIZ / args.modo}")


if __name__ == "__main__":
    main()
