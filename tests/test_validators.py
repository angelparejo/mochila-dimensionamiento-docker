"""Pruebas de los validadores: cada uno con casos positivos y al menos cuatro negativos
(salidas alteradas a propósito que el validador DEBE rechazar). Requisito 3 de la guía."""

import copy

import pytest
from hypothesis import given, strategies as st

from algorithms.knapsack import mochila_pd, mochila_pd_tabla
from validators import v1_factibilidad as V1
from validators import v2_tabla as V2
from validators import v3_optimalidad as V3
from validators import v4_afirmaciones as V4

# Caso base: microservicios de la Bitácora 2 (óptimo 435) y ejemplo de Cormen (óptimo 220)
W_MS = 16384
w_ms = [2048, 1024, 4096, 3072, 6144, 5120, 1024, 2048]
v_ms = [90, 85, 95, 60, 70, 30, 40, 55]
w_c, v_c, W_c = [10, 20, 30], [60, 100, 120], 50

instancia = st.integers(0, 8).flatmap(lambda n: st.tuples(
    st.lists(st.integers(1, 15), min_size=n, max_size=n),
    st.lists(st.integers(1, 30), min_size=n, max_size=n),
    st.integers(0, 40)))


# ---------- V1 Factibilidad ----------
def test_v1_positivo_microservicios():
    V, S = mochila_pd(w_ms, v_ms, W_MS)
    assert V1.validar(w_ms, v_ms, W_MS, V, S).acepta


@given(instancia)
def test_v1_positivo_propiedad(inst):
    w, v, W = inst
    V, S = mochila_pd(w, v, W)
    assert V1.validar(w, v, W, V, S).acepta


@pytest.mark.parametrize("V, S, motivo", [
    (220, [1, 1], "repetido"),            # índice repetido
    (220, [1, 3], "fuera de rango"),      # índice fuera de rango
    (280, [0, 1, 2], "excede"),           # excede la capacidad (pesa 60 > 50)
    (230, [1, 2], "inconsistente"),       # valor reportado ≠ suma
    (220, [-1, 2], "fuera de rango"),     # índice negativo
    (220, [1.0, 2], "no entero"),         # índice no entero
])
def test_v1_negativos(V, S, motivo):
    r = V1.validar(w_c, v_c, W_c, V, S)
    assert r.estado == "rechaza" and motivo in r.motivo


# ---------- V2 Certificado de tabla ----------
def test_v2_positivo_microservicios():
    V, S, dp = mochila_pd_tabla(w_ms, v_ms, W_MS)
    assert V2.validar(w_ms, v_ms, W_MS, V, dp).acepta


@given(instancia)
def test_v2_positivo_propiedad(inst):
    w, v, W = inst
    V, S, dp = mochila_pd_tabla(w, v, W)
    assert V2.validar(w, v, W, V, dp).acepta


def _tabla_cormen():
    return mochila_pd_tabla(w_c, v_c, W_c)


def test_v2_negativo_celda_alterada():
    V, S, dp = _tabla_cormen(); dp[2][35] += 1
    assert not V2.validar(w_c, v_c, W_c, V, dp).acepta


def test_v2_negativo_fila0_no_nula():
    V, S, dp = _tabla_cormen(); dp[0][10] = 60
    assert "fila 0" in V2.validar(w_c, v_c, W_c, V, dp).motivo


def test_v2_negativo_dimensiones():
    V, S, dp = _tabla_cormen(); dp = [f[:-1] for f in dp]
    assert "dimensiones" in V2.validar(w_c, v_c, W_c, V, dp).motivo


def test_v2_negativo_valor_final():
    V, S, dp = _tabla_cormen()
    assert not V2.validar(w_c, v_c, W_c, V + 1, dp).acepta


def test_v2_negativo_tabla_no_acotada():
    # Tabla de la mochila NO acotada (reutiliza objetos): debe rechazarse
    w, v, W = [3], [10], 6
    dp = [[0] * 7, [0, 0, 0, 10, 10, 10, 20]]
    assert not V2.validar(w, v, W, 20, dp).acepta


# ---------- V3 Optimalidad diferencial ----------
def test_v3_positivo():
    assert V3.validar(w_c, v_c, W_c, 220).acepta


@pytest.mark.parametrize("V", [160, 219, 221, 280])   # subóptimos e imposibles
def test_v3_negativos(V):
    assert V3.validar(w_c, v_c, W_c, V).estado == "rechaza"


def test_v3_sin_evidencia_fuera_de_dominio(monkeypatch):
    monkeypatch.setattr(V3, "LIMITE_N_FUERZA_BRUTA", 2)
    monkeypatch.setattr(V3, "LIMITE_SV", 10)
    assert V3.validar(w_c, v_c, W_c, 220).estado == "sin_evidencia"


# ---------- V4 Afirmaciones y contraejemplos ----------
def test_v4_positivo_contraejemplo_real():
    # "el voraz por densidad obtiene al menos 1/2 del óptimo" es falso: voraz 2, óptimo 100
    assert V4.comprobar_contraejemplo([1, 100], [2, 100], 100, 0.5).acepta


@pytest.mark.parametrize("w, v, W, f", [
    ([1, 2], [3, 4], 3, 1),        # el voraz SÍ es óptimo aquí: no es contraejemplo
    ([0, 2], [3, 4], 3, 1),        # peso 0: instancia inválida
    ([1, 2], [3, -4], 3, 1),       # valor negativo: instancia inválida
    ([1, 2], [3, 4], -1, 1),       # W negativo: instancia inválida
    ([True, 2], [3, 4], 3, 1),     # booleano como peso: inválida
])
def test_v4_negativos(w, v, W, f):
    assert not V4.comprobar_contraejemplo(w, v, W, f).acepta


def test_v4_sin_evidencia_si_ninguna_instancia_cumple():
    r, cumplen, _ = V4.evaluar_afirmacion("len(w) > 99", None, [([1], [1], 1)])
    assert r.estado == "sin_evidencia" and cumplen == 0


def test_v4_no_verificable_sin_condicion():
    r, _, _ = V4.evaluar_afirmacion(None, None, [([1], [1], 1)])
    assert r.estado == "sin_evidencia" and "no verificable" in r.motivo
