"""Objetivos auditables: implementaciones correctas de referencia, mutantes y archivos externos."""

import importlib
import importlib.util
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

CORRECTAS = {
    "correcta_pd": {"modulo": "algorithms.knapsack", "mochila": "mochila_pd", "tabla": "mochila_pd_tabla",
                    "desc": "PD con tabla y reconstrucción (núcleo)", "tipo": "correcta"},
    "correcta_una_fila": {"modulo": "algorithms.knapsack", "valor": "mochila_pd_una_fila",
                          "desc": "PD de una fila (solo valor)", "tipo": "correcta"},
}


def mutantes():
    out = {}
    for f in sorted((RAIZ / "mutants").glob("M*.py")):
        mod = importlib.import_module(f"mutants.{f.stem}")
        doc = (mod.__doc__ or "").strip().splitlines()[0]
        out[f.stem] = {"modulo": f"mutants.{f.stem}", "mochila": "mochila" if hasattr(mod, "mochila") else None,
                       "tabla": "tabla" if hasattr(mod, "tabla") else None, "valor": "valor" if hasattr(mod, "valor") else None,
                       "desc": doc, "tipo": "equivalente" if getattr(mod, "EQUIVALENTE", False) else "mutante"}
    return out


def todos():
    return {**CORRECTAS, **mutantes()}


def cargar(nombre_o_ruta):
    """Devuelve un dict con las funciones disponibles: mochila (V,S), tabla (V,S,dp) y/o valor (V)."""
    objs = todos()
    if nombre_o_ruta in objs:
        meta = objs[nombre_o_ruta]
        mod = importlib.import_module(meta["modulo"])
    else:  # archivo externo: debe exponer mochila(w, v, W) -> (V, S)
        ruta = Path(nombre_o_ruta).resolve()
        spec = importlib.util.spec_from_file_location("auditado", ruta)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        meta = {"mochila": "mochila" if hasattr(mod, "mochila") else None, "tabla": "tabla" if hasattr(mod, "tabla") else None,
                "valor": "valor" if hasattr(mod, "valor") else None}
    f = {}
    for k in ("mochila", "tabla", "valor"):
        if meta.get(k):
            f[k] = getattr(mod, meta[k])
    if "mochila" not in f and "tabla" in f:
        f["mochila"] = lambda w, v, W, t=f["tabla"]: t(w, v, W)[:2]
    if "valor" not in f and "mochila" in f:
        f["valor"] = lambda w, v, W, m=f["mochila"]: m(w, v, W)[0]
    return f
