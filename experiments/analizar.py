"""Resume tiempos.csv y memoria.csv y evalúa H1–H4. Uso: python -m experiments.analizar --modo piloto"""

import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

from algorithms.generador import TIPOS

RAIZ = Path(__file__).parent / "resultados"

_T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365,
        8: 2.306, 9: 2.262, 10: 2.228, 12: 2.179, 15: 2.131, 20: 2.086,
        25: 2.060, 29: 2.045, 40: 2.021, 60: 2.000}


def t95(gl):
    claves = [k for k in _T95 if k <= gl]
    return _T95[max(claves)] if claves else _T95[1]


def media_ic(datos):
    m = statistics.mean(datos)
    if len(datos) < 2:
        return m, m, m
    mitad = t95(len(datos) - 1) * statistics.stdev(datos) / math.sqrt(len(datos))
    return m, m - mitad, m + mitad


def pendiente(xs, ys):
    """Pendiente y R² de la recta de mínimos cuadrados."""
    mx, my = statistics.mean(xs), statistics.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    return b, a, (1 - ss_res / ss_tot) if ss_tot else 1.0


def pendiente_loglog(xs, ys):
    return pendiente([math.log(x) for x in xs], [math.log(y) for y in ys])[0]


def leer(ruta):
    with open(ruta) as f:
        return list(csv.DictReader(f))


def resumir_puntos(filas):
    por_inst = defaultdict(dict)
    for f in filas:
        clave = (f["serie"], f["tipo"], int(f["n"]), int(f["W"]), int(f["instancia"]))
        por_inst[clave][f["algoritmo"]] = (int(f["valor"]), float(f["mediana_ms"]))

    puntos = defaultdict(lambda: defaultdict(list))
    for (serie, tipo, n, W, _), algs in por_inst.items():
        p = puntos[(serie, tipo, n, W)]
        V_pd = algs["pd"][0]
        for nombre, (V, ms) in algs.items():
            p[nombre + "_ms"].append(ms)
            if nombre in ("densidad", "valor"):
                p[nombre + "_razon"].append(V / V_pd if V_pd else 1.0)
            if nombre == "fuerza_bruta":
                p["mismo_optimo"].append(V == V_pd)

    resumen = []
    for (serie, tipo, n, W), p in sorted(puntos.items()):
        r = {"serie": serie, "tipo": tipo, "n": n, "W": W, "instancias": len(p["pd_ms"])}
        for clave, datos in p.items():
            if clave.endswith("_ms"):
                r[clave] = statistics.median(datos)
            elif clave.endswith("_razon"):
                m, lo, hi = media_ic(datos)
                r[clave] = {"media": m, "ic95": [lo, hi], "min": min(datos), "max": max(datos),
                            "optimos": sum(1 for x in datos if x == 1.0)}
            elif clave == "mismo_optimo":
                r[clave] = sum(datos)
        resumen.append(r)
    return resumen


def hipotesis(filas, resumen, memoria):
    h = {}

    por_inst = defaultdict(dict)
    for f in filas:
        clave = (f["serie"], f["tipo"], f["n"], f["W"], f["instancia"])
        por_inst[clave][f["algoritmo"]] = int(f["valor"])
    violaciones = sum(1 for a in por_inst.values()
                      for g in ("densidad", "valor") if g in a and a[g] > a["pd"])
    comparaciones = sum(1 for a in por_inst.values() for g in ("densidad", "valor") if g in a)
    h["H1"] = {"comparaciones": comparaciones, "violaciones": violaciones,
               "veredicto": "se sostiene" if violaciones == 0 else "refutada"}

    B = [r for r in resumen if r["serie"] == "B" and r["tipo"] == "no_correlacionada"]
    if len(B) >= 3:
        b, a, r2 = pendiente([r["W"] for r in B], [r["pd_ms"] for r in B])
        h["H2"] = {"ms_por_unidad_W": b, "intercepto_ms": a, "R2": r2,
                   "pendiente_loglog": pendiente_loglog([r["W"] for r in B], [r["pd_ms"] for r in B]),
                   "veredicto": "se sostiene" if r2 >= 0.98 else "refutada"}

    A = {(r["tipo"], r["n"]): r for r in resumen if r["serie"] == "A"}
    comparacion = []
    for (tipo, n), r in sorted(A.items()):
        if tipo != "no_correlacionada" or ("correlacionada", n) not in A:
            continue
        nc, co = r["densidad_razon"], A[("correlacionada", n)]["densidad_razon"]
        solapan = not (co["ic95"][1] < nc["ic95"][0] or nc["ic95"][1] < co["ic95"][0])
        comparacion.append({"n": n, "no_correlacionada": nc["media"], "correlacionada": co["media"],
                            "ic_no_corr": nc["ic95"], "ic_corr": co["ic95"],
                            "baja": co["media"] < nc["media"], "ic_se_solapan": solapan})
    if comparacion:
        sostenida = all(c["baja"] and not c["ic_se_solapan"] for c in comparacion)
        h["H3"] = {"por_n": comparacion, "veredicto": "se sostiene" if sostenida else
                   "refutada en al menos un n (ver detalle)"}

    if memoria:
        grupos = defaultdict(lambda: defaultdict(list))
        for f in memoria:
            g = grupos[(int(f["n"]), int(f["W"]))]
            g[f["algoritmo"] + "_kb"].append(float(f["pico_kb"]))
            g[f["algoritmo"] + "_ms"].append(float(f["mediana_ms"]))
        detalle = []
        for (n, W), g in sorted(grupos.items()):
            factor = statistics.median(g["pd_kb"]) / statistics.median(g["pd_una_fila_kb"])
            t_rel = statistics.median(g["pd_una_fila_ms"]) / statistics.median(g["pd_ms"])
            detalle.append({"n": n, "W": W, "pico_pd_kb": statistics.median(g["pd_kb"]),
                            "pico_una_fila_kb": statistics.median(g["pd_una_fila_kb"]),
                            "factor_memoria": factor, "factor_sobre_n": factor / n,
                            "tiempo_relativo": t_rel})
        ok = all(abs(d["tiempo_relativo"] - 1) <= 0.20 for d in detalle)
        h["H4"] = {"por_punto": detalle,
                   "veredicto": "tiempo dentro de ±20 %" if ok else "tiempo fuera de ±20 % en algún punto"}

    pendientes = {}
    for tipo in TIPOS:
        filas_A = sorted((r for r in resumen if r["serie"] == "A" and r["tipo"] == tipo), key=lambda r: r["n"])
        if len(filas_A) >= 2:
            pendientes[tipo] = {alg: pendiente_loglog([r["n"] for r in filas_A], [r[alg + "_ms"] for r in filas_A])
                                for alg in ("pd", "densidad", "valor")}
    h["pendientes_serie_A"] = pendientes
    return h


def a_markdown(modo, resumen, h):
    L = [f"# Resumen del experimento ({modo})", ""]
    L += ["## Tiempo y calidad por punto", "",
          "| Serie | Tipo | n | W | PD (ms) | Densidad (ms) | Valor (ms) | Razón densidad: media [IC 95 %] (mín) | Ópt. | Razón valor: media [IC 95 %] (mín) | Ópt. |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in resumen:
        if r["serie"] == "C":
            continue
        d, v = r["densidad_razon"], r["valor_razon"]
        L.append(f"| {r['serie']} | {r['tipo']} | {r['n']} | {r['W']} | {r['pd_ms']:.3f} | {r['densidad_ms']:.3f} | "
                 f"{r['valor_ms']:.3f} | {d['media']:.5f} [{d['ic95'][0]:.5f} – {d['ic95'][1]:.5f}] ({d['min']:.4f}) | "
                 f"{d['optimos']}/{r['instancias']} | {v['media']:.5f} [{v['ic95'][0]:.5f} – {v['ic95'][1]:.5f}] "
                 f"({v['min']:.4f}) | {v['optimos']}/{r['instancias']} |")
    L += ["", "## Serie C: PD frente a fuerza bruta", "",
          "| n | W | PD (ms) | Fuerza bruta (ms) | Mismo óptimo |", "|---|---|---|---|---|"]
    for r in resumen:
        if r["serie"] == "C":
            L.append(f"| {r['n']} | {r['W']} | {r['pd_ms']:.3f} | {r['fuerza_bruta_ms']:.3f} | "
                     f"{r['mismo_optimo']}/{r['instancias']} |")
    L += ["", "## Hipótesis", ""]
    L.append(f"- **H1** ({h['H1']['veredicto']}): {h['H1']['violaciones']} casos con V_voraz > V_PD "
             f"en {h['H1']['comparaciones']} comparaciones.")
    if "H2" in h:
        L.append(f"- **H2** ({h['H2']['veredicto']}): R² = {h['H2']['R2']:.4f}; "
                 f"{h['H2']['ms_por_unidad_W'] * 1000:.2f} µs por unidad de W; "
                 f"pendiente log-log = {h['H2']['pendiente_loglog']:.2f}.")
    if "H3" in h:
        L.append(f"- **H3** ({h['H3']['veredicto']}):")
        for c in h["H3"]["por_n"]:
            L.append(f"  - n = {c['n']}: no correlacionada {c['no_correlacionada']:.5f}, "
                     f"correlacionada {c['correlacionada']:.5f}; ¿IC se solapan? "
                     f"{'sí' if c['ic_se_solapan'] else 'no'}.")
    if "H4" in h:
        L.append(f"- **H4** ({h['H4']['veredicto']}):")
        for d in h["H4"]["por_punto"]:
            L.append(f"  - n = {d['n']}, W = {d['W']}: memoria {d['pico_pd_kb']:.0f} KB frente a "
                     f"{d['pico_una_fila_kb']:.0f} KB (factor {d['factor_memoria']:.1f}, "
                     f"{d['factor_sobre_n']:.2f}·n); tiempo relativo {d['tiempo_relativo']:.2f}.")
    L += ["", "## Pendientes log-log de la serie A (tiempo frente a n)", ""]
    for tipo, p in h["pendientes_serie_A"].items():
        L.append(f"- {tipo}: PD {p['pd']:.2f}, densidad {p['densidad']:.2f}, valor {p['valor']:.2f}")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modo", default="piloto")
    args = ap.parse_args()
    carpeta = RAIZ / args.modo
    filas = leer(carpeta / "tiempos.csv")
    memoria = leer(carpeta / "memoria.csv") if (carpeta / "memoria.csv").exists() else []
    resumen = resumir_puntos(filas)
    h = hipotesis(filas, resumen, memoria)
    (carpeta / "resumen.json").write_text(json.dumps({"puntos": resumen, "hipotesis": h}, indent=2, ensure_ascii=False))
    md = a_markdown(args.modo, resumen, h)
    (carpeta / "resumen.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
