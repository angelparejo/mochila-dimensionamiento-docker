"""V1 · Factibilidad y consistencia de una solución (V, S). Costo O(n).

Prueba: S son índices válidos y sin repetir, la suma de pesos no excede W y V es la suma de valores de S.
NO prueba: que V sea óptimo (eso lo hacen V2 y V3).
Vínculo Unidad 5: es el verificador del certificado de la versión de decisión
("¿existe S con valor ≥ k?"), que se comprueba en tiempo lineal.
"""

from validators import ACEPTA, RECHAZA, Veredicto


def validar(w, v, W, V, S):
    if not isinstance(S, (list, tuple)):
        return Veredicto(RECHAZA, "S no es una lista")
    n = len(w)
    for i in S:
        if isinstance(i, bool) or not isinstance(i, int):
            return Veredicto(RECHAZA, f"índice no entero: {i!r}")
        if not 0 <= i < n:
            return Veredicto(RECHAZA, f"índice fuera de rango: {i}")
    if len(set(S)) != len(S):
        return Veredicto(RECHAZA, "índice repetido en S")
    peso = sum(w[i] for i in S)
    if peso > W:
        return Veredicto(RECHAZA, f"excede la capacidad: pesa {peso} > W={W}")
    valor = sum(v[i] for i in S)
    if valor != V:
        return Veredicto(RECHAZA, f"valor inconsistente: V={V} pero la suma de S es {valor}")
    return Veredicto(ACEPTA, f"factible: pesa {peso} ≤ {W}, valor {valor}")
