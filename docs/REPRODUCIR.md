# Cómo reproducir el experimento

Hay tres modos de ejecución:

| Modo | Para qué sirve | Instancias por punto | Duración aproximada* |
|---|---|---|---|
| `rapido` | Comprobar que todo funciona | 3 | 20 s |
| `piloto` | Reproducir la medición de la Parte 1 | 10 | 2 min |
| `parte2` | Experimento de la Parte 2 (H1–H4) | 30 | ≈ 55 min (tres familias; medido el 04/12/2026 en un i5-8265U) |

\* Medido en una máquina virtual con 2 vCPU. En una computadora de escritorio suele ser más rápido.

Cada corrida hace, en orden: pruebas → registro del ambiente → medición → análisis → gráficas → verificación. Los resultados quedan en `experiments/resultados/<modo>/`.

---

## Paso 0. Requisitos

- **Git** para clonar el repositorio.
- **Opción A:** Docker Desktop (Windows o macOS) o Docker Engine (Linux).
- **Opción B:** Python 3.13.

Antes de medir, cierra programas pesados (navegador, videollamadas) y conecta la laptop a la corriente: el ruido de otros procesos afecta los tiempos.

## Paso 1. Obtener el código

```bash
git clone https://github.com/angelparejo/mochila-dimensionamiento-docker.git
cd mochila-dimensionamiento-docker
```

## Paso 2A. Ejecutar con Docker (recomendado)

```bash
docker build -t mochila-dim .
```

Corre el modo rápido para comprobar que todo funciona:

```bash
docker run --rm mochila-dim rapido
```

Corre el piloto guardando los resultados en tu carpeta (para la Parte 2, cambia `piloto` por `parte2`):

- Linux, macOS o Git Bash:
  ```bash
  docker run --rm -v "$(pwd)/experiments/resultados:/app/experiments/resultados" mochila-dim piloto
  ```
- Windows PowerShell:
  ```powershell
  docker run --rm -v "${PWD}/experiments/resultados:/app/experiments/resultados" mochila-dim piloto
  ```

## Paso 2B. Ejecutar sin Docker

Crear el entorno e instalar las dependencias (versiones fijas en `requirements.txt`):

- Linux o macOS:
  ```bash
  python3.13 -m venv .venv
  source .venv/bin/activate
  pip install -r requirements.txt
  ```
- Windows PowerShell:
  ```powershell
  py -3.13 -m venv .venv
  .venv\Scripts\Activate.ps1
  pip install -r requirements.txt
  ```

Correr todo:

- Linux, macOS o Git Bash: `bash reproducir.sh piloto`
- Windows PowerShell (los mismos pasos, uno por uno):
  ```powershell
  python -m pytest -q
  python -m experiments.entorno   --modo piloto
  python -m experiments.benchmark --modo piloto
  python -m experiments.analizar  --modo piloto
  python -m experiments.graficar  --modo piloto
  python -m experiments.verificar --modo piloto
  ```

## Paso 3. Revisar los resultados

En `experiments/resultados/<modo>/`:

| Archivo | Contenido |
|---|---|
| `entorno.json` | CPU, núcleos, RAM, sistema y versión de Python. Va en la sección 8.1. |
| `tiempos.csv` | Una fila por instancia y algoritmo: valor obtenido y mediana de 5 repeticiones (ms). |
| `memoria.csv` | Memoria pico (tracemalloc) de la PD completa y de una fila (H4). |
| `resumen.md` | Tablas por punto (tiempo, razón media con IC 95 %, mínimo, óptimos) y veredicto de H1–H4. |
| `resumen.json` | Lo mismo en formato de datos. |
| `figura1.png` | Tiempo y calidad (paneles A–D). |
| `figura2.png` | H3 (instancias correlacionadas) y H4 (memoria). |

Cómo se decide cada hipótesis (`experiments/analizar.py`):

- **H1:** se sostiene si no hay ninguna instancia con V_voraz > V_PD.
- **H2:** se sostiene si la recta tiempo de la PD frente a W (serie B, n = 200) tiene R² ≥ 0,98.
- **H3:** se sostiene si, para cada n, la razón media del voraz por densidad baja en instancias correlacionadas y los intervalos de confianza no se solapan.
- **H4:** compara la memoria pico de la PD completa con la de una fila (factor y factor/n) y el tiempo relativo (criterio ±20 %).

## Paso 4. Verificación de reproducibilidad

`experiments/verificar.py` compara la corrida con `experiments/referencia/<modo>.json`:

- Los **valores** (V de cada algoritmo en cada instancia) dependen solo de la semilla 202611, así que deben coincidir exactamente en cualquier máquina (300 valores en el piloto).
- Los **tiempos** cambian entre máquinas; solo se revisa la forma del crecimiento: pendiente log-log de la PD en la serie A entre 1,7 y 2,3, de los voraces entre 0,8 y 1,5, y de la PD frente a W entre 0,8 y 1,25.

## Paso 5. Fase 2: dimensionar y desplegar con Docker Compose

1. Editar `fase2/servicios.json` si se quiere otro host o servicios. W = `ram_fisica_mb` − `reserva_sistema_mb` (por defecto 18 432 − 2 048 = 16 384 MB, el caso ilustrativo).
2. Fase 1, generar el archivo:
   ```bash
   python -m fase2.dimensionar
   ```
   Resultado esperado: criticidad 435, 16 384 MB, excluidos `catalogo` y `reportes`. Para comparar con los voraces: `--algoritmo densidad` (425) o `--algoritmo valor` (400).
3. Fase 2, levantar los contenedores (imagen `alpine`, solo duermen):
   ```bash
   docker compose -f fase2/docker-compose.yml up -d
   ```
4. Verificar los límites aplicados:
   ```bash
   python -m fase2.verificar_despliegue
   ```
5. Apagar:
   ```bash
   docker compose -f fase2/docker-compose.yml down
   ```

Los límites de memoria son topes, no reservas: Docker levanta los contenedores aunque la computadora tenga menos de 16 GB de RAM. Eso confirma que Docker Engine no comprueba la suma de los límites, y por eso el dimensionamiento debe hacerse antes.
