"""V3 · Optimalidad diferencial contra dos referencias independientes.

Prueba: V coincide con el óptimo de la fuerza bruta (n ≤ 20) y con la PD por valor (Σv ≤ LIMITE_SV).
Si ninguna referencia aplica, el veredicto es "sin_evidencia" (no se acepta por defecto).
NO prueba: factibilidad de S (V1) ni nada fuera del dominio de las referencias.
Criterio acordado con la docente (11/11/2026): se compara el VALOR óptimo, no el subconjunto.
"""

from algorithms.referencias import fuerza_bruta, pd_por_valor
from validators import ACEPTA, RECHAZA, SIN_EVIDENCIA, Veredicto

LIMITE_N_FUERZA_BRUTA = 20
LIMITE_SV = 200_000


def validar(w, v, W, V):
    referencias = {}
    if len(w) <= LIMITE_N_FUERZA_BRUTA:
        referencias["fuerza_bruta"] = fuerza_bruta(w, v, W)[0]
    if sum(v) <= LIMITE_SV:
        referencias["pd_por_valor"] = pd_por_valor(w, v, W)
    if not referencias:
        return Veredicto(SIN_EVIDENCIA, "ninguna referencia aplica a esta instancia")
    if len(set(referencias.values())) > 1:
        return Veredicto(SIN_EVIDENCIA, f"las referencias discrepan entre sí: {referencias}")
    opt = next(iter(referencias.values()))
    if V < opt:
        return Veredicto(RECHAZA, f"subóptimo: V={V} < óptimo={opt} ({', '.join(referencias)})")
    if V > opt:
        return Veredicto(RECHAZA, f"imposible: V={V} > óptimo={opt} ({', '.join(referencias)})")
    return Veredicto(ACEPTA, f"V={V} es óptimo según {', '.join(referencias)}")
