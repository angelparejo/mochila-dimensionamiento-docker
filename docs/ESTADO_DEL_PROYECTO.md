# Estado del proyecto y qué le toca al equipo (30/11/2026)

## ¿Está completo el código?

**Para el Producto 1 (martes 01/12): sí.** Se cumplen todos los requisitos que pide la guía:

| Requisito del Producto 1 | Estado |
|---|---|
| Comando único | `bash run_all.sh` (o `docker compose up --build`) |
| ≥ 2 validadores con ≥ 4 pruebas negativas | 4 validadores (V1: 6, V2: 5, V3: 4, V4: 5) |
| ≥ 3 mutantes | 9 (8 con error y 1 equivalente) |
| 1 ciclo del agente registrado | `logs/agent.jsonl`, dos iteraciones, parada (a) |
| Medición preliminar | `experiments/resultados/rapido/` |
| Registro inicial de IA y semáforo | `logs/ia/IA-001…006.json`, semáforo ámbar |
| Entorno aislado declarado | `docker-compose.yml` (falta probarlo en una PC del equipo) |

**Para la entrega final (viernes 04/12): no.** Falta:

| Pendiente | Tipo |
|---|---|
| E1: medición con familias y tamaños crecientes (`bash reproducir.sh parte2`) | Código listo, falta correr y analizar |
| E2: detección según número de ejemplos | Falta programar (pequeño) |
| Matriz final y `COBERTURA.md` | Falta escribir |
| Informe ≤ 12 páginas, video, `v1.0-final` | Falta escribir y grabar |
| Nivel de IA (A–D) | C, declarado por el equipo el 07/12/2026 |

## ¿Nosotros debemos hacer los análisis de las salidas?

**Sí, y es obligatorio.** La guía clasifica en **rojo** delegar el juicio a la IA. El sistema produce evidencia; la interpretación la firma el equipo. Una IA (incluido Claude) puede proponer un borrador, pero el equipo debe comprobarlo contra los datos y quedar registrado quién lo revisó, como hicieron con el Prompt 4.

Preguntas que el equipo debe responder con sus palabras:

| Salida | Pregunta que deben responder |
|---|---|
| `deteccion/matriz.md` | ¿Por qué M4 solo lo detecta V1? ¿Qué dice eso de los validadores diferenciales? |
| `deteccion/matriz_iter1.md` | ¿Por qué se descartó H-S-IDENT? ¿Qué enseña el mutante equivalente? |
| `rapido/` (pendientes ≈ 2 y ≈ 1) | ¿Es consistente con Θ(nW) si W = 5n? ¿Por qué con tan pocas instancias no se puede concluir? |
| Afirmaciones (V4) | ¿Qué significa que una afirmación "no fue refutada"? ¿Por qué no prueba que sea cierta? |
| Prompt 4 | ¿Qué parte del trabajo de la IA fue útil y cuál hubo que corregir? |
| Límites | ¿Qué errores no detectaría el sistema? (por ejemplo, fuera de n ≤ 20 y Σv ≤ 200 000, V3 da *sin evidencia*) |
