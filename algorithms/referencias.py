"""Referencias independientes para la prueba diferencial (V3).

- fuerza_bruta: se reutiliza la de knapsack.py (enumera los 2^n subconjuntos; n <= 20).
- pd_por_valor: programación dinámica indexada por VALOR (peso mínimo para alcanzar cada valor).
  Es un algoritmo distinto a la PD por capacidad del núcleo, por eso sirve como referencia
  independiente para n > 20. Costo Θ(n·Σv) en tiempo y Θ(Σv) en espacio.
"""

from algorithms.knapsack import fuerza_bruta  # noqa: F401  (se reexporta)


def pd_por_valor(w, v, W):
    """Devuelve solo el valor óptimo. m[p] = peso mínimo para obtener valor exactamente p."""
    P = sum(v)
    INF = float("inf")
    m = [0] + [INF] * P
    for wi, vi in zip(w, v):
        for p in range(P, vi - 1, -1):
            if m[p - vi] + wi < m[p]:
                m[p] = m[p - vi] + wi
    return max(p for p in range(P + 1) if m[p] <= W)
