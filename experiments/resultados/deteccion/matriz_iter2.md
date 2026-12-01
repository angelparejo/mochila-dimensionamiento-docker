# Matriz de detección · iteración 2

Celda = instancias rechazadas / instancias probadas. ERROR = el código no corre. n/a = no aplica.
Columnas tachadas (~~) = hipótesis rechazadas por falsos positivos; no cuentan como detectores.

| Objetivo | Tipo | H-V1-FACT | H-V3-OPT | H-INV | ~~H-S-IDENT~~ | H-V2-TABLA | H-V1-FRONTERA | H-V3-FRONTERA | H-V3-ESTRUCT | IA-002:PROP-01 | IA-002:PROP-02 | IA-002:PROP-03 | IA-002:PROP-04 | IA-002:PROP-05 | IA-002:PROP-06 | IA-002:PROP-07 | IA-002:PROP-08 | IA-002:PROP-09 | IA-002:PROP-10 | IA-002:PROP-11 | IA-003:casos | Detectores | Clasificación |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| correcta_pd | correcta | 0/300 | 0/300 | 0/11 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/23 | 0 | verdadero negativo |
| correcta_una_fila | correcta | n/a | 0/300 | 0/11 | n/a | n/a | n/a | 0/300 | 0/300 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0/23 | 0 | verdadero negativo |
| M1_frontera | mutante | 0/300 | 250/300 | 0/11 | 250/300 | 250/300 | 0/300 | 300/300 | 269/300 | 0/300 | 0/300 | 0/300 | 245/300 | 0/300 | 250/300 | 250/300 | 0/300 | 217/300 | 0/300 | 245/300 | 6/23 | 10 | verdadero positivo |
| M2_condicion | mutante | 0/300 | 54/300 | 0/11 | 58/300 | 250/300 | 0/300 | 189/300 | 153/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 250/300 | 250/300 | 0/300 | 217/300 | 0/300 | 0/300 | 5/23 | 8 | verdadero positivo |
| M3_misma_fila | mutante | 215/300 | 215/300 | 0/11 | 157/300 | 223/300 | 156/300 | 156/300 | 207/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 221/300 | 223/300 | 207/300 | 176/300 | 0/300 | 221/300 | 2/23 | 12 | verdadero positivo |
| M4_reconstruccion | mutante | 149/300 | 0/300 | 0/11 | 149/300 | 0/300 | 151/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/23 | 2 | verdadero positivo |
| M5_orden_bucle | mutante | n/a | 215/300 | 0/11 | n/a | n/a | n/a | 156/300 | 207/300 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 2/23 | 4 | verdadero positivo |
| M6_fila_inicial | mutante | 151/300 | 94/300 | 0/11 | 101/300 | 217/300 | 168/300 | 53/300 | 96/300 | 0/300 | 217/300 | 0/300 | 0/300 | 0/300 | 0/300 | 0/300 | 217/300 | 217/300 | 0/300 | 0/300 | 1/23 | 10 | verdadero positivo |
| M7_indice_negativo | mutante | ERROR | ERROR | 0/11 | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | 18 | verdadero positivo |
| M8_equivalente | equivalente | 0/300 | 0/300 | 0/11 | 11/300 | n/a | 0/300 | 0/300 | 0/300 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0/23 | 0 | verdadero negativo |
| M9_dimension | mutante | ERROR | ERROR | 0/11 | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | ERROR | 18 | verdadero positivo |
