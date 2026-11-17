# Dimensionamiento previo de microservicios con la mochila 0/1

Equipo 6 · Maestría en Tecnologías de la Información (UNEG) · Análisis y Diseño de Algoritmos, 2026-III.

Compara la programación dinámica (PD) con dos voraces (por densidad v/w y por valor) para decidir qué microservicios caben en un host Docker con memoria limitada antes de desplegarlos. La fuerza bruta se usa como referencia en la prueba diferencial.

## Estructura

```
src/            knapsack.py (los cuatro algoritmos), generador.py (instancias), config.py (semilla y modos)
tests/          pruebas unitarias, de propiedades (Hypothesis) y diferencial contra fuerza bruta
experiments/    benchmark.py, analizar.py, graficar.py, verificar.py, entorno.py
                referencia/ (valores esperados) y resultados/piloto/ (corrida informada en la bitácora)
fase2/          dimensionar.py (genera docker-compose.yml) y verificar_despliegue.py (docker inspect)
docs/           REPRODUCIR.md (procedimiento completo, también para Windows)
```

## Versiones

| Componente | Versión |
|---|---|
| Python | 3.13 (imagen `python:3.13-slim`; la corrida informada usó CPython 3.13.18) |
| pytest | 9.1.1 |
| hypothesis | 6.170.15 |
| matplotlib | 3.11.2 |

Las tres librerías están fijadas en `requirements.txt`. El resto es biblioteca estándar.

## Semillas

- `SEED = 202611` en `src/config.py`.
- El generador usa una semilla propia por punto, `random.Random(f"{SEED}-{serie}-{tipo}-{n}-{W}")`, así que añadir puntos no cambia los demás.
- La prueba diferencial (D1) usa `random.Random(SEED)`.
- Hypothesis corre con `derandomize=True`, `database=None` y 300 ejemplos por propiedad (`tests/conftest.py`).

Con esto, los valores que obtiene cada algoritmo son idénticos en cualquier máquina. Los tiempos varían; `verificar.py` solo revisa la forma del crecimiento.

## Pruebas

```bash
python -m pytest -q
```

Resultado esperado: `249 passed`.

## Medición piloto

Con Docker (recomendado):

```bash
docker build -t mochila-dim .
docker run --rm -v "$(pwd)/experiments/resultados:/app/experiments/resultados" mochila-dim piloto
```

En Windows PowerShell, usar `"${PWD}/experiments/resultados:/app/experiments/resultados"`.

Sin Docker (Python 3.13):

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
bash reproducir.sh piloto
```

`reproducir.sh` ejecuta en orden: pruebas, registro del ambiente, medición, análisis, gráficas y verificación. Al final debe imprimir `Valores exactos: 300/300 coinciden` y `VERIFICACIÓN CORRECTA`. Los resultados quedan en `experiments/resultados/piloto/`.

Nota: el repositorio ya incluye la corrida informada en la bitácora en esa carpeta. Volver a ejecutar el piloto la reemplaza con los tiempos de tu máquina; los valores no cambian.

Para la Parte 2, cambiar `piloto` por `parte2` (30 instancias por punto; unos 20–25 minutos).

## Fase 2: despliegue con Docker Compose

```bash
python -m fase2.dimensionar
docker compose -f fase2/docker-compose.yml up -d
python -m fase2.verificar_despliegue
docker compose -f fase2/docker-compose.yml down
```

El primer comando debe informar criticidad 435 con 16 384 MB, y excluir `catalogo` y `reportes`.

## Uso de IA

Los algoritmos de `src/knapsack.py` partieron de un borrador generado con Claude (Anthropic, Claude Opus 5.5) a partir de nuestro pseudocódigo; el generador de instancias (`src/generador.py`) y los scripts de `experiments/`, `fase2/` y `docs/` también partieron de borradores generados con esa herramienta. El equipo los modificó y adaptó al caso de uso (dimensionar microservicios en un host Docker), los revisó y los ejecutó: las 249 pruebas cubren los algoritmos y `verificar.py` confirma los 300 valores del piloto. El registro completo está en el Anexo B de la bitácora (Equipo_6_Bitacora2.pdf).
