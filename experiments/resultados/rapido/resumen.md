# Resumen del experimento (rapido)

## Tiempo y calidad por punto

| Serie | Tipo | n | W | PD (ms) | Densidad (ms) | Valor (ms) | Razón densidad: media [IC 95 %] (mín) | Ópt. | Razón valor: media [IC 95 %] (mín) | Ópt. |
|---|---|---|---|---|---|---|---|---|---|---|
| A | correlacionada | 15 | 75 | 0.110 | 0.034 | 0.005 | 0.92631 [0.83330 – 1.01931] (0.8837) | 0/3 | 0.95357 [0.92603 – 0.98112] (0.9425) | 0/3 |
| A | correlacionada | 100 | 500 | 5.427 | 0.305 | 0.031 | 0.99133 [0.98265 – 1.00000] (0.9878) | 0/3 | 0.93470 [0.92242 – 0.94698] (0.9293) | 0/3 |
| A | correlacionada | 200 | 1000 | 21.817 | 0.625 | 0.058 | 0.99682 [0.98495 – 1.00869] (0.9913) | 1/3 | 0.93453 [0.92793 – 0.94113] (0.9326) | 0/3 |
| A | no_correlacionada | 15 | 75 | 0.108 | 0.032 | 0.005 | 0.98386 [0.91440 – 1.05331] (0.9516) | 2/3 | 0.99485 [0.97270 – 1.01700] (0.9846) | 2/3 |
| A | no_correlacionada | 100 | 500 | 5.975 | 0.326 | 0.028 | 0.99984 [0.99915 – 1.00053] (0.9995) | 2/3 | 0.97394 [0.92519 – 1.02270] (0.9515) | 0/3 |
| A | no_correlacionada | 200 | 1000 | 23.732 | 0.765 | 0.067 | 0.99975 [0.99908 – 1.00042] (0.9995) | 1/3 | 0.97795 [0.95356 – 1.00234] (0.9682) | 0/3 |
| B | correlacionada | 100 | 250 | 2.173 | 0.277 | 0.027 | 0.99093 [0.97610 – 1.00576] (0.9850) | 0/3 | 0.89466 [0.87726 – 0.91206] (0.8875) | 0/3 |
| B | correlacionada | 100 | 500 | 5.360 | 0.293 | 0.032 | 0.98552 [0.97671 – 0.99433] (0.9827) | 0/3 | 0.93914 [0.93229 – 0.94599] (0.9373) | 0/3 |
| B | correlacionada | 100 | 1000 | 11.411 | 0.323 | 0.030 | 0.98816 [0.96998 – 1.00635] (0.9815) | 0/3 | 0.90880 [0.90201 – 0.91559] (0.9056) | 0/3 |
| B | no_correlacionada | 100 | 250 | 2.729 | 0.339 | 0.031 | 0.99915 [0.99760 – 1.00070] (0.9985) | 0/3 | 0.97284 [0.94158 – 1.00410] (0.9583) | 0/3 |
| B | no_correlacionada | 100 | 500 | 6.090 | 0.330 | 0.032 | 1.00000 [1.00000 – 1.00000] (1.0000) | 3/3 | 0.95584 [0.91134 – 1.00034] (0.9404) | 0/3 |
| B | no_correlacionada | 100 | 1000 | 11.961 | 0.338 | 0.033 | 0.99975 [0.99907 – 1.00043] (0.9995) | 1/3 | 0.98790 [0.96216 – 1.01364] (0.9759) | 0/3 |

## Serie C: PD frente a fuerza bruta

| n | W | PD (ms) | Fuerza bruta (ms) | Mismo óptimo |
|---|---|---|---|---|
| 10 | 50 | 0.048 | 0.604 | 3/3 |
| 14 | 70 | 0.089 | 12.517 | 3/3 |

## Hipótesis

- **H1** (se sostiene): 0 casos con V_voraz > V_PD en 72 comparaciones.
- **H2** (se sostiene): R² = 0.9988; 12.23 µs por unidad de W; pendiente log-log = 1.07.
- **H3** (refutada en al menos un n (ver detalle)):
  - n = 15: no correlacionada 0.98386, correlacionada 0.92631; ¿IC se solapan? sí.
  - n = 100: no correlacionada 0.99984, correlacionada 0.99133; ¿IC se solapan? sí.
  - n = 200: no correlacionada 0.99975, correlacionada 0.99682; ¿IC se solapan? sí.
- **H4** (tiempo fuera de ±20 % en algún punto):
  - n = 100, W = 250: memoria 698 KB frente a 10 KB (factor 68.5, 0.68·n); tiempo relativo 0.55.
  - n = 100, W = 500: memoria 1417 KB frente a 20 KB (factor 70.9, 0.71·n); tiempo relativo 0.51.
  - n = 100, W = 1000: memoria 2808 KB frente a 40 KB (factor 71.1, 0.71·n); tiempo relativo 0.55.

## Pendientes log-log de la serie A (tiempo frente a n)

- no_correlacionada: PD 2.09, densidad 1.22, valor 0.99
- correlacionada: PD 2.04, densidad 1.14, valor 0.92
