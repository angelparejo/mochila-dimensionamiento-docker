"""V4 · Afirmaciones sobre el voraz y sus contraejemplos.

Una afirmación ("si se cumple C, el voraz obtiene al menos f·OPT") se REFUTA solo con una
instancia válida que cumpla C y donde voraz < f·OPT, con OPT verificado por V3.
Si ninguna instancia cumple C, el resultado es "sin_evidencia" (no "no refutada").
NO prueba: que la afirmación sea verdadera en general; a lo sumo, que no se refutó en el dominio probado.
"""

from fractions import Fraction

from algorithms.knapsack import voraz_densidad
from algorithms.referencias import fuerza_bruta
from validators import ACEPTA, RECHAZA, SIN_EVIDENCIA, Veredicto

_BUILTINS = {"sorted": sorted, "range": range, "len": len, "sum": sum, "all": all, "any": any,
             "max": max, "min": min, "zip": zip, "set": set, "True": True, "False": False,
             "isinstance": isinstance, "int": int}


def condicion_se_cumple(expr, w, v, W):
    """Evalúa la condición (código de terceros) con builtins restringidos. Debe correr en el entorno aislado."""
    g = dict(_BUILTINS, __builtins__={}, w=w, v=v, W=W)
    return bool(eval(expr, g))


def instancia_valida(w, v, W):
    return (len(w) == len(v) and isinstance(W, int) and not isinstance(W, bool) and W >= 0
            and all(isinstance(x, int) and not isinstance(x, bool) and x > 0 for x in list(w) + list(v)))


def comprobar_contraejemplo(w, v, W, fraccion=1, voraz=voraz_densidad):
    """¿(w, v, W) es un contraejemplo válido de 'voraz ≥ fraccion·OPT'?"""
    if not instancia_valida(w, v, W):
        return Veredicto(RECHAZA, "instancia inválida: no puede servir como contraejemplo")
    if len(w) > 20:
        return Veredicto(SIN_EVIDENCIA, "n > 20: sin referencia exhaustiva para el óptimo")
    g = voraz(w, v, W)[0]
    opt = fuerza_bruta(w, v, W)[0]
    if g < Fraction(fraccion) * opt:
        return Veredicto(ACEPTA, f"contraejemplo válido: voraz={g} < {Fraction(fraccion)}·OPT={opt}")
    return Veredicto(RECHAZA, f"no es contraejemplo: voraz={g} ≥ {Fraction(fraccion)}·OPT={opt}")


def evaluar_afirmacion(expr, fraccion, instancias, voraz=voraz_densidad):
    """Busca un contraejemplo entre las instancias que cumplen la condición.
    Devuelve (Veredicto, cuantas_cumplen, contraejemplo_minimo)."""
    if expr is None:
        return Veredicto(SIN_EVIDENCIA, "no verificable: la afirmación no trae condición ejecutable"), 0, None
    f = Fraction(1) if fraccion is None else Fraction(fraccion).limit_denominator(100)
    cumplen, mejor = 0, None
    for w, v, W in instancias:
        try:
            if not condicion_se_cumple(expr, w, v, W):
                continue
        except Exception:
            continue
        cumplen += 1
        if comprobar_contraejemplo(w, v, W, f, voraz).acepta:
            if mejor is None or (len(w), W) < (len(mejor[0]), mejor[2]):
                mejor = (w, v, W)
    if cumplen == 0:
        return Veredicto(SIN_EVIDENCIA, "ninguna instancia cumplió la condición (posible defecto del evaluador o condición vacía)"), 0, None
    if mejor:
        g, o = voraz(*mejor)[0], fuerza_bruta(*mejor)[0]
        return Veredicto(RECHAZA, f"refutada: w={mejor[0]} v={mejor[1]} W={mejor[2]} → voraz {g}, óptimo {o}"), cumplen, mejor
    return Veredicto(ACEPTA, f"no refutada en {cumplen} instancias que cumplen la condición (no implica que sea verdadera)"), cumplen, None
