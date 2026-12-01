# Cambios de código propuestos a partir del Prompt 4

Propuesta para que el equipo decida. **Aplicada el 30/11/2026 por decisión del equipo.** El archivo `cambio_propuesto.patch` la contiene completa.

## Problema

La revisión de Gemini (caso 1) mostró que nuestro `algorithms/knapsack.py` tiene el mismo defecto que la versión A:

| Entrada | Hoy | Según el contrato |
|---|---|---|
| `w=(1, 2), v=(3, 4), W=5` (tuplas) | Devuelve `(9, [0, 1])` | `ValueError` |
| `w=None` | `TypeError` | `ValueError` |
| `w=5` | `TypeError` | `ValueError` |

El chequeo de `bool` ya estaba en el repositorio. Solo falta revisar que `w` y `v` sean listas.

## Cambio 1 · `algorithms/knapsack.py`

```python
def _validar(w, v, W):
    if not isinstance(w, list) or not isinstance(v, list):
        raise ValueError("w y v deben ser listas")
    if len(w) != len(v):
        ...
```

Como todos los algoritmos y los nueve mutantes usan `_validar`, el cambio los cubre a todos a la vez.

## Cambio 2 · `agent/run_hyp.py`

Se agregan tres entradas inválidas a `INVALIDAS` para que la hipótesis `H-INV` del agente vea este caso:

```python
((1, 2), (3, 4), 5), ([1, 2], (3, 4), 5), (None, [3], 5)
```

## Cambio 3 · `tests/test_entrada_no_lista.py` (nuevo)

Comprueba que cada algoritmo lanza `ValueError` con tuplas, con una lista y una tupla, con `None` y con un entero.

## Comprobación

| Prueba | Sin el cambio 1 | Con los cambios 1, 2 y 3 |
|---|---|---|
| `pytest` | 288 pasan | 304 pasan |
| `H-INV` ampliada sobre la PD correcta | Falla con `TypeError` | Pasa |
| Agente completo | — | 8/8 mutantes detectados, 0 falsos positivos, parada (a) |

## Cómo aplicarlo (si el equipo lo aprueba)

```bash
git apply revision_p4/cambio_propuesto.patch
python -m pytest -q
git commit -am "Validación: w y v deben ser listas (hallazgo del Prompt 4)"
```

## Texto sugerido para el informe

> En el Prompt 4, Gemini revisó tres versiones de la función. En B y C señaló la línea exacta del error sembrado y dio una entrada que lo demuestra; ambas se confirmaron al ejecutarlas. En la versión de control A no encontró errores de lógica, pero sí tres defectos reales de validación que el equipo no había sembrado: acepta booleanos, acepta tuplas y lanza `TypeError` en lugar de `ValueError`. Al revisarlos descubrimos que nuestro código base tenía uno de ellos y que la hipótesis de entradas inválidas del agente no lo cubría. Lo corregimos y agregamos esas entradas al catálogo. No hubo falsos positivos. Sí hubo dos imprecisiones que solo se detectaron al ejecutar, lo que confirma que el juicio final debe quedar en el equipo.
