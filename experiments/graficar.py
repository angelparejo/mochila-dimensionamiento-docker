"""Genera figura1.png (y figura2.png si hay datos de H3/H4) a partir de resumen.json."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = Path(__file__).parent / "resultados"
COLORES = {"pd": "#1F3864", "densidad": "#2E8B57", "valor": "#C0504D", "fuerza_bruta": "#7F7F7F"}
ETIQUETAS = {"pd": "PD", "densidad": "Voraz densidad", "valor": "Voraz valor", "fuerza_bruta": "Fuerza bruta"}


def figura1(puntos, destino):
    A = sorted((p for p in puntos if p["serie"] == "A" and p["tipo"] == "no_correlacionada"), key=lambda p: p["n"])
    B = sorted((p for p in puntos if p["serie"] == "B" and p["tipo"] == "no_correlacionada"), key=lambda p: p["W"])
    C = sorted((p for p in puntos if p["serie"] == "C"), key=lambda p: p["n"])

    fig, ax = plt.subplots(2, 2, figsize=(11, 8))

    for alg in ("pd", "densidad", "valor"):
        ax[0, 0].plot([p["n"] for p in A], [p[alg + "_ms"] for p in A], "o-", color=COLORES[alg], label=ETIQUETAS[alg])
    ax[0, 0].set(xscale="log", yscale="log", xlabel="n (W = 5n)", ylabel="tiempo (ms)", title="A. Tiempo frente a n")
    ax[0, 0].legend()

    ax[0, 1].plot([p["W"] for p in B], [p["pd_ms"] for p in B], "o-", color=COLORES["pd"])
    ax[0, 1].set(xlabel=f"W (n = {B[0]['n']})" if B else "W", ylabel="tiempo (ms)", title="B. Tiempo de la PD frente a W")

    for alg, desplazamiento in (("densidad", 0.97), ("valor", 1.03)):
        xs = [p["n"] * desplazamiento for p in A]
        medias = [p[alg + "_razon"]["media"] for p in A]
        abajo = [m - p[alg + "_razon"]["min"] for m, p in zip(medias, A)]
        arriba = [p[alg + "_razon"]["max"] - m for m, p in zip(medias, A)]
        ax[1, 0].errorbar(xs, medias, yerr=[abajo, arriba], fmt="o-", capsize=4, color=COLORES[alg], label=ETIQUETAS[alg])
    ax[1, 0].axhline(1, color="black", linewidth=0.8, linestyle=":")
    ax[1, 0].set(xscale="log", xlabel="n", ylabel="V_voraz / V_PD", title="C. Calidad (barras: mínimo y máximo)")
    ax[1, 0].legend()

    for alg in ("pd", "fuerza_bruta"):
        ax[1, 1].plot([p["n"] for p in C], [p[alg + "_ms"] for p in C], "o-", color=COLORES[alg], label=ETIQUETAS[alg])
    ax[1, 1].set(yscale="log", xlabel="n (W = 5n)", ylabel="tiempo (ms)", title="D. Fuerza bruta frente a PD")
    ax[1, 1].legend()

    fig.tight_layout()
    fig.savefig(destino / "figura1.png", dpi=150)
    plt.close(fig)


def figura2(datos, destino):
    h = datos["hipotesis"]
    if "H3" not in h and "H4" not in h:
        return False
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))

    if "H3" in h:
        c = h["H3"]["por_n"]
        for clave, ic, color, nombre, desp in (("no_correlacionada", "ic_no_corr", "#2E8B57", "No correlacionadas", 0.97),
                                               ("correlacionada", "ic_corr", "#C0504D", "Correlacionadas", 1.03)):
            xs = [x["n"] * desp for x in c]
            m = [x[clave] for x in c]
            err = [[mi - x[ic][0] for mi, x in zip(m, c)], [x[ic][1] - mi for mi, x in zip(m, c)]]
            ax[0].errorbar(xs, m, yerr=err, fmt="o-", capsize=4, color=color, label=nombre)
        ax[0].set(xscale="log", xlabel="n", ylabel="V_densidad / V_PD", title="H3. Voraz por densidad (IC 95 %)")
        ax[0].legend()

    if "H4" in h:
        d = h["H4"]["por_punto"]
        Ws = [x["W"] for x in d]
        ax[1].plot(Ws, [x["pico_pd_kb"] / 1024 for x in d], "o-", color="#1F3864", label="PD completa")
        ax[1].plot(Ws, [x["pico_una_fila_kb"] / 1024 for x in d], "o-", color="#2E8B57", label="PD una fila")
        ax[1].set(yscale="log", xlabel="W", ylabel="memoria pico (MB)", title="H4. Memoria pico (tracemalloc)")
        ax[1].legend()

    fig.tight_layout()
    fig.savefig(destino / "figura2.png", dpi=150)
    plt.close(fig)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modo", default="piloto")
    args = ap.parse_args()
    carpeta = RAIZ / args.modo
    datos = json.loads((carpeta / "resumen.json").read_text())
    figura1(datos["puntos"], carpeta)
    print(f"Figura 1 en {carpeta / 'figura1.png'}")
    if figura2(datos, carpeta):
        print(f"Figura 2 en {carpeta / 'figura2.png'}")


if __name__ == "__main__":
    main()
