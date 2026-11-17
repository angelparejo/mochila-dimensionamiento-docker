"""Instancias sintéticas: pesos en [1, R] con R = 3W/n; valores en [1, 100] (no correlacionadas) o v = w + R//10 (fuertemente correlacionadas, Pisinger 2005)."""

import random

TIPOS = ("no_correlacionada", "correlacionada")


def instancia(n, W, rng, tipo="no_correlacionada"):
    R = max(1, (3 * W) // n)
    w = [rng.randint(1, R) for _ in range(n)]
    if tipo == "no_correlacionada":
        v = [rng.randint(1, 100) for _ in range(n)]
    elif tipo == "correlacionada":
        k = max(1, R // 10)
        v = [x + k for x in w]
    else:
        raise ValueError(f"tipo desconocido: {tipo}")
    return w, v


def semilla_punto(seed, serie, tipo, n, W):
    """Semilla propia de cada punto, para que agregar puntos no cambie los demás."""
    return f"{seed}-{serie}-{tipo}-{n}-{W}"


def instancias_punto(seed, serie, tipo, n, W, cuantas):
    rng = random.Random(semilla_punto(seed, serie, tipo, n, W))
    return [instancia(n, W, rng, tipo) for _ in range(cuantas)]
