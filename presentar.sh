#!/usr/bin/env bash
# Lupa 0/1 · Presentación guiada de extremo a extremo.
# Ejecuta el sistema paso a paso, explica cada resultado y termina abriendo el panel en el navegador.
#
# Uso:  bash presentar.sh               pausa con Enter entre pasos (para exponer)
#       bash presentar.sh --sin-pausa   corre todo seguido (para ensayar)
#       bash presentar.sh --sin-pruebas omite el paso de pytest (ahorra 10 s)
# Opciones del panel: PUERTO=8090 o HOST=0.0.0.0 delante del comando.
set -uo pipefail
cd "$(dirname "$0")"

PAUSA=1; PRUEBAS=1
for a in "$@"; do
  [ "$a" = "--sin-pausa" ] && PAUSA=0
  [ "$a" = "--sin-pruebas" ] && PRUEBAS=0
done
P="${PUERTO:-8080}"
N=$'\e[1m'; A=$'\e[33m'; V=$'\e[32m'; R=$'\e[31m'; C=$'\e[36m'; G=$'\e[90m'; F=$'\e[0m'

paso()  { echo; echo "${N}${A}━━━ $1 ━━━${F}"; }
dice()  { echo "${C}» $1${F}"; }
pausa() { [ "$PAUSA" = 1 ] && read -rp "${G}   (Enter para continuar)${F} " _; }
cmd()   { echo; echo "${N}\$ $*${F}"; }

if [ -z "${VIRTUAL_ENV:-}" ] && [ -f .venv/bin/activate ]; then . .venv/bin/activate; fi

# ---------------------------------------------------------------------------
paso "Lupa 0/1 · auditor de programas de la mochila 0/1"
dice "La mochila 0/1: una maleta con límite de peso; cada objeto va completo o no va."
dice "Lupa recibe un programa que dice resolverla y busca errores con evidencia:"
dice "propone pruebas, las ejecuta aisladas, los validadores deciden y el agente corrige su plan."
dice "Vamos a verlo de principio a fin y terminar en el panel de resultados."
pausa

# ---------------------------------------------------------------------------
if [ "$PRUEBAS" = 1 ]; then
  paso "1. ¿El propio sistema es confiable? Sus pruebas automáticas"
  dice "Antes de auditar a otros, nos auditamos: algoritmos, validadores (con pruebas donde DEBEN rechazar) y agente."
  cmd "python -m pytest -q"
  python -m pytest -q -p no:cacheprovider 2>&1 | tail -n 1
  dice "Todas en verde. Cada validador tiene al menos 4 pruebas negativas: salidas alteradas que debe rechazar."
  pausa
fi

# ---------------------------------------------------------------------------
paso "2. El ciclo completo del agente: proponer → ejecutar → verificar → corregir"
dice "Audita 11 programas a la vez: 2 correctos, 8 con errores sembrados (mutantes) y 1 equivalente."
dice "Un mutante es un simulacro de incendio: un error puesto a propósito para comprobar que la alarma suena."
dice "El equivalente está escrito distinto pero funciona igual: si lo acusamos, el error sería NUESTRO."
pausa
cmd "python -m agent auditar"
SALIDA="$(mktemp)"
python -m agent auditar > "$SALIDA" 2>&1
grep -E "^\[Iteración|RECHAZADA|corregir|NO VERIFICABLE|^Parada" "$SALIDA" | sed \
  -e "s/^\(\[Iteración.*\)/${N}\1${F}/" -e "s/\(.*RECHAZADA.*\)/${R}\1${F}/" -e "s/^\(Parada.*\)/${V}${N}\1${F}/"
echo "${G}   (salida resumida; completa en: $SALIDA)${F}"
echo
dice "Iteración 1: empieza con 4 pruebas del equipo."
dice "H-S-IDENT exigía la misma maleta que la fuerza bruta, pero con empates hay varias maletas óptimas:"
dice "acusó al programa equivalente, así que el agente la descartó por FALSA. Nadie lo hizo a mano."
dice "Corregir: algunos errores tenían un solo detector → agrega pruebas nuevas y las 13 propuestas grabadas de Gemini."
dice "Iteración 2: con las pruebas nuevas, cada error queda atrapado por al menos dos pruebas independientes."
pausa

# ---------------------------------------------------------------------------
paso "3. Matriz de detección: ¿a quién atrapó y a quién no?"
python - <<'EOF'
import json
d = json.load(open("experiments/resultados/panel.json", encoding="utf-8"))
print(f"  {'Programa':<22}{'Tipo':<13}{'Detectores':>10}   Clasificación")
for f in d["filas"]:
    print(f"  {f['id']:<22}{f['tipo']:<13}{f['detectores']:>10}   {f['clasificacion']}")
vp = sum(f["clasificacion"] == "verdadero positivo" for f in d["filas"])
mut = sum(f["tipo"] == "mutante" for f in d["filas"])
fp = sum(f["clasificacion"] == "falso positivo" for f in d["filas"])
print(f"\n  Resultado: {vp}/{mut} errores detectados · {fp} falsos positivos · parada {d['parada'][:3]}")
EOF
echo
dice "Verdadero positivo: tenía un error y lo atrapamos. Verdadero negativo: estaba bien y no lo acusamos."
dice "M4 tiene solo 2 detectores: es el error más difícil. Ahora vemos por qué."
pausa

# ---------------------------------------------------------------------------
paso "4. Zoom a un error: el mutante M4"
dice "A M4 le quitamos una línea: al armar la maleta no resta el peso de lo que mete."
cmd "python -m agent auditar --codigo mutants/M4_reconstruccion.py"
python -m agent auditar --codigo mutants/M4_reconstruccion.py 2>&1 | grep -E "VEREDICTO" \
  | sed -e "s/\(VEREDICTO.*\)/${R}${N}\1${F}/"
python - <<'EOF'
import json
ev = [json.loads(l) for l in open("logs/agent.jsonl", encoding="utf-8")]
run = ev[-1]["run_id"]
for e in ev:
    if e.get("run_id") == run and e.get("evento") == "ejecutar" and e.get("contraejemplo"):
        c = e["contraejemplo"]
        print(f"  Prueba que lo atrapó: {e['hyp_id']} · falló en {e['rechazos']} de {e['n_casos']} casos")
        print(f"  Caso concreto: pesos {c['w']}, valores {c['v']}, capacidad {c['W']} → {c.get('motivo', '')}")
        break
EOF
echo
dice "El valor que da (30) es el óptimo: la prueba que compara valores NO lo ve."
dice "Lo atrapa V1, que revisa la maleta: mete pesos 8 y 5 en capacidad 10. Pesan 13. No caben."
dice "Lección: comparar solo el número no basta; por eso hay validadores distintos."
pausa

# ---------------------------------------------------------------------------
paso "5. Sin falsas alarmas: el programa correcto y el equivalente"
for obj in correcta_pd mutants/M8_equivalente.py; do
  cmd "python -m agent auditar --codigo $obj"
  python -m agent auditar --codigo "$obj" 2>&1 | grep VEREDICTO | sed -e "s/\(.*\)/${V}\1${F}/"
done
echo
dice "Ninguno es acusado. Y el veredicto nunca dice 'es correcto': dice que no encontró errores en lo probado."
pausa

# ---------------------------------------------------------------------------
paso "6. Afirmaciones sobre el voraz: ¿son ciertas?"
dice "Se dice que el voraz (lo que más vale por kilo primero) 'siempre logra al menos la mitad del óptimo'."
cmd "python -m agent afirmacion \"el voraz logra la mitad\" --condicion True --fraccion 0.5"
python -m agent afirmacion "el voraz logra la mitad" --condicion True --fraccion 0.5 2>/dev/null \
  | python -c "import json,sys; r=json.load(sys.stdin); print('  Estado:', r['estado'].upper()); print('  ', r['motivo'])"
echo
dice "Basta UN caso para demostrar que es falsa. Mil casos que pasan no demuestran que sea verdadera."
dice "Gemini también se equivocó: rotuló un caso como 'falla del voraz' y al ejecutarlo el voraz era óptimo."
pausa

# ---------------------------------------------------------------------------
paso "7. Trazabilidad: todo queda registrado"
python - <<'EOF'
import json
ev = [json.loads(l) for l in open("logs/agent.jsonl", encoding="utf-8")]
p = next(e for e in reversed(ev) if e.get("evento") == "parada" and "todos los mutantes" in e.get("motivo", ""))
print(f"  Eventos registrados: {len(ev)} líneas en logs/agent.jsonl")
print(f"  Última corrida completa: {p['run_id']}  ·  semilla 202611")
print(f"  Código: commit {p['git_commit']}  ·  Python {p['python']}  ·  dependencias {p['deps_sha']}")
EOF
dice "Con estos datos cualquiera puede repetir exactamente lo que acabamos de ver."
pausa

# ---------------------------------------------------------------------------
paso "8. El panel de resultados"
dice "El panel resume el ciclo completo. Es de solo lectura: no ejecuta nada ni permite subir código."
URL="http://localhost:$P"
echo
echo "   ${N}${V}Abran en el navegador:  $URL${F}"
echo "   ${G}(Ctrl+C aquí para cerrar el panel al terminar)${F}"
( sleep 1.5
  if command -v explorer.exe >/dev/null 2>&1; then explorer.exe "$URL" >/dev/null 2>&1
  elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$URL" >/dev/null 2>&1
  elif command -v open >/dev/null 2>&1; then open "$URL" >/dev/null 2>&1; fi ) &
PUERTO="$P" bash ver_panel.sh >/dev/null 2>&1

