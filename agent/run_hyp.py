"""Ejecuta UNA hipótesis contra UN objetivo. Lo invoca el ejecutor en un proceso aislado:

    python -I agent/run_hyp.py '<hipótesis JSON>' <objetivo>

-I (modo aislado) ignora PYTHONPATH, el directorio actual y el site del usuario; por eso la raíz
del proyecto se agrega aquí de forma explícita. Imprime una sola línea JSON con el resultado.
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from agent import instancias  # noqa: E402
from agent.objetivos import cargar  # noqa: E402
from validators import v1_factibilidad as V1, v2_tabla as V2, v3_optimalidad as V3, v4_afirmaciones as V4  # noqa: E402
from algorithms.referencias import fuerza_bruta  # noqa: E402

INVALIDAS = [([1, 2], [3], 5), ([0, 2], [3, 4], 5), ([1, 2], [3, -4], 5), ([1, 2], [3, 4], -1),
             ([1.5, 2], [3, 4], 5), ([1, 2], [3, 4], 5.0), ([True, 2], [3, 4], 5), ([1, 2], [3, 4], "5"),
             ((1, 2), (3, 4), 5), ([1, 2], (3, 4), 5), (None, [3], 5)]
_B = {"len": len, "all": all, "any": any, "range": range, "sum": sum, "min": min, "max": max,
      "isinstance": isinstance, "int": int, "sorted": sorted, "zip": zip, "set": set}


def _res(estado, rechazos=0, total=0, contra=None, motivo=""):
    return {"estado": estado, "rechazos": rechazos, "total": total, "contraejemplo": contra, "motivo": motivo}


def ejecutar(h, f):
    tipo = h["tipo_chequeo"]
    if tipo == "ENTRADAS_INVALIDAS":
        if "valor" not in f:
            return _res("no_aplica", motivo="el objetivo no expone una función ejecutable")
        rech, contra = 0, None
        for w, v, W in INVALIDAS:
            try:
                f["valor"](w, v, W)
                rech += 1
                contra = contra or {"w": w, "v": v, "W": W, "detalle": "no lanzó ValueError"}
            except ValueError:
                pass
        return _res("falla" if rech else "pasa", rech, len(INVALIDAS), contra)

    if tipo == "CASOS":
        if "valor" not in f:
            return _res("no_aplica")
        rech, contra = 0, None
        for c in h["casos"]:
            w, v, W, esp = c["w"], c["v"], c["W"], c["esperado"]
            try:
                V = f["valor"](w, v, W)
                ok = esp != "ValueError" and V == esp["V"]
                obt = V
            except ValueError:
                ok, obt = esp == "ValueError", "ValueError"
            if not ok:
                rech += 1
                contra = contra or {"caso": c.get("id"), "w": w, "v": v, "W": W, "esperado": esp, "obtenido": obt}
        return _res("falla" if rech else "pasa", rech, len(h["casos"]), contra)

    insts = instancias.generar(h["familia"], h["n_casos"])
    rech, contra = 0, None
    for w, v, W in insts:
        if tipo == "V1":
            if "tabla" not in f and "mochila" not in f or (h.get("requiere") == "S" and not _tiene_S(f)):
                return _res("no_aplica", motivo="el objetivo no devuelve S")
            V, S = f["mochila"](w, v, W)
            r = V1.validar(w, v, W, V, S)
        elif tipo == "V2":
            if "tabla" not in f:
                return _res("no_aplica", motivo="el objetivo no expone su tabla")
            V, S, dp = f["tabla"](w, v, W)
            if dp is None:
                return _res("no_aplica", motivo="el objetivo no expone su tabla")
            r = V2.validar(w, v, W, V, dp)
        elif tipo == "V3":
            r = V3.validar(w, v, W, f["valor"](w, v, W))
        elif tipo == "S_IDENTICO":  # detector ingenuo (para estudiar falsos positivos)
            if not _tiene_S(f):
                return _res("no_aplica", motivo="el objetivo no devuelve S")
            S = f["mochila"](w, v, W)[1]
            ok = sorted(S) == sorted(fuerza_bruta(w, v, W)[1])
            r = V4.Veredicto("acepta" if ok else "rechaza", "S distinto al de la fuerza bruta")
        elif tipo == "PROP_TABLA":
            if "tabla" not in f:
                return _res("no_aplica", motivo="el objetivo no expone su tabla")
            V, S, dp = f["tabla"](w, v, W)
            if dp is None:
                return _res("no_aplica", motivo="el objetivo no expone su tabla")
            try:
                ok = bool(eval(h["expr"], dict(_B, __builtins__={}, dp=dp, w=w, v=v, W=W, n=len(w))))
            except Exception as e:  # la propiedad misma no se puede evaluar en esta instancia
                ok = False
            r = V4.Veredicto("acepta" if ok else "rechaza", "propiedad no se cumple")
        else:
            return _res("error_hipotesis", motivo=f"tipo de chequeo desconocido: {tipo}")
        if r.estado == "rechaza":
            rech += 1
            if contra is None or len(w) < len(contra["w"]):
                contra = {"w": w, "v": v, "W": W, "motivo": r.motivo}
    return _res("falla" if rech else "pasa", rech, len(insts), contra)


def _tiene_S(f):
    return "mochila" in f


def main():
    h = json.loads(sys.argv[1])
    objetivo = sys.argv[2]
    if h["tipo_chequeo"] == "AFIRMACION":  # se evalúa sobre el voraz por densidad, no sobre el objetivo
        insts = instancias.generar(h["familia"], h["n_casos"])
        ver, cumplen, contra = V4.evaluar_afirmacion(h.get("expr"), h.get("fraccion"), insts)
        estado = {"acepta": "no_refutada", "rechaza": "refutada", "sin_evidencia": "sin_evidencia"}[ver.estado]
        print(json.dumps({"estado": estado, "rechazos": 1 if contra else 0, "total": cumplen,
                          "contraejemplo": ({"w": contra[0], "v": contra[1], "W": contra[2]} if contra else None),
                          "motivo": ver.motivo}, ensure_ascii=False))
        return
    f = cargar(objetivo)
    if not f:
        print(json.dumps(_res("interfaz_invalida", motivo="no expone mochila(w, v, W), tabla(w, v, W) ni valor(w, v, W)")))
        return
    print(json.dumps(ejecutar(h, f), ensure_ascii=False))


if __name__ == "__main__":
    main()
