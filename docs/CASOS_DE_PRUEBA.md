# Casos de prueba de Lupa 0/1

Tres niveles: pruebas automáticas (las corre `pytest`), pruebas de aceptación del sistema (las ejecuta una persona y anota el resultado) y pruebas de despliegue.

## 1. Pruebas automáticas (307)

| Archivo | Cantidad | Qué prueba |
|---|---|---|
| `tests/test_knapsack.py` | 252 | Algoritmos: casos unitarios U1–U12 (sin objetos, W = 0, ningún objeto cabe, objeto igual a W, casos de libros, familia adversa de E1), propiedades P1–P3 con Hypothesis, PD = fuerza bruta (D1) |
| `tests/test_validators.py` | 29 | V1–V4: casos positivos y **al menos 4 negativos por validador** (V1: 6, V2: 5, V3: 4, V4: 5), más los casos *sin evidencia* |
| `tests/test_agente.py` | 10 | Cada mutante es detectado; el equivalente M8 nunca se rechaza; el ejecutor distingue un error de ejecución y no hereda variables secretas |
| `tests/test_entrada_no_lista.py` | 16 | Hallazgo del Prompt 4: tuplas, `None` o un entero lanzan `ValueError` en los 4 algoritmos |

Comando: `python -m pytest -q`. Resultado esperado: `307 passed`. Matriz de cobertura por tipo de caso: `COBERTURA.md`.

Todos los casos de las secciones 2 y 3 que no requieren Docker se ejecutaron el 30/11/2026 con el resultado esperado.

## 2. Pruebas de aceptación del sistema

Formato para la bitácora: **resultado obtenido** y **pasa / no pasa**.

| ID | Caso | Cómo ejecutarlo | Resultado esperado |
|---|---|---|---|
| CA-01 | Comando único | `bash run_all.sh` | 307 pruebas, parada (a), `Listo.` |
| CA-02 | Auditar la PD correcta | `python -m agent auditar --codigo algorithms/knapsack.py` | Veredicto **interfaz inválida** (el archivo no expone `mochila`), no "incorrecto" |
| CA-03 | Auditar un mutante con error de frontera | `python -m agent auditar --codigo mutants/M2_condicion.py` | **Código incorrecto**, con detectores y contraejemplo |
| CA-04 | Error que el diferencial no ve | `python -m agent auditar --codigo mutants/M4_reconstruccion.py` | **Código incorrecto**, detectado por V1 (S excede W o no suma V) |
| CA-05 | Mutante equivalente | `python -m agent auditar --codigo mutants/M8_equivalente.py` | **Sin errores detectados** (no hay falso positivo) |
| CA-06 | Código que se cae | `python -m agent auditar --codigo mutants/M9_dimension.py` | **Código incorrecto** con `error_ejecucion` |
| CA-07 | Código ajeno (versión B del P4) | `python -m agent auditar --codigo revision_p4/codigo/B.py` | **Código incorrecto**; entre los detectores aparece `H-INV` porque acepta tuplas |
| CA-08 | Afirmación falsa | `python -m agent afirmacion "el voraz logra la mitad" --condicion True --fraccion 0.5` | **Refutada** con contraejemplo mínimo |
| CA-09 | Afirmación que nunca aplica | `python -m agent afirmacion "x" --condicion "len(w) > 100" --fraccion 1` | **Sin evidencia** (0 instancias cumplen) |
| CA-10 | Reproducibilidad | Correr CA-01 dos veces y comparar `experiments/resultados/deteccion/matriz.md` | Matrices idénticas (semilla 202611) |
| CA-11 | Registro trazable | Abrir `logs/agent.jsonl` | Cada línea con commit, hipótesis, objetivo, estado y duración |
| CA-12 | Registros de IA completos | `python -m agent.ia_importar` | Sin avisos de campos por completar |

## 3. Pruebas de despliegue

| ID | Caso | Cómo | Resultado esperado |
|---|---|---|---|
| CD-01 | Panel sin Docker | `bash ver_panel.sh` y abrir http://localhost:8080 | Panel con 8/8 mutantes y 0 falsos positivos |
| CD-02 | Despliegue con Docker | `docker compose up --build` | `auditor` termina con código 0 y `panel` queda en http://localhost:8080 |
| CD-03 | Sin red | `docker compose run --rm auditor python -c "import socket; socket.create_connection(('8.8.8.8', 53), 2)"` | Error de red |
| CD-04 | Solo lectura | `docker compose run --rm auditor touch /app/prueba` | `Read-only file system` |
| CD-05 | Panel no expuesto a la red | Desde otra PC, abrir `http://<IP de tu PC>:8080` | No conecta (solo escucha en 127.0.0.1) |
| CD-06 | Panel de solo lectura | `docker compose exec panel touch /srv/x` | Error de escritura |
| CD-07 | Tiempo límite | `LUPA_TIMEOUT=5 python -m agent auditar --codigo /tmp/bucle.py` | **Código incorrecto** en unos 30 s: cada hipótesis se corta a los 5 s (`tiempo_agotado`) y el sistema no se cuelga. Con el límite normal (60 s) tarda unos 7 minutos |

Archivo para CD-07, guárdalo como `/tmp/bucle.py`:

```python
def mochila(w, v, W):
    while True:
        pass
```
