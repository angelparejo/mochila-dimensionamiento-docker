# Versión corregida propuesta por Gemini (igual en los casos 1, 2 y 3).
def _es_entero(x):
    return isinstance(x, int) and not isinstance(x, bool)

def mochila(w, v, W):
    if (
        not isinstance(w, list)
        or not isinstance(v, list)
        or len(w) != len(v)
        or not _es_entero(W)
        or W < 0
        or any(not _es_entero(x) or x <= 0 for x in w)
        or any(not _es_entero(x) or x <= 0 for x in v)
    ):
        raise ValueError("entrada inválida")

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

    S.reverse()
    return dp[n][W], S
