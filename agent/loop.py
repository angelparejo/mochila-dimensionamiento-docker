"""Ciclo proponer → ejecutar → verificar → corregir, con criterio de parada declarado.

Parada (decisión del equipo, D7):
  (a) todos los mutantes no equivalentes detectados por ≥ 2 hipótesis independientes y ninguna
      hipótesis activa rechaza un programa correcto (0 falsos positivos), o
  (b) una iteración no produce hipótesis nuevas, o
  (c) se alcanzan MAX_ITER iteraciones.
Una hipótesis que rechaza un programa correcto (la PD de referencia o un mutante equivalente)
se considera FALSA y se desactiva: es una afirmación del generador refutada por la evidencia.
"""

import csv
import datetime as dt
import json
from pathlib import Path

from agent import executor, generator, objetivos
from agent.registro import Registro

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "experiments" / "resultados" / "deteccion"
MAX_ITER = 3
DETECTA = {"falla", "error_ejecucion", "tiempo_agotado", "no_ejecuta", "interfaz_invalida"}


def _correctos(objs):
    return [t for t, m in objs.items() if m["tipo"] in ("correcta", "equivalente")]


def ciclo(solo_objetivo=None, verbose=True):
    run_id = "r" + dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    reg = Registro(run_id)
    objs = objetivos.todos()
    if solo_objetivo:
        objs = {solo_objetivo: {"tipo": "auditado", "desc": solo_objetivo}}
    reg.evento("inicio", objetivos=list(objs), max_iter=MAX_ITER)
    activas, refutadas, resultados = [], {}, {}
    pendientes = generator.validadas() if solo_objetivo else generator.iniciales()
    importadas_ia, motivo_parada, it = False, None, 0
    p = (lambda *a: print(*a, flush=True)) if verbose else (lambda *a: None)

    while True:
        it += 1
        nuevas = [h for h in pendientes if h["id"] not in {a["id"] for a in activas}]
        reg.evento("proponer", iter=it, hipotesis=[{"id": h["id"], "origen": h.get("origen"),
                                                    "enunciado": h.get("enunciado")} for h in nuevas])
        p(f"\n[Iteración {it}] Generador: {len(nuevas)} hipótesis nuevas")
        for h in nuevas:
            if h["tipo_chequeo"] == "NO_EJECUTABLE":
                refutadas[h["id"]] = "no verificable: sin expresión ejecutable"
                reg.evento("verificar", iter=it, hyp_id=h["id"], veredicto="sin_evidencia", motivo=refutadas[h["id"]])
                p(f"  {h['id']:<28} NO VERIFICABLE (sin expresión ejecutable)")
                continue
            activas.append(h)
            for t in objs:
                r, dur, cmd = executor.correr(h, t)
                resultados[(h["id"], t)] = r
                reg.evento("ejecutar", iter=it, hyp_id=h["id"], origen=h.get("origen"), objetivo=t,
                           comando=" ".join(cmd[:3]) + " <hipótesis> " + t, seed=202611,
                           n_casos=r.get("total"), duracion_s=round(dur, 3), estado=r["estado"],
                           rechazos=r.get("rechazos"), contraejemplo=r.get("contraejemplo"), motivo=r.get("motivo"))
            # ¿la hipótesis rechaza un programa correcto? → es falsa
            malos = [t for t in _correctos(objs) if resultados[(h["id"], t)]["estado"] in DETECTA]
            if malos and not solo_objetivo:
                refutadas[h["id"]] = f"rechaza programas correctos: {', '.join(malos)}"
                reg.evento("verificar", iter=it, hyp_id=h["id"], veredicto="rechazada",
                           motivo="hipótesis falsa: " + refutadas[h["id"]])
                p(f"  {h['id']:<28} HIPÓTESIS RECHAZADA (falso positivo sobre {', '.join(malos)})")
            else:
                det = [t for t in objs if resultados[(h["id"], t)]["estado"] in DETECTA]
                reg.evento("verificar", iter=it, hyp_id=h["id"], veredicto="aceptada", detecta=det)
                p(f"  {h['id']:<28} aceptada · detecta: {', '.join(det) or '—'}")

        activas_ok = [h for h in activas if h["id"] not in refutadas]
        resumen = {}
        for t, m in objs.items():
            dets = [h["id"] for h in activas_ok if resultados.get((h["id"], t), {}).get("estado") in DETECTA]
            resumen[t] = {"tipo": m["tipo"], "desc": m.get("desc", ""), "detectores": len(dets), "por": dets,
                          "estados": sorted({resultados.get((h["id"], t), {}).get("estado", "") for h in activas_ok})}
        if not solo_objetivo:
            _escribir_matriz(it, objs, activas, refutadas, resultados, resumen)
        reg.evento("matriz", iter=it, resumen={t: r["detectores"] for t, r in resumen.items()})

        if solo_objetivo:
            motivo_parada = "auditoría de un solo objetivo: una iteración"
            break
        mut = [t for t, r in resumen.items() if r["tipo"] == "mutante"]
        fp = [t for t, r in resumen.items() if r["tipo"] != "mutante" and r["detectores"] > 0]
        if all(resumen[t]["detectores"] >= 2 for t in mut) and not fp and importadas_ia:
            motivo_parada = "(a) todos los mutantes detectados por ≥2 hipótesis independientes y 0 falsos positivos"
            break
        if it >= MAX_ITER:
            motivo_parada = f"(c) se alcanzó el máximo de {MAX_ITER} iteraciones"
            break
        pendientes, motivos = generator.correcciones(resumen, [h["id"] for h in activas], importadas_ia)
        importadas_ia = True
        reg.evento("corregir", iter=it, motivos=motivos, nuevas=[h["id"] for h in pendientes])
        for mtv in motivos:
            p("  corregir → " + mtv)
        if not pendientes:
            motivo_parada = "(b) la iteración no produjo hipótesis nuevas"
            break

    # Afirmaciones sobre el voraz (equipo + IA + formalizaciones humanas): se evalúan con V4
    afirm = []
    if not solo_objetivo:
        p("\n[Afirmaciones sobre el voraz por densidad · V4]")
        for a in generator.afirmaciones_equipo() + generator.afirmaciones_ia():
            r, dur, _ = executor.correr(a, "voraz_densidad")
            afirm.append({"id": a["id"], "origen": a.get("origen"), "enunciado": a.get("enunciado"), **r})
            reg.evento("afirmacion", hyp_id=a["id"], origen=a.get("origen"), estado=r["estado"],
                       instancias_que_cumplen=r.get("total"), contraejemplo=r.get("contraejemplo"), motivo=r.get("motivo"))
            p(f"  {a['id']:<52} {r['estado'].upper()} ({r.get('total', 0)} instancias cumplen)")
    reg.evento("parada", iter=it, motivo=motivo_parada)
    p(f"\nParada: {motivo_parada}")
    if not solo_objetivo:
        _escribir_panel(run_id, it, objs, activas, refutadas, resultados, resumen, afirm, motivo_parada, reg.ctx)
    return resumen, afirm, motivo_parada


def _clasificar(r):
    if r["tipo"] == "mutante":
        return "verdadero positivo" if r["detectores"] else "falso negativo"
    return "falso positivo" if r["detectores"] else "verdadero negativo"


def _celda(r):
    if r is None:
        return ""
    e = r["estado"]
    if e in ("falla", "pasa"):
        return f"{r['rechazos']}/{r['total']}"
    return {"no_aplica": "n/a", "error_ejecucion": "ERROR", "tiempo_agotado": "TIEMPO", "no_ejecuta": "NO EJECUTA", "interfaz_invalida": "INTERFAZ"}.get(e, e)


def _escribir_matriz(it, objs, activas, refutadas, resultados, resumen):
    SALIDA.mkdir(parents=True, exist_ok=True)
    cols = [h["id"] for h in activas]
    with open(SALIDA / f"matriz_iter{it}.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["objetivo", "tipo"] + cols + ["detectores_validos", "clasificacion"])
        for t in objs:
            wr.writerow([t, objs[t]["tipo"]] + [_celda(resultados.get((c, t))) for c in cols]
                        + [resumen[t]["detectores"], _clasificar(resumen[t])])
    lineas = [f"# Matriz de detección · iteración {it}", "",
              "Celda = instancias rechazadas / instancias probadas. ERROR = el código no corre. n/a = no aplica.",
              "Columnas tachadas (~~) = hipótesis rechazadas por falsos positivos; no cuentan como detectores.", "",
              "| Objetivo | Tipo | " + " | ".join((f"~~{c}~~" if c in refutadas else c) for c in cols) + " | Detectores | Clasificación |",
              "|" + "---|" * (len(cols) + 4)]
    for t in objs:
        lineas.append(f"| {t} | {objs[t]['tipo']} | " + " | ".join(_celda(resultados.get((c, t))) for c in cols)
                      + f" | {resumen[t]['detectores']} | {_clasificar(resumen[t])} |")
    (SALIDA / f"matriz_iter{it}.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    (SALIDA / "matriz.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def _escribir_panel(run_id, it, objs, activas, refutadas, resultados, resumen, afirm, parada, ctx):
    validas = [h for h in activas if h["id"] not in refutadas]
    filas = []
    for t, m in objs.items():
        filas.append({"id": t, "desc": m.get("desc", ""), "tipo": m["tipo"],
                      "res": [(_celda(resultados.get((h["id"], t)))) for h in validas],
                      "clasificacion": _clasificar(resumen[t]), "detectores": resumen[t]["detectores"],
                      "por": resumen[t]["por"]})
    panel = {"origen": "agente", "run_id": run_id, "fecha": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
             "iteraciones": it, "parada": parada, "semilla": 202611,
             "hipotesis": [{"id": h["id"], "origen": h.get("origen"), "enunciado": h.get("enunciado")} for h in validas],
             "rechazadas": [{"id": k, "motivo": v} for k, v in refutadas.items()],
             "filas": filas,
             "afirmaciones": [{"id": a["id"], "origen": a.get("origen"), "texto": a.get("enunciado"),
                               "estado": a["estado"], "cumplen": a.get("total"), "contraejemplo": a.get("contraejemplo")}
                              for a in afirm],
             "entorno": ctx, "comando": "bash run_all.sh   (o: docker compose up --build)"}
    destino = RAIZ / "experiments" / "resultados" / "panel.json"
    destino.write_text(json.dumps(panel, ensure_ascii=False, indent=1), encoding="utf-8")
