"""Compara una corrida con experiments/referencia/<modo>.json: valores idénticos y pendientes en rango."""

import argparse
import json
import sys
from pathlib import Path

from experiments.analizar import leer

RAIZ = Path(__file__).parent
FORMA = {
    "pd_serie_A": (1.7, 2.3),
    "voraces_serie_A": (0.8, 1.5),
    "pd_serie_B": (0.8, 1.25),
}


def valores(modo):
    filas = leer(RAIZ / "resultados" / modo / "tiempos.csv")
    return {f"{f['serie']}|{f['tipo']}|{f['n']}|{f['W']}|{f['instancia']}|{f['algoritmo']}": int(f["valor"])
            for f in filas}


def forma(modo):
    h = json.loads((RAIZ / "resultados" / modo / "resumen.json").read_text())["hipotesis"]
    p = h["pendientes_serie_A"]["no_correlacionada"]
    return {"pd_serie_A": p["pd"], "voraces_serie_A": max(p["densidad"], p["valor"]),
            "pd_serie_B": h.get("H2", {}).get("pendiente_loglog")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--modo", default="piloto")
    ap.add_argument("--crear-referencia", action="store_true")
    args = ap.parse_args()

    ref_ruta = RAIZ / "referencia" / f"{args.modo}.json"
    actuales = valores(args.modo)

    if args.crear_referencia:
        ref_ruta.parent.mkdir(exist_ok=True)
        ref_ruta.write_text(json.dumps(actuales, indent=0, sort_keys=True))
        print(f"Referencia creada: {len(actuales)} valores en {ref_ruta}")
        return

    if not ref_ruta.exists():
        sys.exit(f"No existe {ref_ruta}. Créala con --crear-referencia.")
    ref = json.loads(ref_ruta.read_text())

    errores = []
    faltan = sorted(set(ref) - set(actuales))
    distintos = sorted(k for k in ref if k in actuales and ref[k] != actuales[k])
    if faltan:
        errores.append(f"faltan {len(faltan)} valores, p. ej. {faltan[0]}")
    if distintos:
        errores.append(f"{len(distintos)} valores distintos, p. ej. {distintos[0]}")
    print(f"Valores exactos: {len(ref) - len(faltan) - len(distintos)}/{len(ref)} coinciden")

    for nombre, valor in forma(args.modo).items():
        if valor is None:
            continue
        lo, hi = FORMA[nombre]
        ok = lo <= valor <= hi
        print(f"Pendiente {nombre}: {valor:.2f} (esperado entre {lo} y {hi}) {'OK' if ok else 'FUERA'}")
        if not ok:
            errores.append(f"pendiente {nombre} = {valor:.2f}")

    if errores:
        sys.exit("VERIFICACIÓN FALLIDA: " + "; ".join(errores))
    print("VERIFICACIÓN CORRECTA")


if __name__ == "__main__":
    main()
