# Lupa 0/1 · Agente de auditoría algorítmica para la mochila 0/1

Equipo 6 · Maestría en Tecnologías de la Información (UNEG) · Análisis y Diseño de Algoritmos, 2026-III
Línea F: programación dinámica y voraces. Integrantes: Aaron Urbina · Abraham Salazar · Angel Parejo · Anthony Aular · María Brito · Sigles Velasquez.

**Lupa 0/1** es un nombre ficticio. El sistema audita **código**: recibe una implementación de la mochila 0/1, propone hipótesis
sobre ella, las ejecuta en un entorno aislado y decide con **validadores deterministas** qué se acepta, qué se rechaza y qué
queda sin evidencia. La IA solo propone hipótesis; ninguna afirmación se acepta sin verificación. El juicio final es del equipo.

- **Núcleo de auditoría profunda:** mochila 0/1 por PD (tabla con reconstrucción y variante de una fila), según la guía para el Grupo 6.
- **Comparación obligatoria:** voraz por densidad y por valor, con sus contraejemplos.
- **Referencias independientes:** fuerza bruta (n ≤ 20) y PD indexada por valor (`algorithms/referencias.py`).

## Comando único

```bash
bash run_all.sh                 # pruebas, registros de IA, ciclo del agente y medición preliminar
docker compose up --build       # lo mismo, aislado, y además sirve el panel en http://localhost:8080
```

Sin Docker: Python 3.13 y `pip install -r requirements.txt`. En Windows sin `make`, usar Git Bash para `bash run_all.sh`.

Otros comandos:

```bash
python -m agent auditar                                   # ciclo completo
python -m agent auditar --codigo ruta/a/mi_mochila.py     # audita un archivo que expone mochila(w, v, W) -> (V, S)
python -m agent afirmacion "texto" --condicion "len(set(w)) <= 1" --fraccion 0.5
python -m agent.ia_importar                               # valida los registros de IA y sus huellas
```

## Arquitectura

| Componente | Archivo | Qué hace |
|---|---|---|
| Generador | `agent/generator.py`, `agent/catalog.json`, `agent/ia_importar.py` | Propone hipótesis: catálogo del equipo, respuestas de IA grabadas (`logs/ia/`) y correcciones dirigidas |
| Ejecutor | `agent/executor.py`, `agent/run_hyp.py` | Corre cada hipótesis en un proceso aislado (`python -I`, entorno vacío, límite de tiempo) |
| Evaluador | `validators/` | V1 factibilidad · V2 certificado de tabla · V3 optimalidad diferencial · V4 afirmaciones y contraejemplos |
| Registro | `agent/registro.py` → `logs/agent.jsonl` | Un evento por línea: hipótesis, objetivo, semilla, comando, resultado, commit, versiones |
| Juicio humano | `bitacora/`, `logs/ia/formalizaciones_equipo.json` | Decisiones, clasificaciones y límites; responsabilidad del equipo |

**Ciclo y parada:** proponer → ejecutar → verificar → corregir. Se detiene si (a) todos los mutantes se detectan con ≥ 2 hipótesis
independientes y no hay falsos positivos, (b) una iteración no produce hipótesis nuevas, o (c) se llega a 3 iteraciones.
Una hipótesis que rechaza un programa correcto (la PD de referencia o el mutante equivalente) se considera **falsa** y se descarta.

## Validadores: qué prueban y qué no

| Validador | Prueba | No prueba |
|---|---|---|
| V1 Factibilidad | Índices válidos y sin repetir, Σw ≤ W, V = Σv de S. O(n) | Que V sea óptimo |
| V2 Certificado de tabla | Dimensiones, fila 0 nula, recurrencia en cada celda y dp[n][W] = V. Θ(nW) | Que la reconstrucción S sea correcta |
| V3 Optimalidad diferencial | V = óptimo según fuerza bruta y PD por valor | Nada fuera del dominio de las referencias (allí: sin evidencia) |
| V4 Afirmaciones | Refuta "voraz ≥ f·OPT bajo C" con una instancia válida verificada | Que la afirmación sea verdadera en general |

Cada validador tiene pruebas positivas y al menos cuatro negativas (`tests/test_validators.py`).

## Banco de mutantes

`mutants/M1…M9` (ver `mutants/CATALOGO.md`): frontera, condición, índice, reconstrucción, orden de bucle, inicialización,
índice negativo, un mutante **equivalente** (control de falsos positivos) y uno que no corre (error de ejecución).

## Uso de IA

**Semáforo: ámbar** para las dos herramientas: apoyo declarado y verificado. Las conclusiones y el juicio sobre los resultados son del equipo.

| Herramienta | Para qué se usó | Cómo se controla |
|---|---|---|
| **Gemini (Google)**, aplicación, modelo **Gemini 4 Hydrogen (Everyday help)** seleccionado manualmente (no "Auto", porque Auto no permite saber qué modelo respondió) | Proponer hipótesis y casos de prueba para el agente | "IA grabada": prompts fijos (`logs/ia/prompts_v1.md`) en chats nuevos; respuestas copiadas sin editar en `logs/ia/IA-00X.json` con huella SHA-256; el agente las convierte en hipótesis y las verifica |
| **Claude (Anthropic)**, mediante Claude Code | Apoyo para estructurar y programar el prototipo | El código se ejecuta aislado y lo revisa el equipo antes de integrarlo; las pruebas (`python -m pytest -q`) y `bash run_all.sh` deben pasar con 0 falsos positivos |

- **Nivel de disponibilidad (A–D):** C (decisión del equipo, 07/12/2026).

## Entorno aislado

`docker-compose.yml`: el servicio `auditor` corre sin red (`network_mode: none`), con sistema de archivos de solo lectura,
sin capacidades (`cap_drop: ALL`), `no-new-privileges`, límite de 256 procesos y 2 GB, usuario sin privilegios (uid 1000).
Solo escribe en `logs/` y `experiments/resultados/`. El panel es de **solo lectura** y no ejecuta auditorías.

## Reproducibilidad

- Semilla `202611` (instancias del agente, pruebas diferenciales). Hypothesis: `derandomize=True`, `database=None`.
- Versiones fijadas en `requirements.txt` (pytest 9.1.1, hypothesis 6.170.15, matplotlib 3.11.2). Python 3.13.
- Los valores son idénticos en cualquier máquina; los tiempos varían.

## Estructura

```
agent/ algorithms/ mutants/ validators/ tests/ experiments/ logs/ bitacora/ report/ panel/ extras/
```

`extras/fase2/` contiene el despliegue con Docker Compose de la Bitácora 2; queda fuera del alcance del proyecto integrador.

## Experimentos de la Bitácora 2

`bash reproducir.sh piloto|parte2|rapido` sigue disponible (mediciones de tiempo, calidad y memoria).

## Documentación de apoyo

- `docs/GUIA_WSL.md`: construir, probar y desplegar en Ubuntu (WSL) y subir con Claude Code.
- `docs/CASOS_DE_PRUEBA.md`: pruebas automáticas, de aceptación y de despliegue.
- `docs/ESTADO_DEL_PROYECTO.md`: qué está listo, qué falta y qué debe analizar el equipo.
- `docs/negocio/PRESENTACION_EJECUTIVA.md`: ejercicio hipotético de presentación a gerentes.
- Sin Docker, el panel se abre con `bash ver_panel.sh` en http://localhost:8080.
