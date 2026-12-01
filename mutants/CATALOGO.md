# Banco de mutantes · Lupa 0/1

Responsable: Anthony Aular. Cada mutante tiene la misma interfaz que la implementación correcta
(`mochila(w, v, W) -> (V, S)` y, si aplica, `tabla(w, v, W) -> (V, S, dp)` o `valor(w, v, W) -> V`).

| ID | Archivo | Error sembrado | Tipo | Por qué es sutil |
|---|---|---|---|---|
| M1 | M1_frontera.py | `range(W)` en vez de `range(W + 1)` | frontera | La última columna queda en 0; la solución S sigue siendo factible |
| M2 | M2_condicion.py | `wi < c` en vez de `wi <= c` | condición | Solo falla cuando un objeto cabe justo; el diferencial lo ve en ~18 % de las instancias aleatorias |
| M3 | M3_misma_fila.py | `dp[i][c - wi]` en vez de `dp[i - 1][c - wi]` | índice | Convierte la 0/1 en mochila no acotada (reutiliza objetos) |
| M4 | M4_reconstruccion.py | no se resta `w[i-1]` al reconstruir | reconstrucción | El valor V es correcto; solo falla S, que puede no caber |
| M5 | M5_orden_bucle.py | PD de una fila con `c` creciente | orden de bucles | Reutiliza objetos; solo se ve en el valor |
| M6 | M6_fila_inicial.py | fila 0 con el valor del objeto 1 | inicialización | Error real del pseudocódigo de Gómez Fuentes y Cervantes (2014, p. 134) |
| M7 | M7_indice_negativo.py | falta el chequeo `wi <= c` | condición / índice | En Python `dp[i-1][c-wi]` con índice negativo no falla: lee el final de la fila |
| M8 | M8_equivalente.py | objetos procesados en orden inverso | **equivalente** | Mismo valor óptimo, S factible; ante empates elige otro S. Sirve para medir falsos positivos |
| M9 | M9_dimension.py | tabla de W columnas | dimensión | Provoca IndexError: prueba que el ejecutor distingue "no corre" de "resultado incorrecto" |
