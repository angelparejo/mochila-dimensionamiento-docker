"""M6 · Inicialización: la fila 0 se llena con el valor del objeto 1 (error hallado en el pseudocódigo
de Gómez Fuentes y Cervantes, 2014, p. 134, documentado en la Bitácora 2). Tipo: inicialización."""

from algorithms.knapsack import _validar


def tabla(w, v, W):
    _validar(w, v, W)
    n = len(w)
    dp = [[0] * (W + 1) for _ in range(n + 1)]
    if n > 0:
        dp[0] = [v[0] if c >= w[0] else 0 for c in range(W + 1)]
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
    S.sort()
    return dp[n][W], S, dp


def mochila(w, v, W):
    V, S, _ = tabla(w, v, W)
    return V, S
