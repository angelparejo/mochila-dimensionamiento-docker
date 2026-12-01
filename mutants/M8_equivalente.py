"""M8 · Mutante EQUIVALENTE (control de falsos positivos): procesa los objetos en orden inverso.
El valor óptimo es el mismo y S es factible, pero ante empates puede elegir otro subconjunto.
Un detector que compare S exacto lo rechazaría (falso positivo); los validadores por valor no."""

from algorithms.knapsack import _validar

EQUIVALENTE = True


def tabla(w, v, W):
    _validar(w, v, W)
    w, v = list(reversed(w)), list(reversed(v))
    n = len(w)
    dp = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wi, vi = w[i - 1], v[i - 1]
        for c in range(W + 1):
            dp[i][c] = dp[i - 1][c]
            if wi <= c and vi + dp[i - 1][c - wi] > dp[i][c]:
                dp[i][c] = vi + dp[i - 1][c - wi]

    S = []
    c = W
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            S.append(i - 1)
            c -= w[i - 1]
    S = sorted(n - 1 - i for i in S)
    return dp[n][W], S, None


def mochila(w, v, W):
    V, S, _ = tabla(w, v, W)
    return V, S
