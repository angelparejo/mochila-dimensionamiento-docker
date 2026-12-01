"""Generador: propone hipótesis. Fuentes: catálogo del equipo (programático), respuestas de IA grabadas
(logs/ia) y correcciones dirigidas que se derivan de la matriz de la iteración anterior."""

import json
from pathlib import Path

from agent import ia_importar

RAIZ = Path(__file__).resolve().parent.parent
CATALOGO = json.loads((RAIZ / "agent" / "catalog.json").read_text(encoding="utf-8"))


def iniciales():
    return [dict(h, origen="programatico") for h in CATALOGO["base"] if h["iter"] == 1]


def validadas():
    """Hipótesis que el equipo dejó como válidas tras el ciclo completo (para auditar un archivo externo):
    las de la base que no son detectores ingenuos, más las correcciones."""
    base = [dict(h, origen="programatico") for h in CATALOGO["base"] if "nota" not in h]
    return base + [dict(h, id=k, origen="programatico (corrección)") for k, h in CATALOGO["correcciones"].items()]


def afirmaciones_equipo():
    return [dict(a) for a in CATALOGO["afirmaciones"]]


def correcciones(resumen, activas_ids, importadas_ia):
    """Reglas deterministas (decididas por el equipo):
    R1. Mutantes no equivalentes NO detectados → certificado de tabla (V2) y familia frontera.
    R2. Mutantes detectados por UNA sola hipótesis → se agregan detectores independientes (V2, frontera, estructurada).
    R3. Respuestas de IA grabadas → se importan una vez, como hipótesis nuevas a verificar.
    Devuelve (nuevas_hipotesis, motivos)."""
    nuevas, motivos = [], []
    fragiles = [t for t, r in resumen.items() if r["tipo"] == "mutante" and r["detectores"] <= 1]
    if fragiles:
        for hid in ("H-V2-TABLA", "H-V1-FRONTERA", "H-V3-FRONTERA", "H-V3-ESTRUCT"):
            if hid not in activas_ids:
                nuevas.append(dict(CATALOGO["correcciones"][hid], id=hid, origen="programatico (corrección)"))
        motivos.append(f"R1/R2: mutantes no detectados o con un solo detector: {', '.join(fragiles)}")
    if not importadas_ia:
        ia = [h for h in ia_importar.hipotesis() if h["tipo_chequeo"] in ("PROP_TABLA", "CASOS", "NO_EJECUTABLE")]
        if ia:
            nuevas += ia
            motivos.append(f"R3: se importan {len(ia)} hipótesis de IA grabadas (P2 y P3)")
    return nuevas, motivos


def afirmaciones_ia():
    return [h for h in ia_importar.hipotesis() if h["tipo_chequeo"] == "AFIRMACION"]
