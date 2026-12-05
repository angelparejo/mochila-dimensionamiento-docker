# Matriz de cobertura de pruebas · Lupa 0/1

Equipo 6 · sección 10 de la guía del proyecto integrador. Cada fila indica dónde está la prueba y cómo se reproduce.
Pruebas automáticas: `python -m pytest -q` → **307 pasan** (04/12/2026). Semilla: 202611.

Algoritmos cubiertos: PD con tabla (`mochila_pd`), PD de una fila (`mochila_pd_una_fila`), voraz por densidad y voraz por valor. La fuerza bruta (n ≤ 20) y la PD por valor (`algorithms/referencias.py`) sirven de referencia.

## 1. Caso normal

| Prueba | Entrada | Expectativa | Resultado | Referencia |
|---|---|---|---|---|
| U5 · microservicios (Bitácora 2) | 8 servicios, W = 16384 | PD = 435 con S = [0, 1, 2, 4, 6, 7]; densidad = 425; valor = 400 | Pasa | `tests/test_knapsack.py::test_u5_caso_microservicios` |
| U9 · Gómez Fuentes y Cervantes, fig. 6.10 | w = [1, 2, 5, 6, 7], v = [1, 6, 18, 22, 28], W = 11 | Última fila de la tabla igual a la del libro; óptimo 40 con S = [2, 3] | Pasa | `test_u9_gomez_fuentes_figura_6_10` |
| U11 · Wu (2023), carga de un barco | w = [8, 4, 3, 4, 2], v = [7, 5, 5, 3, 2], W = 10 | PD = 12; densidad = 12; valor = 9 | Pasa | `test_u11_wu_carga_barco` |
| P1–P3 · propiedades (Hypothesis) | n ≤ 12, w ∈ [1, 30], v ∈ [1, 100], W ≤ 120, generadas | S factible y sin repetidos (P1); PD ≥ voraces y PD = una fila (P2); V = Σv de S (P3) | Pasa | `test_p1_factibilidad`, `test_p2_cota_optimalidad`, `test_p3_consistencia` |
| Validadores, casos positivos | Microservicios, Cormen y instancias de Hypothesis | V1 y V2 aceptan la salida de la PD correcta; V3 acepta 220 en Cormen | Pasa | `tests/test_validators.py::test_v1_positivo_*`, `test_v2_positivo_*`, `test_v3_positivo` |

## 2. Caso límite

| Prueba | Condición | Expectativa | Evidencia |
|---|---|---|---|
| U3 · ningún objeto cabe | Todos los pesos > W | (0, []) en los 4 algoritmos | `test_u3_ningun_objeto_cabe` |
| U4 · objeto igual a W | w = [10], W = 10 | (7, [0]) en los 4 algoritmos: el `≤` de la condición | `test_u4_objeto_igual_a_W` |
| Familia `frontera` del agente | W es la suma exacta de un subconjunto, o igual a uno de los pesos | Detecta errores de frontera (`<` en vez de `≤`, `range(W)`) | `H-V1-FRONTERA` y `H-V3-FRONTERA` (300 instancias c/u); en `matriz_iter2.md`, H-V3-FRONTERA detecta M1 en 300/300 y M2 en 189/300 |
| Casos límite propuestos por Gemini (P3) | 23 casos límite, entre ellos empates (LIM-10) | El valor coincide en los 23; un S distinto por empate es válido | `logs/ia/IA-003.json`; hipótesis `IA-003:casos` (0/23 rechazos en la PD correcta) |
| V3 fuera de su dominio | n > 20 **y** Σv > 200 000 | **Sin evidencia**, nunca "acepta" por defecto | `test_v3_sin_evidencia_fuera_de_dominio` |

## 3. Entrada vacía o mínima

| Prueba | Aplicabilidad | Comportamiento esperado | Observado |
|---|---|---|---|
| U1 · sin objetos (n = 0) | Los 4 algoritmos | (0, []) | (0, []) · `test_u1_sin_objetos` |
| U2 · capacidad cero (W = 0) | Los 4 algoritmos | (0, []) | (0, []) · `test_u2_capacidad_cero` |
| Instancias generadas con n = 0 | Familia `aleatoria` del agente (n ∈ [0, 10]) y estrategia de Hypothesis (n ∈ [0, 12]) | Los validadores aceptan (0, []) | Incluidas en H-V1-FACT, H-V3-OPT y P1–P3 sin rechazos en la PD correcta |
| V4 sin instancias que cumplan | Una afirmación cuya condición nunca se cumple | **Sin evidencia** (no "verdadera") | `test_v4_sin_evidencia_si_ninguna_instancia_cumple` |

## 4. Entrada inválida

| Prueba | Qué la invalida | Cómo se rechaza | Evidencia |
|---|---|---|---|
| U8 · precondiciones | Longitudes distintas, peso 0, valor negativo, W < 0, peso no entero | `ValueError` en los 4 algoritmos (5 × 4 = 20 casos) | `test_u8_precondiciones` |
| Entrada que no es lista (hallazgo del Prompt 4) | Tuplas, lista con tupla, `None`, un entero | `ValueError` en los 4 algoritmos (4 × 4 = 16 casos) | `tests/test_entrada_no_lista.py`; bitácora §5b |
| H-INV · hipótesis del agente | 11 entradas inválidas fijas (las anteriores, más `bool` como peso y W de tipo `float` o `str`) | El programa auditado debe lanzar `ValueError`; si no, falla | `agent/run_hyp.py` (`INVALIDAS`); detecta la versión B del P4 (CA-07) |
| V1 con S inválido | Índice repetido, fuera de rango, negativo o no entero; S que excede W; V ≠ Σv | Rechaza con motivo (6 negativos) | `test_v1_negativos` |
| V4 con contraejemplo inválido | Peso 0, valor negativo, W negativo, `bool` como peso | No lo acepta como contraejemplo | `test_v4_negativos` |

## 5. Caso adverso

| Familia | Objetivo | Resultado | Evidencia |
|---|---|---|---|
| Cormen et al. (2009), fig. 16.2 | Que el voraz por densidad no sea óptimo | Voraz 160, óptimo 220 | `test_u6_falla_densidad` |
| Contraejemplo del voraz por valor | Que el voraz por valor no sea óptimo | Voraz 100, óptimo 120 | `test_u7_falla_valor` |
| Brassard y Bratley | Voraz por densidad subóptimo | Voraz 8, óptimo 10 | `test_u10_brassard_bratley` |
| `adversa_voraz` del agente | Un objeto (1, 2) bloquea al (W, W) | Refuta la afirmación H-AF-MITAD ("el voraz obtiene ≥ 1/2 del óptimo") con w = [1, 5], v = [2, 5], W = 5 | `agent/instancias.py`; bitácora §4 |
| `adversa_voraz` en E1 (n hasta 1000) | La misma trampa escalada a n y W | El voraz por densidad obtiene < 1/2 del óptimo en todas las instancias de prueba | `algorithms/generador.py`; `test_u12_familia_adversa_engana_al_voraz_por_densidad`; resultados en `experiments/resultados/parte2/` |
| `correlacionada` (Pisinger, 2005) | Familia difícil para los voraces: v = w + R/10 | Ver razón voraz/óptimo por punto | `experiments/resultados/rapido/` y `parte2/` |

## 6. Mutante sutil

Matriz completa: `experiments/resultados/deteccion/matriz_iter2.md` (300 instancias por hipótesis). Catálogo: `mutants/CATALOGO.md`.

| Mutante | Mutación | Pruebas que lo detectan (rechazos / 300) | Evidencia |
|---|---|---|---|
| M1 · frontera | `range(W)` en vez de `range(W + 1)` | H-V3-FRONTERA 300, H-V3-ESTRUCT 269, H-V3-OPT 250, H-V2-TABLA 250 (10 detectores) | Verdadero positivo |
| M2 · condición | `wi < c` en vez de `wi <= c` | H-V2-TABLA 250, H-V3-FRONTERA 189, H-V3-ESTRUCT 153, H-V3-OPT 54 (8 detectores) | Verdadero positivo. Con instancias aleatorias el diferencial solo lo ve en el 18 % (54/300) |
| M3 · índice | `dp[i][c - wi]` en vez de `dp[i - 1][c - wi]` | H-V2-TABLA 223, H-V1-FACT 215, H-V3-OPT 215, H-V3-ESTRUCT 207 (12 detectores) | Verdadero positivo |
| M4 · reconstrucción | No resta `w[i-1]` al reconstruir S | Solo H-V1-FRONTERA 151 y H-V1-FACT 149 (2 detectores) | Verdadero positivo. El valor es correcto: el diferencial (V3) no lo ve |
| M8 · equivalente (control) | Objetos en orden inverso | Ninguna hipótesis válida lo rechaza; la ingenua H-S-IDENT sí (11/300) y por eso se descartó | Verdadero negativo |

## 7. Diferencial

| Prueba | Referencia | Condiciones | Límites |
|---|---|---|---|
| D1 · PD = fuerza bruta | `fuerza_bruta` (2ⁿ subconjuntos) | 204 instancias con semilla 202611: 200 con n ∈ [1, 18] y 4 con n ∈ {19, 20} | Solo n ≤ 20 |
| P2 · PD = PD de una fila | `mochila_pd_una_fila` | Instancias de Hypothesis (n ≤ 12) | Instancias pequeñas |
| V3 · optimalidad diferencial | Fuerza bruta (n ≤ 20) **y** PD por valor (Σv ≤ 200 000), independientes de la PD por peso | Se compara el **valor** óptimo, no el subconjunto (criterio acordado con la docente el 11/11) | Si ninguna referencia aplica: **sin evidencia** |
| E1 · serie C | Fuerza bruta | n ∈ {10, 14, 18}, W = 5n | Mide tiempo y verifica el mismo óptimo |

## Límites de la cobertura

> **Borrador para revisión del equipo.**

- V3 no puede afirmar optimalidad con n > 20 y Σv > 200 000 a la vez: ahí devuelve *sin evidencia*.
- Los mutantes se sembraron en el núcleo (PD). Los voraces se estudian por comparación, sin mutantes propios.
- Las propiedades P1–P3 usan instancias pequeñas (n ≤ 12). Para tamaños grandes, la evidencia es el experimento E1, no una prueba de corrección.
- "No refutada" no significa "verdadera": V4 solo informa que no encontró contraejemplo en las instancias probadas.
