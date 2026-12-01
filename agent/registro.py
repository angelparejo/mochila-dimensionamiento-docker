"""Registro JSONL: una línea por evento, con lo necesario para reproducir (commit, semilla, versiones)."""

import datetime as dt
import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LOG = RAIZ / "logs" / "agent.jsonl"


def _commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              cwd=RAIZ, timeout=5).stdout.strip() or "sin_git"
    except Exception:
        return "sin_git"


def contexto():
    req = RAIZ / "requirements.txt"
    return {"git_commit": _commit(), "python": platform.python_version(), "so": platform.platform(),
            "deps_sha": hashlib.sha256(req.read_bytes()).hexdigest()[:12] if req.exists() else None}


class Registro:
    def __init__(self, run_id, ruta=LOG):
        self.run_id, self.ruta = run_id, ruta
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        self.ctx = contexto()

    def evento(self, tipo, **datos):
        linea = {"ts": dt.datetime.now().astimezone().isoformat(timespec="seconds"), "run_id": self.run_id,
                 "evento": tipo, **datos}
        if tipo in ("inicio", "parada"):
            linea.update(self.ctx)
        with open(self.ruta, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(linea, ensure_ascii=False) + "\n")
        return linea
