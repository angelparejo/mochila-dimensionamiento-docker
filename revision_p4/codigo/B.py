# Versión B: mutante M2, usa wi < c en lugar de wi <= c.
def mochila(w, v, W):
    if len(w) != len(v) or not isinstance(W, int) or W < 0 or any(not isinstance(x, int) or x <= 0 for x in w + v):
        raise ValueError("entrada inválida")
    n = len(w)
    dp = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wi, vi = w[i - 1], v[i - 1]
        for c in range(W + 1):
            dp[i][c] = dp[i - 1][c]
            if wi < c and vi + dp[i - 1][c - wi] > dp[i][c]:
                dp[i][c] = vi + dp[i - 1][c - wi]
    S = []
    c = W
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            S.append(i - 1)
            c -= w[i - 1]
    S.sort()
    return dp[n][W], S
