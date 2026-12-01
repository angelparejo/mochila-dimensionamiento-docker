"""Mochila 0/1: PD, dos voraces y fuerza bruta. Reciben (w, v, W) y devuelven (V, S), con S ordenado e índices desde 0."""

from fractions import Fraction


def _validar(w, v, W):
    if not isinstance(w, list) or not isinstance(v, list):
        raise ValueError("w y v deben ser listas")
    if len(w) != len(v):
        raise ValueError("w y v deben tener la misma longitud")
    if isinstance(W, bool) or not isinstance(W, int) or W < 0:
        raise ValueError("W debe ser un entero >= 0")
    for x in w:
        if isinstance(x, bool) or not isinstance(x, int) or x <= 0:
            raise ValueError("los pesos deben ser enteros positivos")
    for x in v:
        if isinstance(x, bool) or not isinstance(x, int) or x <= 0:
            raise ValueError("los valores deben ser enteros positivos")


def mochila_pd_tabla(w, v, W):
    """PD bottom-up con tabla (n+1) x (W+1) y reconstrucción por backtracking. Devuelve (V, S, dp).
    La tabla se expone para que el validador V2 la certifique celda por celda."""
    _validar(w, v, W)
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
    S.sort()
    return dp[n][W], S, dp


def mochila_pd(w, v, W):
    """PD bottom-up con tabla (n+1) x (W+1) y reconstrucción por backtracking."""
    V, S, _ = mochila_pd_tabla(w, v, W)
    return V, S


def mochila_pd_una_fila(w, v, W):
    """PD con un solo arreglo de W+1 celdas. Solo devuelve el valor óptimo."""
    _validar(w, v, W)
    fila = [0] * (W + 1)
    for wi, vi in zip(w, v):
        for c in range(W, wi - 1, -1):
            if vi + fila[c - wi] > fila[c]:
                fila[c] = vi + fila[c - wi]
    return fila[W]


def _voraz(w, v, W, clave):
    orden = sorted(range(len(w)), key=lambda i: (-clave(i), i))
    resto = W
    V = 0
    S = []
    for i in orden:
        if w[i] <= resto:
            S.append(i)
            V += v[i]
            resto -= w[i]
    S.sort()
    return V, S


def voraz_densidad(w, v, W):
    """Toma primero el mayor v_i / w_i (fracción exacta; empate: menor índice)."""
    _validar(w, v, W)
    return _voraz(w, v, W, lambda i: Fraction(v[i], w[i]))


def voraz_valor(w, v, W):
    """Toma primero el mayor v_i (empate: menor índice)."""
    _validar(w, v, W)
    return _voraz(w, v, W, lambda i: v[i])


def fuerza_bruta(w, v, W):
    """Revisa los 2^n subconjuntos. Solo para n <= 20."""
    _validar(w, v, W)
    n = len(w)
    if n > 20:
        raise ValueError("fuerza bruta solo admite n <= 20")
    mejor, mejor_S = 0, []
    for mascara in range(1 << n):
        peso = valor = 0
        S = []
        for i in range(n):
            if mascara >> i & 1:
                peso += w[i]
                valor += v[i]
                S.append(i)
        if peso <= W and valor > mejor:
            mejor, mejor_S = valor, S
    return mejor, mejor_S


ALGORITMOS = {
    "pd": mochila_pd,
    "densidad": voraz_densidad,
    "valor": voraz_valor,
    "fuerza_bruta": fuerza_bruta,
}
