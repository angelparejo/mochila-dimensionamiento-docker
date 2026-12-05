"""Instancias sintéticas: pesos en [1, R] con R = 3W/n; valores en [1, 100] (no correlacionadas),
v = w + R//10 (fuertemente correlacionadas, Pisinger 2005) o la trampa del voraz por densidad (adversa_voraz)."""

import random

TIPOS = ("no_correlacionada", "correlacionada", "adversa_voraz")


def instancia(n, W, rng, tipo="no_correlacionada"):
    R = max(1, (3 * W) // n)
    w = [rng.randint(1, R) for _ in range(n)]
    if tipo == "no_correlacionada":
        v = [rng.randint(1, 100) for _ in range(n)]
    elif tipo == "correlacionada":
        k = max(1, R // 10)
        v = [x + k for x in w]
    elif tipo == "adversa_voraz":
        # Misma trampa que agent/instancias.py, escalada a n y W: el objeto (1, 2) es el más denso
        # y, al tomarlo, ya no cabe el (W, W); el relleno vale poco (v = w // 4) y no compensa.
        w = [1, W] + w[2:]
        v = [2, W] + [max(1, x // 4) for x in w[2:]]
    else:
        raise ValueError(f"tipo desconocido: {tipo}")
    return w, v


def semilla_punto(seed, serie, tipo, n, W):
    """Semilla propia de cada punto, para que agregar puntos no cambie los demás."""
    return f"{seed}-{serie}-{tipo}-{n}-{W}"


def instancias_punto(seed, serie, tipo, n, W, cuantas):
    rng = random.Random(semilla_punto(seed, serie, tipo, n, W))
    return [instancia(n, W, rng, tipo) for _ in range(cuantas)]
