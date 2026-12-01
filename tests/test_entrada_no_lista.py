import pytest

from algorithms.knapsack import ALGORITMOS


@pytest.mark.parametrize("w, v, W", [((1, 2), (3, 4), 5), ([1, 2], (3, 4), 5), (None, [3], 5), (5, [3], 5)])
@pytest.mark.parametrize("nombre", sorted(ALGORITMOS))
def test_entrada_no_lista_lanza_valueerror(nombre, w, v, W):
    with pytest.raises(ValueError):
        ALGORITMOS[nombre](w, v, W)
