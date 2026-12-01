# Guía: construir, probar y desplegar Lupa 0/1 en Ubuntu (WSL) con Claude Code

Probado en Python 3.12 (el de Ubuntu 24.04) y 3.13, desde una copia limpia: 304 pruebas pasan y la corrida completa tarda menos de 1 minuto.

## 1. Preparar Ubuntu en WSL

En PowerShell de Windows (solo si aún no tienes WSL):

```powershell
wsl --install -d Ubuntu-24.04
```

En la consola de Ubuntu:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip make unzip
```

Trabaja dentro del sistema de archivos de Linux (`~/...`), no en `/mnt/c/...`: es mucho más rápido y evita problemas de permisos.

## 2. Docker (para el entorno aislado)

Elige una opción:

- **Docker Desktop en Windows:** en *Settings → Resources → WSL Integration*, activa tu Ubuntu. Luego, en Ubuntu, `docker version` debe responder.
- **Docker Engine dentro de Ubuntu:**

  ```bash
  sudo apt install -y docker.io docker-compose-v2
  sudo usermod -aG docker $USER    # cierra y vuelve a abrir la consola
  ```

Comprueba que tienes Compose v2: `docker compose version`.

## 3. Obtener el código y aplicar el Producto 1

```bash
cd ~
git clone https://github.com/angelparejo/mochila-dimensionamiento-docker.git
cd mochila-dimensionamiento-docker
git switch -c auditoria 9e26bf3    # si dice que la rama ya existe: git switch auditoria
```

Copia `Lupa01_P1.zip` a tu carpeta de Ubuntu (desde Windows: `\\wsl$\Ubuntu-24.04\home\<usuario>`) y vuelca su contenido sobre el clon:

```bash
cd ~
unzip -q Lupa01_P1.zip -d lupa_zip
cd mochila-dimensionamiento-docker
git rm -rq .                       # quita los archivos viejos; .git queda intacto
cp -a ~/lupa_zip/build/. .         # copia la versión del Producto 1
git add -A
git status --short | head          # verás renombres (R), cambios (M) y archivos nuevos (A)
```

Probado: 92 archivos cambian, git reconoce los renombres `src → algorithms` y pasan las 304 pruebas.

## 4. Construir y correr sin Docker

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
bash run_all.sh
```

Debes ver al final: `304 passed`, `Parada: (a) …0 falsos positivos` y `Listo.`

Abrir el panel en el navegador de Windows:

```bash
bash ver_panel.sh
```

Luego abre **http://localhost:8080**. WSL reenvía `localhost` a Windows automáticamente.

## 5. Desplegar con Docker (entorno aislado)

```bash
docker compose up --build
```

- `auditor` corre `run_all.sh` sin red, en solo lectura, sin privilegios.
- Cuando termina bien, arranca `panel` en **http://localhost:8080** (solo en esta máquina, solo lectura).
- Detener: `Ctrl+C` y luego `docker compose down`.

Comprobaciones para la bitácora (sección 7):

```bash
docker compose run --rm auditor python -c "import socket; socket.create_connection(('8.8.8.8', 53), 2)"   # debe fallar: no hay red
docker compose run --rm auditor touch /app/prueba                                                       # debe fallar: solo lectura
```

## 6. Subir a GitHub con Claude Code

Desde la carpeta del repositorio:

```bash
claude
```

Claude Code lee `CLAUDE.md` automáticamente. Pega el prompt de `docs/PROMPT_CLAUDE_CODE.md`. Hace los commits por responsable, corre las pruebas y crea la etiqueta. **Revisa cada commit antes de autorizar el `push`.**

Reparto de commits:

| Responsable | Archivos |
|---|---|
| Abraham Salazar | `agent/executor.py`, `agent/loop.py`, `agent/run_hyp.py`, `agent/__main__.py`, `Dockerfile`, `docker-compose.yml`, `run_all.sh`, `ver_panel.sh`, `Makefile` |
| Aaron Urbina | `validators/`, `algorithms/referencias.py`, `tests/test_validators.py` |
| Anthony Aular | `mutants/`, `tests/test_agente.py` |
| Sigles Velasquez | `algorithms/knapsack.py` (salvo el cambio del P4), `experiments/`, renombres `src → algorithms`, `fase2 → extras/fase2` |
| María Brito | `agent/catalog.json`, `agent/generator.py`, `agent/instancias.py`, `agent/objetivos.py`, `logs/ia/formalizaciones_equipo.json`, `logs/ia/prompts_v1.md`, cambio del P4 (`revision_p4/`, `tests/test_entrada_no_lista.py`) |
| Angel Parejo | resto de `logs/ia/`, `agent/registro.py`, `agent/ia_importar.py`, `bitacora/`, `README.md`, `panel/`, `docs/`, `CLAUDE.md`, `report/` |

## 7. Si algo falla

| Síntoma | Causa probable | Solución |
|---|---|---|
| `python: command not found` | No activaste el entorno virtual | `. .venv/bin/activate` |
| El navegador no abre `localhost:8080` | Puerto ocupado o WSL sin reenvío | `PUERTO=8090 bash ver_panel.sh`, o reinicia WSL con `wsl --shutdown` |
| `permission denied` con Docker | Tu usuario no está en el grupo `docker` | `sudo usermod -aG docker $USER` y reabre la consola |
| `depends_on ... service_completed_successfully` no reconocido | Compose v1 | Instala Compose v2 |
| Pruebas lentas | Repositorio en `/mnt/c/` | Muévelo a `~/` |
