"""Interfaz de línea de comandos de Lupa 0/1.

  python -m agent auditar                       # ciclo completo: correctas, mutantes y afirmaciones
  python -m agent auditar --codigo ruta.py      # audita un archivo externo (debe exponer mochila(w, v, W))
  python -m agent afirmacion "texto" --condicion "len(set(w)) <= 1" [--fraccion 0.5]
"""

import argparse
import json

from agent import executor, loop


def main():
    ap = argparse.ArgumentParser(prog="python -m agent")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("auditar")
    a.add_argument("--codigo", help="archivo .py a auditar")
    f = sub.add_parser("afirmacion")
    f.add_argument("texto")
    f.add_argument("--condicion", default=None, help="expresión de Python sobre w, v y W")
    f.add_argument("--fraccion", type=float, default=None)
    args = ap.parse_args()
    if args.cmd == "auditar":
        resumen, _, _ = loop.ciclo(solo_objetivo=args.codigo)
        if args.codigo:
            r = resumen[args.codigo]
            if r["estados"] == ["interfaz_invalida"]:
                print("\nVEREDICTO: INTERFAZ INVÁLIDA · el archivo no expone mochila(w, v, W) -> (V, S)")
            elif r["detectores"]:
                print("\nVEREDICTO: CÓDIGO INCORRECTO · detectado por: " + ", ".join(r["por"]))
            else:
                print("\nVEREDICTO: SIN ERRORES DETECTADOS (en el dominio probado; no demuestra que sea correcto)")
    else:
        h = {"id": "CLI", "tipo_chequeo": "AFIRMACION", "expr": args.condicion, "fraccion": args.fraccion,
             "familia": "aleatoria+frontera+adversa_voraz+estructurada+iguales+potencias_de_2", "n_casos": 6000}
        r, _, _ = executor.correr(h, "voraz_densidad")
        print(json.dumps({"afirmacion": args.texto, **r}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
