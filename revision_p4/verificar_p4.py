"""Ejecuta cada afirmación de Gemini del Prompt 4 contra las versiones A, B, C y la corregida.

Uso: python -I verificar_p4.py
"""
import importlib.util
import itertools
import random
from pathlib import Path

CODIGO = Path(__file__).resolve().parent / "codigo"
VERSIONES = ["A", "B", "C", "corregida_gemini"]

ENTRADAS = {
    "objeto que llena la mochila  ([5], [10], 5)": ([5], [10], 5),
    "ejemplo del caso 3  ([2,3], [10,15], 3)": ([2, 3], [10, 15], 3),
    "W booleano  ([1], [2], True)": ([1], [2], True),
    "peso booleano  ([True], [2], 1)": ([True], [2], 1),
    "w lista, v tupla": ([2, 3], (4, 5), 5),
    "w y v tuplas": ((2, 3), (4, 5), 5),
    "w diccionario": ({1: 1}, {2: 2}, 3),
    "w None": (None, [1], 3),
    "w entero": (5, [1], 3),
}


def cargar(nombre):
    spec = importlib.util.spec_from_file_location(nombre, CODIGO / f"{nombre}.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo.mochila


def optimo(w, v, W):
    mejor = 0
    for k in range(len(w) + 1):
        for S in itertools.combinations(range(len(w)), k):
            if sum(w[i] for i in S) <= W:
                mejor = max(mejor, sum(v[i] for i in S))
    return mejor


def es_correcta(w, v, W, V, S):
    return (V == optimo(w, v, W) and S == sorted(set(S))
            and sum(w[i] for i in S) <= W and sum(v[i] for i in S) == V)


def probar(f, entrada):
    try:
        return repr(f(*entrada))
    except Exception as e:
        return type(e).__name__


def aleatorias(f, cuantas=2000, semilla=202611):
    rng = random.Random(semilla)
    fallos = 0
    for _ in range(cuantas):
        n = rng.randint(0, 8)
        w = [rng.randint(1, 15) for _ in range(n)]
        v = [rng.randint(1, 30) for _ in range(n)]
        W = rng.randint(0, 40)
        if not es_correcta(w, v, W, *f(w, v, W)):
            fallos += 1
    return fallos


if __name__ == "__main__":
    funciones = {nombre: cargar(nombre) for nombre in VERSIONES}
    for descripcion, entrada in ENTRADAS.items():
        print(descripcion)
        for nombre, f in funciones.items():
            print(f"    {nombre:17} {probar(f, entrada)}")
    print("\nInstancias aleatorias válidas con resultado incorrecto (de 2000):")
    for nombre, f in funciones.items():
        print(f"    {nombre:17} {aleatorias(f)}")
