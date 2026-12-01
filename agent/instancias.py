"""Familias de instancias con semilla fija (reproducibles en cualquier máquina)."""

import random

SEED = 202611


def aleatoria(rng):
    n = rng.randint(0, 10)
    return [rng.randint(1, 15) for _ in range(n)], [rng.randint(1, 30) for _ in range(n)], rng.randint(0, 40)


def frontera(rng):
    """Objetos que caben JUSTO: W es la suma de un subconjunto, y algún peso es igual a W."""
    n = rng.randint(1, 8)
    w = [rng.randint(1, 12) for _ in range(n)]
    v = [rng.randint(1, 30) for _ in range(n)]
    sub = [x for x in w if rng.random() < 0.5] or [w[0]]
    W = sum(sub) if rng.random() < 0.6 else rng.choice(w)
    return w, v, W


def adversa_voraz(rng):
    """Trampas para el voraz por densidad: un objeto pequeño muy denso bloquea a uno grande valioso."""
    W = rng.randint(5, 40)
    w = [1, W] + [rng.randint(1, W) for _ in range(rng.randint(0, 4))]
    v = [2, W] + [rng.randint(1, 40) for _ in range(len(w) - 2)]
    return w, v, W


def estructurada(rng):
    """Pisinger (2005): fuertemente correlacionada (v = w + R/10) o subset-sum (v = w)."""
    n = rng.randint(1, 10)
    R = 15
    w = [rng.randint(1, R) for _ in range(n)]
    v = [x + R // 10 for x in w] if rng.random() < 0.5 else list(w)
    return w, v, rng.randint(0, sum(w))


def iguales(rng):
    n = rng.randint(1, 8)
    c = rng.randint(1, 10)
    return [c] * n, [rng.randint(1, 30) for _ in range(n)], rng.randint(0, 60)


def potencias_de_2(rng):
    n = rng.randint(1, 8)
    return [2 ** rng.randint(0, 4) for _ in range(n)], [rng.randint(1, 40) for _ in range(n)], rng.randint(0, 40)


FAMILIAS = {"aleatoria": aleatoria, "frontera": frontera, "adversa_voraz": adversa_voraz,
            "estructurada": estructurada, "iguales": iguales, "potencias_de_2": potencias_de_2}


def generar(familia, cuantas, semilla=SEED):
    familias = familia.split("+")
    rng = random.Random(f"{semilla}-{familia}-{cuantas}")
    return [FAMILIAS[familias[k % len(familias)]](rng) for k in range(cuantas)]
