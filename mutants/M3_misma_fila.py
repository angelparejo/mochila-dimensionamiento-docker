"""M3 · Índice (sutil): lee dp[i][c - wi] (misma fila) en vez de dp[i - 1][c - wi].
Convierte la mochila 0/1 en mochila no acotada (reutiliza objetos). Tipo: índice."""

from algorithms.knapsack import _validar


def tabla(w, v, W):
    _validar(w, v, W)
    n = len(w)
    dp = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wi, vi = w[i - 1], v[i - 1]
        for c in range(W + 1):
            dp[i][c] = dp[i - 1][c]
            if wi <= c and vi + dp[i][c - wi] > dp[i][c]:
                dp[i][c] = vi + dp[i][c - wi]

    S = []
    c = W
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            S.append(i - 1)
            c -= w[i - 1]
    S.sort()
    return dp[n][W], S, dp


def mochila(w, v, W):
    V, S, _ = tabla(w, v, W)
    return V, S
