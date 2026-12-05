"""E2 · Detección según el número de ejemplos.

Para cada hipótesis validada del agente que usa instancias generadas y cada programa (mutantes,
correctos y equivalente), busca el primer ejemplo que lo delata. Se repite con varias semillas;
la primera es la del agente (202611), así que reproduce sus 300 instancias.

Uso: python -m experiments.deteccion_ejemplos [--semillas 10] [--n 300] [--procesos 1]

Cada (hipótesis, programa) corre en un proceso `python -I` aparte, como en el agente, y reutiliza
agent/run_hyp.ejecutar instancia por instancia, para no duplicar la lógica de los validadores.
"""

import argparse
import csv
import json
import statistics
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

SALIDA = RAIZ / "experiments" / "resultados" / "e2"
TIPOS_CON_INSTANCIAS = ("V1", "V2", "V3")
CORTES = [1, 2, 3, 5, 10, 20, 50, 100, 200, 300]


def trabajador(h, objetivo, semillas, n):
    """Corre dentro del proceso aislado. Devuelve, por semilla, el primer ejemplo (base 1) que rechaza."""
    from agent import instancias, run_hyp
    from agent.objetivos import cargar

    generar = instancias.generar
    f = cargar(objetivo)
    salida = []
    for s in semillas:
        insts = generar(h["familia"], n, s)
        primer, rechazos, aplica = None, 0, True
        for i, inst in enumerate(insts, start=1):
            # ejecutar() pide sus instancias a instancias.generar: se le entrega una sola cada vez
            instancias.generar = lambda familia, cuantas, _inst=inst: [_inst]
            try:
                estado = run_hyp.ejecutar(h, f)["estado"]
            except Exception:
                estado = "error_ejecucion"
            if estado == "no_aplica":
                aplica = False
                break
            if estado in ("falla", "error_ejecucion"):
                rechazos += 1
                primer = primer or i
        instancias.generar = generar
        salida.append({"semilla": s, "aplica": aplica, "primer": primer, "rechazos": rechazos, "total": n})
    return salida


def _correr_par(h, objetivo, semillas, n):
    cmd = [sys.executable, "-I", str(Path(__file__).resolve()), "--trabajador",
           json.dumps(h, ensure_ascii=False), objetivo, json.dumps(semillas), str(n)]
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=str(RAIZ), timeout=3600,
                       env={"PATH": "/usr/bin:/bin", "PYTHONHASHSEED": "0", "LANG": "C.UTF-8",
                            "PYTHONDONTWRITEBYTECODE": "1"})
    if p.returncode != 0:
        raise RuntimeError(f"{h['id']} × {objetivo}: {(p.stderr.strip().splitlines() or ['?'])[-1]}")
    return json.loads(p.stdout.strip().splitlines()[-1])


def _k_esimo(valores, k):
    v = sorted(x for x in valores if x is not None)
    return v[k - 1] if len(v) >= k else None


def resumir(filas, objs, semillas, n):
    mut = [t for t, m in objs.items() if m["tipo"] == "mutante"]
    ctrl = [t for t, m in objs.items() if m["tipo"] != "mutante"]
    hyps = sorted({f["hipotesis"] for f in filas})
    por = {(f["hipotesis"], f["objetivo"], f["semilla"]): f for f in filas}

    # Ejemplos necesarios para que un mutante tenga ≥1 y ≥2 detectores, por semilla
    necesarios = {}
    for t in mut:
        for s in semillas:
            primeros = [por[(h, t, s)]["primer"] for h in hyps if por[(h, t, s)]["aplica"]]
            necesarios[(t, s)] = {1: _k_esimo(primeros, 1), 2: _k_esimo(primeros, 2)}

    curva = []
    for k in CORTES:
        fila = {"k": k}
        for m in (1, 2):
            frac = [sum(1 for t in mut if (x := necesarios[(t, s)][m]) is not None and x <= k) / len(mut)
                    for s in semillas]
            fila[f"min_{m}"], fila[f"mediana_{m}"], fila[f"max_{m}"] = min(frac), statistics.median(frac), max(frac)
        curva.append(fila)

    por_mutante = []
    for t in mut:
        d = {"objetivo": t}
        for m in (1, 2):
            xs = [necesarios[(t, s)][m] for s in semillas]
            ok = [x for x in xs if x is not None]
            d[f"detectado_{m}"] = f"{len(ok)}/{len(semillas)}"
            d[f"mediana_{m}"] = statistics.median(ok) if ok else None
            d[f"min_{m}"], d[f"max_{m}"] = (min(ok), max(ok)) if ok else (None, None)
        por_mutante.append(d)

    por_par = []
    for h in hyps:
        for t in mut:
            fs = [por[(h, t, s)] for s in semillas]
            if not fs[0]["aplica"]:
                continue
            ok = [f["primer"] for f in fs if f["primer"] is not None]
            por_par.append({"hipotesis": h, "objetivo": t, "detecta": f"{len(ok)}/{len(semillas)}",
                            "mediana": statistics.median(ok) if ok else None,
                            "min": min(ok) if ok else None, "max": max(ok) if ok else None,
                            "tasa_rechazo": statistics.median(f["rechazos"] / f["total"] for f in fs)})

    falsos = [f for f in filas if f["objetivo"] in ctrl and f["rechazos"] > 0]
    return {"semillas": semillas, "n": n, "hipotesis": hyps, "mutantes": mut, "controles": ctrl,
            "curva": curva, "por_mutante": por_mutante, "por_par": por_par,
            "falsos_positivos": [{"hipotesis": f["hipotesis"], "objetivo": f["objetivo"], "semilla": f["semilla"],
                                  "rechazos": f["rechazos"]} for f in falsos]}


def _fmt(x):
    return "—" if x is None else (f"{x:g}" if isinstance(x, (int, float)) else str(x))


def escribir(res):
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    L = [f"# E2 · Detección según el número de ejemplos", "",
         f"{len(res['semillas'])} semillas (la primera, 202611, es la del agente) · hasta {res['n']} ejemplos por semilla · "
         f"hipótesis: {', '.join(res['hipotesis'])}.", "",
         "Los mutantes que no corren (ERROR) quedan detectados en el primer ejemplo.", "",
         "## Fracción de mutantes detectados según el número de ejemplos", "",
         "| Ejemplos (k) | ≥ 1 detector: mediana [mín – máx] | ≥ 2 detectores: mediana [mín – máx] |", "|---|---|---|"]
    for c in res["curva"]:
        L.append(f"| {c['k']} | {c['mediana_1']:.3f} [{c['min_1']:.3f} – {c['max_1']:.3f}] | "
                 f"{c['mediana_2']:.3f} [{c['min_2']:.3f} – {c['max_2']:.3f}] |")
    L += ["", "## Ejemplos necesarios por mutante", "",
          "| Mutante | ≥ 1 detector: semillas · mediana [mín – máx] | ≥ 2 detectores: semillas · mediana [mín – máx] |",
          "|---|---|---|"]
    for d in res["por_mutante"]:
        L.append(f"| {d['objetivo']} | {d['detectado_1']} · {_fmt(d['mediana_1'])} [{_fmt(d['min_1'])} – {_fmt(d['max_1'])}] | "
                 f"{d['detectado_2']} · {_fmt(d['mediana_2'])} [{_fmt(d['min_2'])} – {_fmt(d['max_2'])}] |")
    L += ["", "## Por hipótesis y mutante", "",
          "| Hipótesis | Mutante | Semillas que detecta | Primer ejemplo: mediana [mín – máx] | Tasa de rechazo (mediana) |",
          "|---|---|---|---|---|"]
    for p in res["por_par"]:
        L.append(f"| {p['hipotesis']} | {p['objetivo']} | {p['detecta']} | {_fmt(p['mediana'])} "
                 f"[{_fmt(p['min'])} – {_fmt(p['max'])}] | {p['tasa_rechazo']:.3f} |")
    fp = res["falsos_positivos"]
    L += ["", "## Control de falsos positivos", "",
          f"Programas correctos y equivalente: {', '.join(res['controles'])}. "
          + ("**0 rechazos en todas las semillas.**" if not fp else f"**{len(fp)} casos con rechazos** (ver resumen.json)."), ""]
    (SALIDA / "resumen.md").write_text("\n".join(L), encoding="utf-8")


def graficar(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    c = res["curva"]
    ks = [x["k"] for x in c]
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    for m, color, nombre in ((1, "#1F3864", "≥ 1 detector"), (2, "#C0504D", "≥ 2 detectores")):
        ax.plot(ks, [x[f"mediana_{m}"] for x in c], "o-", color=color, label=f"{nombre} (mediana)")
        ax.fill_between(ks, [x[f"min_{m}"] for x in c], [x[f"max_{m}"] for x in c], color=color, alpha=0.15)
    ax.set(xscale="log", ylim=(0, 1.05), xlabel="número de ejemplos (k)", ylabel="fracción de mutantes detectados",
           title=f"E2. Detección según el número de ejemplos ({len(res['semillas'])} semillas)")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(SALIDA / "figura_e2.png", dpi=150)
    plt.close(fig)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--trabajador":
        h, objetivo, semillas, n = json.loads(sys.argv[2]), sys.argv[3], json.loads(sys.argv[4]), int(sys.argv[5])
        print(json.dumps(trabajador(h, objetivo, semillas, n), ensure_ascii=False))
        return

    ap = argparse.ArgumentParser()
    ap.add_argument("--semillas", type=int, default=10)
    ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--procesos", type=int, default=1)
    args = ap.parse_args()

    from agent import generator, objetivos
    hyps = [h for h in generator.validadas() if h["tipo_chequeo"] in TIPOS_CON_INSTANCIAS]
    objs = objetivos.todos()
    semillas = ["202611"] + [f"202611-e2-{r}" for r in range(1, args.semillas)]
    pares = [(h, t) for h in hyps for t in objs]

    def tarea(par):
        h, t = par
        return [{"hipotesis": h["id"], "objetivo": t, "tipo": objs[t]["tipo"], **r}
                for r in _correr_par(h, t, semillas, args.n)]

    filas = []
    with ThreadPoolExecutor(max_workers=args.procesos) as ex:
        for i, res in enumerate(ex.map(tarea, pares), start=1):
            filas += res
            print(f"  [{i}/{len(pares)}] {res[0]['hipotesis']} × {res[0]['objetivo']}", flush=True)

    SALIDA.mkdir(parents=True, exist_ok=True)
    with open(SALIDA / "primer_ejemplo.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(filas[0]))
        wr.writeheader()
        wr.writerows(filas)
    res = resumir(filas, objs, semillas, args.n)
    escribir(res)
    graficar(res)
    print(f"Listo. Resultados en {SALIDA}")


if __name__ == "__main__":
    main()
