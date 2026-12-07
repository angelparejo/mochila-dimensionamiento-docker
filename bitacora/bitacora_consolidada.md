# Bitácora consolidada · Lupa 0/1 (Producto 2, viernes 04/12/2026)

Equipo 6 · Línea F (mochila 0/1, PD y voraces). Repositorio: https://github.com/angelparejo/mochila-dimensionamiento-docker, rama `auditoria`.


## 1. Identificación y versiones

| Campo | Valor |
|---|---|
| Producto 1 | Etiqueta `v0.1-parte1` → commit `439d0f6` (01/12/2026) |
| Producto 2 | Etiqueta `v1.0-final`; informe en `report/Equipo6_Lupa01_Informe_Producto2.pdf` |
| Base | Commit `9e26bf3` (Bitácora 2, Parte 1) |
| Semilla | 202611 (`algorithms/config.py`), sin cambios desde la Parte 1 |
| Python y dependencias | Python 3.12.3 (CPython); `pytest==9.1.1`, `hypothesis==6.170.15`, `matplotlib==3.11.2` (`requirements.txt`) |
| Sistema y CPU (E1) | Ubuntu en WSL2 (`Linux-6.18.58.1-microsoft-standard-WSL2`), Intel Core i5-8265U, 8 hilos, 3,7 GB de RAM visibles para WSL, fuera de Docker (`experiments/resultados/parte2/entorno.json`) |
| Pruebas | `python -m pytest -q` → 307 pasan (04/12/2026) |

## 2. Avance del martes 01/12/2026

El registro completo del Producto 1 está en [`avance_2026-12-01.md`](avance_2026-12-01.md) y no se modifica. En resumen:

- Ciclo del agente con 2 iteraciones y parada (a): 8/8 mutantes detectados, 0 falsos positivos. La hipótesis ingenua H-S-IDENT se descartó porque rechazaba al equivalente M8 (11/300).
- Uso de IA: Gemini (IA-001…006) y Claude, ambos con semáforo ámbar (§3b de ese archivo).
- Medición preliminar (`rapido`): pendiente log-log de la PD entre 2,04 y 2,09 con W = 5n.
- Entorno aislado probado en la PC de Angel Parejo: sin red y de solo lectura.

## 3. Decisiones posteriores al 01/12

| # | Fecha | Decisión | Justificación | Quién decidió |
|---|---|---|---|---|
| 8 | 04/12 | Agregar la familia `adversa_voraz` a E1 | El requisito 5 de la guía pide familias aleatorias, estructuradas **y adversas**; E1 solo tenía las dos primeras | Angel Parejo |
| 9 | 04/12 | Diseño de la familia adversa de E1: objeto (1, 2), objeto (W, W) y relleno con v = w // 4 | Es la misma trampa que `adversa_voraz` del agente (`agent/instancias.py`), escalada a n y W. Cada familia tiene su propia semilla por punto, así que las instancias de las otras familias no cambian | El equipo completo |
| 10 | 04/12 | E2 con 10 semillas: la del agente (`202611`) y nueve derivadas (`202611-e2-1` … `202611-e2-9`) | Mediana y dispersión en vez de una sola corrida; la semilla base no cambia | El equipo completo |
| 11 | 04/12 | E2 usa solo las 6 hipótesis validadas que trabajan con instancias generadas | H-INV usa 11 entradas fijas y no depende del número de ejemplos | El equipo completo |
| 12 | 07/12 | Declarar el nivel de disponibilidad de IA como C | Requisito 8 de la guía; se mantiene el semáforo ámbar para cada uso | Angel Parejo |

## 4. Experimentos

### E1 · Tiempo y calidad con tamaños crecientes (`parte2`)

| Campo | Registro |
|---|---|
| Identificador | E1 (`--modo parte2`) |
| Hipótesis | H1: la PD nunca es superada por un voraz. H2: el tiempo de la PD crece lineal en W con n fijo. H3: el voraz por densidad rinde peor en instancias correlacionadas. H4: la PD de una fila reduce la memoria en un factor ≈ n sin aumentar el tiempo más de ±20 % (`experiments/analizar.py`) |
| Algoritmos | PD con tabla, PD de una fila, voraz por densidad, voraz por valor y fuerza bruta (serie C) |
| Tamaños | Serie A: (n, W) = (15, 75), (100, 500), (500, 2500), (1000, 5000). Serie B: n = 200, W de 500 a 4000 cada 500. Serie C: n ∈ {10, 14, 18}, W = 5n |
| Familias | `no_correlacionada` (aleatoria), `correlacionada` (estructurada, Pisinger 2005) y `adversa_voraz` (adversa). La serie C y la medición de memoria usan solo `no_correlacionada` |
| Instancias y repeticiones | 30 instancias por punto; 1 de calentamiento y 5 repeticiones por instancia; se reporta la mediana y el coeficiente de variación |
| Métricas | Tiempo (ms), razón V_voraz / V_PD con media e IC 95 %, memoria pico (tracemalloc) |
| Comando | `bash reproducir.sh parte2` (pruebas, ambiente, medición, análisis, gráficas y verificación contra `experiments/referencia/parte2.json`) |
| Inicio | 04/12/2026 19:33 (`entorno.json`) |
| Datos crudos | `experiments/resultados/parte2/tiempos.csv` y `memoria.csv` |
| Resultados | Duración: 54 min 47 s (19:32–20:27). Verificación contra `referencia/parte2.json`: **CORRECTA**; los 2340 valores de referencia coinciden; pendientes dentro de rango (PD serie A 2,11; voraces serie A 1,20; PD serie B 0,92). Veredictos automáticos de `analizar.py`: H1 se sostiene (0 casos con V_voraz > V_PD en 2160 comparaciones); H2 se sostiene (R² = 0,998); H3 se sostiene (las razones no se solapan en ningún n); H4: tiempo fuera de ±20 % en algún punto. Pendientes log-log de la PD en la serie A: 2,11 (no correlacionada), 2,13 (correlacionada) y 2,16 (adversa). Detalle: `experiments/resultados/parte2/resumen.md`, `figura1.png` y `figura2.png` |
| Incidencia | Durante unos 2 minutos de la medición se corrieron pruebas cortas de E2 en la misma PC (E1 usa un solo hilo de 8). Revisión del coeficiente de variación: la dispersión alta (CV máximo > 0,5) aparece solo en operaciones de menos de 1 ms (sobre todo el voraz por valor y los puntos más pequeños) y no se concentra en una parte de la corrida; los puntos largos de la PD tienen CV bajo. La verificación de forma pasa |
| Limitaciones | Pendientes empíricas de una sola máquina y con W = 5n: confirman la forma Θ(nW) en este rango, no la demuestran. La razón voraz/óptimo depende de las familias elegidas (0,9999 en aleatorias, 0,25 en la adversa). H4 sale de la banda de ±20 % porque la PD de una fila es más rápida, un caso que no se previó al formular la hipótesis; debió plantearse solo sobre la memoria. Incidencia de E2 registrada arriba (informe, §7.3) |
| Conclusión respaldada | Ningún voraz superó a la PD en las 2160 comparaciones y el tiempo de la PD creció como Θ(nW): pendientes de 2,11 a 2,16 con W = 5n y R² = 0,998 con n fijo. En la familia adversa el voraz por densidad obtuvo en promedio 0,25 del óptimo (mínimo 0,227). Evidencia medida en una máquina y en este rango, no una demostración (informe, §9, conclusiones 3 y 4) |

### E2 · Detección según el número de ejemplos

| Campo | Registro |
|---|---|
| Identificador | E2 (`experiments/deteccion_ejemplos.py`) |
| Pregunta | ¿Cuántos ejemplos necesita cada hipótesis validada para delatar a cada mutante? ¿Cuántos hacen falta para llegar a ≥ 1 y ≥ 2 detectores (el criterio de parada del agente)? |
| Hipótesis evaluadas | H-V1-FACT, H-V1-FRONTERA, H-V2-TABLA, H-V3-ESTRUCT, H-V3-FRONTERA y H-V3-OPT |
| Programas | 8 mutantes (M1–M7, M9) y 3 controles (`correcta_pd`, `correcta_una_fila` y M8) |
| Semillas y tamaño | 10 semillas × hasta 300 ejemplos por hipótesis (los mismos 300 del agente con la semilla 202611) |
| Métricas | Primer ejemplo que rechaza (mediana, mínimo y máximo entre semillas), fracción de mutantes detectados con k ejemplos y rechazos en los controles |
| Validación del método | Con la semilla 202611 reproduce exactamente los conteos de `matriz_iter2.md`: H-V1-FACT × M3 215/300, H-V3-OPT × M1 250/300, H-V2-TABLA × M6 217/300, H-V1-FRONTERA × M4 151/300 y H-V3-OPT × M8 0/300 |
| Aislamiento | Cada (hipótesis, programa) corre en un proceso `python -I` aparte y reutiliza `agent/run_hyp.ejecutar` |
| Comando | `python -m experiments.deteccion_ejemplos --semillas 10 --n 300 --procesos 4` |
| Datos crudos | `experiments/resultados/e2/primer_ejemplo.csv` |
| Resultados | Corrida del 04/12/2026, 20:27–20:28, al terminar E1 (660 filas en `primer_ejemplo.csv`). Con al menos 1 detector, la mediana entre semillas detecta 8/8 mutantes desde k = 1 (mínimo 5/8) y todas las semillas llegan a 8/8 con k = 2. Con al menos 2 detectores, todas las semillas llegan a 8/8 con k = 5. M4 es el que más tarda: con al menos 2 detectores, mediana 2 y máximo 5; solo lo detectan H-V1-FACT y H-V1-FRONTERA. H-V3-OPT detecta a M2 en las 10 semillas, pero su primer ejemplo llega hasta k = 14 (tasa de rechazo 0,20). Controles (`correcta_pd`, `correcta_una_fila` y M8): **0 rechazos en las 10 semillas**. Detalle: `experiments/resultados/e2/resumen.md` y `figura_e2.png` |
| Limitaciones | Mide qué tan rápido se detectan estos 8 mutantes, sembrados por el equipo; no estima la detección de errores desconocidos. Con 5 ejemplos ya se cumple el criterio de parada, y los datos no separan si los mutantes son fáciles o las hipótesis son buenas: hay riesgo de sobreajuste al banco (informe, §7.3, §8) |
| Conclusión respaldada | Las hipótesis validadas detectan los 8 mutantes con muy pocos ejemplos (8/8 con k = 2 para ≥ 1 detector y k = 5 para ≥ 2) y sin rechazos en los controles. H-V3-OPT tarda con M2 porque M2 solo falla cuando un objeto cabe exactamente (w<sub>i</sub> = c), poco frecuente en la familia aleatoria. Es un resultado sobre este banco, no una medida de la eficacia del agente ante errores desconocidos (informe, §7.3 y §9, conclusión 1) |

## 5. Hallazgos y clasificación

| Hallazgo | Clasificación | Evidencia |
|---|---|---|
| H-S-IDENT ("S idéntico al de la fuerza bruta") rechaza al equivalente M8 | Hipótesis falsa del generador, descartada | `matriz_iter1.md` (11/300) |
| LIM-09 de Gemini, rotulado como contraejemplo del voraz por densidad | Afirmación falsa de la IA: el voraz por densidad obtiene 35, igual al óptimo | `logs/ia/IA-003.json`; avance §3 |
| Afirmación de pesos divisibles (IA-001) | No verificable tal como la dio la IA; refutada tras la formalización del equipo (HUM-001) | `logs/ia/formalizaciones_equipo.json`; avance §3 |
| M4 solo lo detecta V1 | Hallazgo instructivo: el valor es correcto, así que el diferencial no lo ve | `matriz_iter2.md` (149/300 y 151/300) |
| M7 aparece como ERROR en la matriz | E2 muestra que falla en 230 de 300 instancias, no en todas; el agente marca ERROR porque el programa se cae en la primera instancia problemática | Prueba de E2 con la semilla 202611 |
| `docker-compose.yml`: el panel no arrancaba | Error de configuración, corregido el 30/11 (montaje de `panel/index.html`) | Commit `d2ebe2d` |

## 6. Comandos y semillas

| Qué | Comando | Semilla |
|---|---|---|
| Pruebas | `python -m pytest -q` | Hypothesis con su propia semilla; D1 con 202611 |
| Comando único (agente y medición rápida) | `bash run_all.sh` | 202611 |
| Agente | `python -m agent auditar` | 202611 |
| E1 | `bash reproducir.sh parte2` | 202611 (semilla propia por serie, familia, n y W) |
| E2 | `python -m experiments.deteccion_ejemplos --semillas 10 --n 300` | `202611` y `202611-e2-1` … `202611-e2-9` |
| Entorno aislado | `docker compose up --build` | — |

## 7. Datos crudos

| Fuente | Ruta |
|---|---|
| Registro del agente (JSONL, una línea por evento) | `logs/agent.jsonl` |
| Matrices de detección | `experiments/resultados/deteccion/matriz_iter1.*`, `matriz_iter2.*` |
| Piloto (Parte 1) | `experiments/resultados/piloto/` |
| Medición rápida (Producto 1) | `experiments/resultados/rapido/` |
| E1 | `experiments/resultados/parte2/` |
| E2 | `experiments/resultados/e2/` |
| Registros de IA | `logs/ia/IA-001…006.json` (respuestas textuales con huella SHA-256) |

## 8. Uso de IA

- **Nivel de disponibilidad (A–D):** C (decisión del equipo, 07/12/2026; ver decisión 12).
- **Semáforo de cada uso:**

| Fecha | Herramienta | Uso | Semáforo | Revisión humana |
|---|---|---|---|---|
| 30/11 | Gemini 4 Hydrogen (Everyday help) | IA-001…006: hipótesis, propiedades, casos límite y revisión de código (P1–P4) | Ámbar | El equipo completo (avance §3) |
| 30/11 | Claude (Anthropic), mediante Claude Code | Apoyo para estructurar y programar el prototipo | Ámbar | El equipo completo (avance §3b) |
| 04/12 | Claude (Anthropic), mediante Claude Code | Código de la familia `adversa_voraz` y de E2; borradores de `COBERTURA.md`, de esta bitácora y del informe | Ámbar | El equipo completo |

El análisis de los resultados de E1 y E2 y las conclusiones son del equipo. Delegarlos a la IA es nivel rojo según la guía.

## 9. Contribuciones

| Integrante | Área (Producto 1) | Producto 2 |
|---|---|---|
| Sigles Velasquez | Algoritmos y experimentos | Experimentos E1 (familia adversa) y E2 |
| Aaron Urbina | Validadores V1–V4 y referencias | Validadores V1–V4 y referencias independientes |
| Anthony Aular | Banco de mutantes y pruebas del agente | Banco de mutantes y pruebas del agente |
| Abraham Salazar | Ejecutor, ciclo del agente, Docker y comando único | Ejecutor, ciclo del agente, Docker y comando único |
| María Brito | Catálogo de hipótesis, prompts y revisión del P4 | Catálogo y generador de hipótesis, prompts, revisión del P4 |
| Angel Parejo (coordinación) | Registros de IA, bitácora, documentación y panel | Registros de IA, bitácora consolidada, COBERTURA.md, guion de demostración, panel e informe |
