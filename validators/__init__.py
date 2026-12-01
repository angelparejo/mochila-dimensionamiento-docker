"""Validadores deterministas. Cada uno devuelve un Veredicto(estado, motivo).

estado ∈ {"acepta", "rechaza", "sin_evidencia"}. Los validadores no confían en la
implementación auditada: solo reciben la entrada y lo que ésta afirma (V, S, dp...).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Veredicto:
    estado: str
    motivo: str = ""

    @property
    def acepta(self):
        return self.estado == "acepta"


ACEPTA = "acepta"
RECHAZA = "rechaza"
SIN_EVIDENCIA = "sin_evidencia"
