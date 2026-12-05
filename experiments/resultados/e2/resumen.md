# E2 · Detección según el número de ejemplos

10 semillas (la primera, 202611, es la del agente) · hasta 300 ejemplos por semilla · hipótesis: H-V1-FACT, H-V1-FRONTERA, H-V2-TABLA, H-V3-ESTRUCT, H-V3-FRONTERA, H-V3-OPT.

Los mutantes que no corren (ERROR) quedan detectados en el primer ejemplo.

## Fracción de mutantes detectados según el número de ejemplos

| Ejemplos (k) | ≥ 1 detector: mediana [mín – máx] | ≥ 2 detectores: mediana [mín – máx] |
|---|---|---|
| 1 | 1.000 [0.625 – 1.000] | 0.875 [0.625 – 1.000] |
| 2 | 1.000 [1.000 – 1.000] | 1.000 [0.875 – 1.000] |
| 3 | 1.000 [1.000 – 1.000] | 1.000 [0.875 – 1.000] |
| 5 | 1.000 [1.000 – 1.000] | 1.000 [1.000 – 1.000] |
| 10 | 1.000 [1.000 – 1.000] | 1.000 [1.000 – 1.000] |
| 20 | 1.000 [1.000 – 1.000] | 1.000 [1.000 – 1.000] |
| 50 | 1.000 [1.000 – 1.000] | 1.000 [1.000 – 1.000] |
| 100 | 1.000 [1.000 – 1.000] | 1.000 [1.000 – 1.000] |
| 200 | 1.000 [1.000 – 1.000] | 1.000 [1.000 – 1.000] |
| 300 | 1.000 [1.000 – 1.000] | 1.000 [1.000 – 1.000] |

## Ejemplos necesarios por mutante

| Mutante | ≥ 1 detector: semillas · mediana [mín – máx] | ≥ 2 detectores: semillas · mediana [mín – máx] |
|---|---|---|
| M1_frontera | 10/10 · 1 [1 – 1] | 10/10 · 1 [1 – 1] |
| M2_condicion | 10/10 · 1 [1 – 1] | 10/10 · 1 [1 – 2] |
| M3_misma_fila | 10/10 · 1 [1 – 2] | 10/10 · 1 [1 – 2] |
| M4_reconstruccion | 10/10 · 1 [1 – 2] | 10/10 · 2 [1 – 5] |
| M5_orden_bucle | 10/10 · 1 [1 – 2] | 10/10 · 1 [1 – 2] |
| M6_fila_inicial | 10/10 · 1 [1 – 1] | 10/10 · 1 [1 – 1] |
| M7_indice_negativo | 10/10 · 1 [1 – 1] | 10/10 · 1 [1 – 1] |
| M9_dimension | 10/10 · 1 [1 – 1] | 10/10 · 1 [1 – 1] |

## Por hipótesis y mutante

| Hipótesis | Mutante | Semillas que detecta | Primer ejemplo: mediana [mín – máx] | Tasa de rechazo (mediana) |
|---|---|---|---|---|
| H-V1-FACT | M1_frontera | 0/10 | — [— – —] | 0.000 |
| H-V1-FACT | M2_condicion | 0/10 | — [— – —] | 0.000 |
| H-V1-FACT | M3_misma_fila | 10/10 | 1 [1 – 2] | 0.718 |
| H-V1-FACT | M4_reconstruccion | 10/10 | 1.5 [1 – 3] | 0.433 |
| H-V1-FACT | M6_fila_inicial | 10/10 | 1.5 [1 – 3] | 0.533 |
| H-V1-FACT | M7_indice_negativo | 10/10 | 1 [1 – 2] | 0.708 |
| H-V1-FACT | M9_dimension | 10/10 | 1 [1 – 1] | 1.000 |
| H-V1-FRONTERA | M1_frontera | 0/10 | — [— – —] | 0.000 |
| H-V1-FRONTERA | M2_condicion | 0/10 | — [— – —] | 0.000 |
| H-V1-FRONTERA | M3_misma_fila | 10/10 | 2 [1 – 5] | 0.567 |
| H-V1-FRONTERA | M4_reconstruccion | 10/10 | 2 [1 – 5] | 0.505 |
| H-V1-FRONTERA | M6_fila_inicial | 10/10 | 1 [1 – 2] | 0.560 |
| H-V1-FRONTERA | M7_indice_negativo | 10/10 | 1 [1 – 2] | 0.840 |
| H-V1-FRONTERA | M9_dimension | 10/10 | 1 [1 – 1] | 1.000 |
| H-V2-TABLA | M1_frontera | 10/10 | 1 [1 – 1] | 0.832 |
| H-V2-TABLA | M2_condicion | 10/10 | 1 [1 – 1] | 0.832 |
| H-V2-TABLA | M3_misma_fila | 10/10 | 1 [1 – 2] | 0.747 |
| H-V2-TABLA | M4_reconstruccion | 0/10 | — [— – —] | 0.000 |
| H-V2-TABLA | M6_fila_inicial | 10/10 | 1 [1 – 2] | 0.737 |
| H-V2-TABLA | M7_indice_negativo | 10/10 | 1 [1 – 1] | 0.907 |
| H-V2-TABLA | M9_dimension | 10/10 | 1 [1 – 1] | 1.000 |
| H-V3-ESTRUCT | M1_frontera | 10/10 | 1 [1 – 2] | 0.922 |
| H-V3-ESTRUCT | M2_condicion | 10/10 | 2.5 [1 – 5] | 0.528 |
| H-V3-ESTRUCT | M3_misma_fila | 10/10 | 1 [1 – 2] | 0.703 |
| H-V3-ESTRUCT | M4_reconstruccion | 0/10 | — [— – —] | 0.000 |
| H-V3-ESTRUCT | M5_orden_bucle | 10/10 | 1 [1 – 2] | 0.703 |
| H-V3-ESTRUCT | M6_fila_inicial | 10/10 | 2 [1 – 8] | 0.308 |
| H-V3-ESTRUCT | M7_indice_negativo | 10/10 | 1 [1 – 1] | 0.977 |
| H-V3-ESTRUCT | M9_dimension | 10/10 | 1 [1 – 1] | 1.000 |
| H-V3-FRONTERA | M1_frontera | 10/10 | 1 [1 – 1] | 1.000 |
| H-V3-FRONTERA | M2_condicion | 10/10 | 1 [1 – 2] | 0.623 |
| H-V3-FRONTERA | M3_misma_fila | 10/10 | 2 [1 – 5] | 0.563 |
| H-V3-FRONTERA | M4_reconstruccion | 0/10 | — [— – —] | 0.000 |
| H-V3-FRONTERA | M5_orden_bucle | 10/10 | 2 [1 – 5] | 0.563 |
| H-V3-FRONTERA | M6_fila_inicial | 10/10 | 4 [1 – 24] | 0.202 |
| H-V3-FRONTERA | M7_indice_negativo | 10/10 | 1 [1 – 2] | 0.840 |
| H-V3-FRONTERA | M9_dimension | 10/10 | 1 [1 – 1] | 1.000 |
| H-V3-OPT | M1_frontera | 10/10 | 1 [1 – 1] | 0.832 |
| H-V3-OPT | M2_condicion | 10/10 | 1.5 [1 – 14] | 0.200 |
| H-V3-OPT | M3_misma_fila | 10/10 | 1 [1 – 2] | 0.718 |
| H-V3-OPT | M4_reconstruccion | 0/10 | — [— – —] | 0.000 |
| H-V3-OPT | M5_orden_bucle | 10/10 | 1 [1 – 2] | 0.718 |
| H-V3-OPT | M6_fila_inicial | 10/10 | 2.5 [1 – 6] | 0.358 |
| H-V3-OPT | M7_indice_negativo | 10/10 | 1 [1 – 2] | 0.708 |
| H-V3-OPT | M9_dimension | 10/10 | 1 [1 – 1] | 1.000 |

## Control de falsos positivos

Programas correctos y equivalente: correcta_pd, correcta_una_fila, M8_equivalente. **0 rechazos en todas las semillas.**
