"""Pruebas del banco de mutantes y del ejecutor del agente."""

import importlib
import json
import random

import pytest

from agent import executor
from algorithms.referencias import fuerza_bruta
from validators import v1_factibilidad as V1, v3_optimalidad as V3

MUTANTES = ["M1_frontera", "M2_condicion", "M3_misma_fila", "M4_reconstruccion", "M6_fila_inicial", "M7_indice_negativo"]


def _instancias():
    r = random.Random(202611)
    return [([r.randint(1, 15) for _ in range(n)], [r.randint(1, 30) for _ in range(n)], r.randint(0, 40))
            for n in [r.randint(0, 10) for _ in range(300)]]


@pytest.mark.parametrize("nombre", MUTANTES)
def test_cada_mutante_es_detectado_por_algun_validador(nombre):
    mod = importlib.import_module(f"mutants.{nombre}")
    detectado = False
    for w, v, W in _instancias():
        try:
            V, S = mod.mochila(w, v, W)
        except IndexError:
            detectado = True
            break
        if not V1.validar(w, v, W, V, S).acepta or not V3.validar(w, v, W, V).acepta:
            detectado = True
            break
    assert detectado


def test_mutante_equivalente_no_es_rechazado():
    mod = importlib.import_module("mutants.M8_equivalente")
    for w, v, W in _instancias():
        V, S = mod.mochila(w, v, W)
        assert V1.validar(w, v, W, V, S).acepta and V == fuerza_bruta(w, v, W)[0]


def test_ejecutor_distingue_error_de_ejecucion():
    r, _, _ = executor.correr({"tipo_chequeo": "V1", "familia": "aleatoria", "n_casos": 20}, "M9_dimension")
    assert r["estado"] == "error_ejecucion" and "IndexError" in r["motivo"]


def test_ejecutor_pasa_implementacion_correcta():
    r, _, _ = executor.correr({"tipo_chequeo": "V1", "familia": "aleatoria", "n_casos": 50}, "correcta_pd")
    assert r["estado"] == "pasa" and r["rechazos"] == 0


def test_ejecutor_corre_sin_variables_heredadas(monkeypatch):
    monkeypatch.setenv("SECRETO_DE_PRUEBA", "no-debe-llegar")
    assert "SECRETO_DE_PRUEBA" not in executor.ENTORNO
