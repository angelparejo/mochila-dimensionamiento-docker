"""Pruebas unitarias (U), de propiedades (P) y diferencial (D)."""

import random

import pytest
from hypothesis import given, strategies as st

from algorithms.config import SEED
from algorithms.knapsack import (
    ALGORITMOS, fuerza_bruta, mochila_pd, mochila_pd_una_fila,
    voraz_densidad, voraz_valor,
)

TODOS = list(ALGORITMOS.values())
NOMBRES = list(ALGORITMOS.keys())


# U1–U4: casos límite, para los cuatro algoritmos

@pytest.mark.parametrize("alg", TODOS, ids=NOMBRES)
def test_u1_sin_objetos(alg):
    assert alg([], [], 10) == (0, [])


@pytest.mark.parametrize("alg", TODOS, ids=NOMBRES)
def test_u2_capacidad_cero(alg):
    assert alg([1, 2], [5, 6], 0) == (0, [])


@pytest.mark.parametrize("alg", TODOS, ids=NOMBRES)
def test_u3_ningun_objeto_cabe(alg):
    assert alg([11, 12, 20], [5, 6, 7], 10) == (0, [])


@pytest.mark.parametrize("alg", TODOS, ids=NOMBRES)
def test_u4_objeto_igual_a_W(alg):
    assert alg([10], [7], 10) == (7, [0])


# U5: caso de microservicios (sección 2)

SERVICIOS_W = [2048, 1024, 4096, 3072, 6144, 5120, 1024, 2048]
SERVICIOS_V = [90, 85, 95, 60, 70, 30, 40, 55]


def test_u5_caso_microservicios():
    assert mochila_pd(SERVICIOS_W, SERVICIOS_V, 16384) == (435, [0, 1, 2, 4, 6, 7])
    assert voraz_densidad(SERVICIOS_W, SERVICIOS_V, 16384)[0] == 425
    assert voraz_valor(SERVICIOS_W, SERVICIOS_V, 16384)[0] == 400


# U6–U7: contraejemplos de los voraces

def test_u6_falla_densidad():
    w, v = [10, 20, 30], [60, 100, 120]  # Cormen et al. (2009), Fig. 16.2
    assert voraz_densidad(w, v, 50) == (160, [0, 1])
    assert mochila_pd(w, v, 50) == (220, [1, 2])


def test_u7_falla_valor():
    w, v = [50, 25, 25], [100, 60, 60]
    assert voraz_valor(w, v, 50) == (100, [0])
    assert mochila_pd(w, v, 50) == (120, [1, 2])


# U8: precondiciones

ENTRADAS_INVALIDAS = [
    ([1, 2], [1], 5),        # longitudes distintas
    ([0, 2], [1, 1], 5),     # peso 0
    ([1, 2], [1, -3], 5),    # valor negativo
    ([1, 2], [1, 1], -1),    # W < 0
    ([1.5, 2], [1, 1], 5),   # peso no entero
]


@pytest.mark.parametrize("alg", TODOS, ids=NOMBRES)
@pytest.mark.parametrize("w,v,W", ENTRADAS_INVALIDAS)
def test_u8_precondiciones(alg, w, v, W):
    with pytest.raises(ValueError):
        alg(w, v, W)


# U9–U11: ejemplos de la bibliografía

def test_u9_gomez_fuentes_figura_6_10():
    w, v = [1, 2, 5, 6, 7], [1, 6, 18, 22, 28]
    ultima_fila = [mochila_pd_una_fila(w, v, c) for c in range(12)]
    assert ultima_fila == [0, 1, 6, 7, 7, 18, 22, 28, 29, 34, 35, 40]
    assert mochila_pd(w, v, 11) == (40, [2, 3])


def test_u10_brassard_bratley():
    w, v = [6, 5, 5], [8, 5, 5]
    assert voraz_densidad(w, v, 10)[0] == 8
    assert mochila_pd(w, v, 10)[0] == 10


# Carga de un barco de Wu (2023, p. 634, Tabla 1)
WU_W, WU_V, WU_CAPACIDAD = [8, 4, 3, 4, 2], [7, 5, 5, 3, 2], 10


def test_u11_wu_carga_barco():
    assert mochila_pd(WU_W, WU_V, WU_CAPACIDAD)[0] == 12
    assert voraz_densidad(WU_W, WU_V, WU_CAPACIDAD)[0] == 12
    assert voraz_valor(WU_W, WU_V, WU_CAPACIDAD)[0] == 9


# P1–P3: propiedades con Hypothesis

instancias = st.integers(min_value=0, max_value=12).flatmap(
    lambda n: st.tuples(
        st.lists(st.integers(1, 30), min_size=n, max_size=n),
        st.lists(st.integers(1, 100), min_size=n, max_size=n),
        st.integers(0, 120),
    )
)

HEURISTICAS = [mochila_pd, voraz_densidad, voraz_valor]


@given(instancias)
def test_p1_factibilidad(inst):
    w, v, W = inst
    for alg in HEURISTICAS:
        _, S = alg(w, v, W)
        assert len(set(S)) == len(S)
        assert all(0 <= i < len(w) for i in S)
        assert sum(w[i] for i in S) <= W


@given(instancias)
def test_p2_cota_optimalidad(inst):
    w, v, W = inst
    V_pd = mochila_pd(w, v, W)[0]
    assert V_pd >= voraz_densidad(w, v, W)[0]
    assert V_pd >= voraz_valor(w, v, W)[0]
    assert V_pd == mochila_pd_una_fila(w, v, W)


@given(instancias)
def test_p3_consistencia(inst):
    w, v, W = inst
    for alg in HEURISTICAS:
        V, S = alg(w, v, W)
        assert V == sum(v[i] for i in S)


# D1: PD frente a fuerza bruta

def _casos_diferenciales():
    rng = random.Random(SEED)
    casos = []
    for _ in range(200):
        n = rng.randint(1, 18)
        w = [rng.randint(1, 30) for _ in range(n)]
        v = [rng.randint(1, 100) for _ in range(n)]
        casos.append((w, v, rng.randint(0, 15 * n)))
    for n in (19, 19, 20, 20):
        w = [rng.randint(1, 30) for _ in range(n)]
        v = [rng.randint(1, 100) for _ in range(n)]
        casos.append((w, v, 8 * n))
    return casos


@pytest.mark.parametrize("w,v,W", _casos_diferenciales())
def test_d1_pd_igual_fuerza_bruta(w, v, W):
    V_pd, S_pd = mochila_pd(w, v, W)
    assert V_pd == fuerza_bruta(w, v, W)[0]
    assert sum(w[i] for i in S_pd) <= W
    assert sum(v[i] for i in S_pd) == V_pd


@pytest.mark.parametrize("n,W", [(15, 75), (100, 500), (200, 1000)])
def test_u12_familia_adversa_engana_al_voraz_por_densidad(n, W):
    from algorithms.generador import instancias_punto
    for w, v in instancias_punto(SEED, "A", "adversa_voraz", n, W, 5):
        assert len(w) == len(v) == n
        assert voraz_densidad(w, v, W)[0] < mochila_pd(w, v, W)[0] / 2
