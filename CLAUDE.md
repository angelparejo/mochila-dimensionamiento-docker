# Lupa 0/1 · instrucciones para Claude Code

Proyecto académico del Equipo 6 (UNEG, Maestría en TI, Análisis y Diseño de Algoritmos, Profa. Ana Isabel Sosa London).
Agente de auditoría algorítmica para la mochila 0/1: núcleo PD Θ(nW), comparación con voraces.
Integrantes: Aaron Urbina, Abraham Salazar, Angel Parejo (coordinación), Anthony Aular, María Brito, Sigles Velasquez.

## Idioma y estilo

- Responde y escribe en español de Venezuela ("rojo", "recuadro", "pizarrón").
- Código con comentarios mínimos: solo donde el porqué no es evidente. Lo leen estudiantes que deben explicarlo.

## Comandos

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
bash run_all.sh              # comando único: pruebas, ciclo del agente, medición rápida
python -m pytest -q          # 304 pruebas
python -m agent auditar --codigo ruta.py
bash ver_panel.sh            # panel en http://localhost:8080 sin Docker
docker compose up --build    # entorno aislado + panel en http://localhost:8080
```

## Estructura

- `algorithms/` PD (tabla y una fila), voraces, fuerza bruta, `referencias.py` (PD por valor).
- `validators/` V1 factibilidad, V2 certificado de tabla, V3 optimalidad diferencial, V4 afirmaciones. Tres veredictos: acepta, rechaza, sin_evidencia.
- `mutants/` M1–M9 (M8 equivalente, control de falsos positivos). Catálogo en `mutants/CATALOGO.md`.
- `agent/` ciclo proponer → ejecutar → verificar → corregir. Cada hipótesis corre en `python -I` aislado (`executor.py`).
- `logs/ia/` registros de IA (Gemini 4 Hydrogen). `logs/agent.jsonl` registro del agente.
- `experiments/` medición; `panel/` página del panel; `bitacora/`, `report/`, `revision_p4/`, `docs/`.

## Reglas de integridad (obligatorias, vienen de la guía del curso)

1. Solo datos sintéticos o públicos. Nunca inventes resultados, errores ni referencias.
2. **Nunca edites el campo `respuesta` de `logs/ia/IA-*.json`**: es texto literal de la IA con hash SHA-256.
3. El juicio sobre los resultados es del equipo. Puedes proponer análisis, pero márcalos como borrador para revisión humana.
4. Todo código generado por IA se ejecuta aislado y se inspecciona antes de integrarlo.
5. Antes de dar algo por terminado: `python -m pytest -q` y `bash run_all.sh` deben pasar, y el agente debe terminar con 0 falsos positivos.
6. No cambies la semilla (202611) ni los mutantes sin anotarlo en la bitácora.

## Git

- Rama de trabajo: `auditoria`. Etiqueta del Producto 1: `v0.1-parte1`. Entrega final: `v1.0-final`.
- Commits por área y responsable (ver `docs/GUIA_WSL.md`, sección 5). Si un commit lo sube otra persona, agrega `Co-authored-by: Nombre <correo>` del responsable.
- No subas `.venv/`, cachés ni secretos.
