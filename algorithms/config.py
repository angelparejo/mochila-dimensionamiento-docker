"""Parámetros globales del experimento."""

SEED = 202611

REPETICIONES = 5
CALENTAMIENTO = 1

# Piloto (Parte 1)
PILOTO = {
    "instancias": 10,
    "serie_A": [(15, 75), (100, 500), (500, 2500), (1000, 5000)],
    "serie_B": [(200, 500), (200, 1000), (200, 2000), (200, 4000)],
    "serie_C": [(10, 50), (14, 70), (18, 90)],
    "tipos": ["no_correlacionada"],
    "memoria": False,
}

# Parte 2
PARTE2 = {
    "instancias": 30,
    "serie_A": [(15, 75), (100, 500), (500, 2500), (1000, 5000)],
    "serie_B": [(200, W) for W in range(500, 4001, 500)],
    "serie_C": [(10, 50), (14, 70), (18, 90)],
    "tipos": ["no_correlacionada", "correlacionada", "adversa_voraz"],
    "memoria": True,
}

# Prueba rápida de funcionamiento
RAPIDO = {
    "instancias": 3,
    "serie_A": [(15, 75), (100, 500), (200, 1000)],
    "serie_B": [(100, 250), (100, 500), (100, 1000)],
    "serie_C": [(10, 50), (14, 70)],
    "tipos": ["no_correlacionada", "correlacionada"],
    "memoria": True,
}

MODOS = {"piloto": PILOTO, "parte2": PARTE2, "rapido": RAPIDO}
