"""Importa las respuestas de IA grabadas en logs/ia/IA-*.json y las convierte en hipótesis ejecutables.

Uso: python -m agent.ia_importar   (valida los registros, calcula la huella y lista las hipótesis)

Formato de cada registro (ver bitacora): id, fecha, herramienta, modelo, responsable, prompt_id,
version_codigo, prompt, respuesta (texto exacto, sin editar), semaforo.
P1 → afirmaciones (V4) · P2 → propiedades de la tabla · P3 → casos límite · P4 → se clasifica a mano.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "logs" / "ia"
CAMPOS = ["id", "herramienta", "modelo", "responsable", "prompt_id", "prompt", "respuesta", "semaforo"]
FAMILIA_AF = "aleatoria+frontera+adversa_voraz+estructurada+iguales+potencias_de_2"


def _extraer_json(texto):
    m = re.search(r"\[.*\]", texto, re.S)
    if not m:
        raise ValueError("la respuesta no contiene un arreglo JSON")
    return json.loads(m.group(0))


def registros():
    out = []
    for p in sorted(CARPETA.glob("IA-*.json")):
        r = json.loads(p.read_text(encoding="utf-8"))
        faltan = [c for c in CAMPOS if c not in r]
        r["_archivo"] = p.name
        r["_faltan"] = faltan
        r["_sha256"] = hashlib.sha256(r.get("respuesta", "").encode("utf-8")).hexdigest()
        out.append(r)
    return out


def formalizaciones():
    p = CARPETA / "formalizaciones_equipo.json"
    return json.loads(p.read_text(encoding="utf-8")).get("formalizaciones", []) if p.exists() else []


def hipotesis():
    hs = []
    for r in registros():
        pid = r.get("prompt_id")
        if pid not in ("P1", "P2", "P3"):
            continue
        try:
            datos = _extraer_json(r["respuesta"])
        except Exception as e:
            hs.append({"id": f"{r['id']}", "tipo_chequeo": "NO_EJECUTABLE", "origen": f"ia:{r['modelo']}",
                       "enunciado": f"respuesta no interpretable: {e}"})
            continue
        base = {"origen": f"ia:{r['modelo']}", "registro": r["_archivo"], "sha256": r["_sha256"][:12]}
        if pid == "P1":
            for a in datos:
                hs.append({**base, "id": f"{r['id']}:{a.get('id')}", "tipo_chequeo": "AFIRMACION",
                           "expr": a.get("condicion_python"), "fraccion": a.get("fraccion"),
                           "familia": FAMILIA_AF, "n_casos": 6000, "enunciado": a.get("enunciado"),
                           "confianza_ia": a.get("confianza")})
        elif pid == "P2":
            for a in datos:
                if a.get("verificacion_python"):
                    hs.append({**base, "id": f"{r['id']}:{a.get('id')}", "tipo_chequeo": "PROP_TABLA",
                               "expr": a["verificacion_python"], "familia": "aleatoria", "n_casos": 300,
                               "enunciado": a.get("enunciado"), "detectaria_segun_ia": a.get("detectaria")})
                else:
                    hs.append({**base, "id": f"{r['id']}:{a.get('id')}", "tipo_chequeo": "NO_EJECUTABLE",
                               "enunciado": a.get("enunciado")})
        elif pid == "P3":
            casos = [{"id": a.get("id"), "w": a["w"], "v": a["v"], "W": a["W"],
                      "esperado": a["resultado_esperado"]} for a in datos]
            hs.append({**base, "id": f"{r['id']}:casos", "tipo_chequeo": "CASOS", "casos": casos,
                       "enunciado": f"{len(casos)} casos límite e inválidos propuestos por la IA (se compara V, no S)"})
    for fz in formalizaciones():
        hs.append({"id": fz["id"], "tipo_chequeo": "AFIRMACION", "expr": fz["expr"], "fraccion": fz.get("fraccion"),
                   "familia": FAMILIA_AF, "n_casos": 6000, "origen": "humano (formalización de una afirmación de IA)",
                   "enunciado": fz["enunciado"], "autor": fz.get("autor"), "basada_en": fz.get("basada_en")})
    return hs


if __name__ == "__main__":
    rs = registros()
    for r in rs:
        print(f"{r['_archivo']}: {r.get('prompt_id')} · {r.get('modelo')} · sha256 {r['_sha256'][:12]}"
              + (f" · FALTAN CAMPOS: {r['_faltan']}" if r["_faltan"] else ""))
    hs = hipotesis()
    print(f"{len(hs)} hipótesis derivadas")
    sys.exit(1 if any(r["_faltan"] for r in rs) else 0)
