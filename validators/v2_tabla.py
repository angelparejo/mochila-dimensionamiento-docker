"""V2 · Certificado de la tabla de PD. Costo Θ(nW).

Prueba: la tabla dp tiene dimensiones (n+1)×(W+1), la fila 0 es nula y cada celda cumple
la recurrencia dp[i][c] = máx(dp[i-1][c], v[i-1] + dp[i-1][c-w[i-1]] si cabe); además dp[n][W] = V.
Con eso, dp[n][W] es el óptimo (inducción sobre i, Bitácora 2 §4).
NO prueba: que S (la reconstrucción) sea correcta; eso lo hace V1.
Vínculo Unidad 5: no se conoce un certificado de optimalidad verificable en tiempo polinomial
para la mochila; este certificado es pseudopolinomial, como la PD misma.
"""

from validators import ACEPTA, RECHAZA, Veredicto


def validar(w, v, W, V, dp):
    n = len(w)
    if not isinstance(dp, list) or len(dp) != n + 1 or any(not isinstance(f, list) or len(f) != W + 1 for f in dp):
        return Veredicto(RECHAZA, "dimensiones de la tabla distintas de (n+1)×(W+1)")
    if any(x != 0 for x in dp[0]):
        c = next(c for c, x in enumerate(dp[0]) if x != 0)
        return Veredicto(RECHAZA, f"fila 0 no nula (dp[0][{c}] = {dp[0][c]})")
    for i in range(1, n + 1):
        wi, vi = w[i - 1], v[i - 1]
        for c in range(W + 1):
            esperado = dp[i - 1][c]
            if wi <= c:
                esperado = max(esperado, vi + dp[i - 1][c - wi])
            if dp[i][c] != esperado:
                return Veredicto(RECHAZA, f"celda dp[{i}][{c}] = {dp[i][c]} no cumple la recurrencia (debería ser {esperado})")
    if dp[n][W] != V:
        return Veredicto(RECHAZA, f"V={V} no coincide con dp[n][W]={dp[n][W]}")
    return Veredicto(ACEPTA, "la tabla cumple la recurrencia en todas las celdas")
