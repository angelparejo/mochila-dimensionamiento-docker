"""Ejecutor: corre cada (hipótesis, objetivo) en un proceso separado y aislado.

- python -I (modo aislado: sin PYTHONPATH, sin directorio actual, sin site del usuario).
- Entorno mínimo: no se heredan variables (ni credenciales, ni proxies).
- Límite de tiempo por ejecución.
- Dentro de Docker (docker-compose.yml) además: sin red, sistema de archivos de solo lectura,
  sin capacidades y con límite de procesos y memoria.
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUNNER = RAIZ / "agent" / "run_hyp.py"
TIMEOUT_S = int(os.environ.get("LUPA_TIMEOUT", "60"))
ENTORNO = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONHASHSEED": "0", "LANG": "C.UTF-8",
           "PYTHONDONTWRITEBYTECODE": "1"}


def correr(hipotesis, objetivo):
    cmd = [sys.executable, "-I", str(RUNNER), json.dumps(hipotesis, ensure_ascii=False), objetivo]
    t0 = time.perf_counter()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT_S, env=ENTORNO, cwd=str(RAIZ))
    except subprocess.TimeoutExpired:
        return {"estado": "tiempo_agotado", "motivo": f"superó {TIMEOUT_S} s"}, time.perf_counter() - t0, cmd
    dur = time.perf_counter() - t0
    if p.returncode != 0:
        ultima = (p.stderr.strip().splitlines() or ["(sin mensaje)"])[-1]
        estado = "no_ejecuta" if ("SyntaxError" in p.stderr or "ImportError" in p.stderr
                                  or "ModuleNotFoundError" in p.stderr) else "error_ejecucion"
        return {"estado": estado, "motivo": ultima}, dur, cmd
    try:
        return json.loads(p.stdout.strip().splitlines()[-1]), dur, cmd
    except (json.JSONDecodeError, IndexError):
        return {"estado": "error_ejecucion", "motivo": "salida no interpretable"}, dur, cmd
