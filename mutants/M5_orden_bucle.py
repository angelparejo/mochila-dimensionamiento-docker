"""M5 · Orden de bucle (sutil): PD de una sola fila recorriendo c de menor a mayor.
Cada objeto puede usarse varias veces (mochila no acotada). Solo devuelve el valor. Tipo: orden de bucles."""

from algorithms.knapsack import _validar


def valor(w, v, W):
    _validar(w, v, W)
    fila = [0] * (W + 1)
    for wi, vi in zip(w, v):
        for c in range(wi, W + 1):
            if vi + fila[c - wi] > fila[c]:
                fila[c] = vi + fila[c - wi]
    return fila[W]
