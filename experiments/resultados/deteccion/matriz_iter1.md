# Matriz de detección · iteración 1

Celda = instancias rechazadas / instancias probadas. ERROR = el código no corre. n/a = no aplica.
Columnas tachadas (~~) = hipótesis rechazadas por falsos positivos; no cuentan como detectores.

| Objetivo | Tipo | H-V1-FACT | H-V3-OPT | H-INV | ~~H-S-IDENT~~ | Detectores | Clasificación |
|---|---|---|---|---|---|---|---|
| correcta_pd | correcta | 0/300 | 0/300 | 0/11 | 0/300 | 0 | verdadero negativo |
| correcta_una_fila | correcta | n/a | 0/300 | 0/11 | n/a | 0 | verdadero negativo |
| M1_frontera | mutante | 0/300 | 250/300 | 0/11 | 250/300 | 1 | verdadero positivo |
| M2_condicion | mutante | 0/300 | 54/300 | 0/11 | 58/300 | 1 | verdadero positivo |
| M3_misma_fila | mutante | 215/300 | 215/300 | 0/11 | 157/300 | 2 | verdadero positivo |
| M4_reconstruccion | mutante | 149/300 | 0/300 | 0/11 | 149/300 | 1 | verdadero positivo |
| M5_orden_bucle | mutante | n/a | 215/300 | 0/11 | n/a | 1 | verdadero positivo |
| M6_fila_inicial | mutante | 151/300 | 94/300 | 0/11 | 101/300 | 2 | verdadero positivo |
| M7_indice_negativo | mutante | ERROR | ERROR | 0/11 | ERROR | 2 | verdadero positivo |
| M8_equivalente | equivalente | 0/300 | 0/300 | 0/11 | 11/300 | 0 | verdadero negativo |
| M9_dimension | mutante | ERROR | ERROR | 0/11 | ERROR | 2 | verdadero positivo |
