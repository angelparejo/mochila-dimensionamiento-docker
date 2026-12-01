# Prompt inicial para Claude Code

Pégalo en Claude Code, dentro de la carpeta del repositorio, después de volcar el contenido de `Lupa01_P1.zip` (ver `docs/GUIA_WSL.md`, sección 3).

---

Lee `CLAUDE.md` y `docs/GUIA_WSL.md`. Estamos en la rama `auditoria`, que parte del commit `9e26bf3`, con los cambios del Producto 1 sin confirmar.

1. Crea el entorno virtual, instala `requirements.txt` y corre `bash run_all.sh`. Si no termina con 304 pruebas aprobadas, la parada (a) y 0 falsos positivos, detente y muéstrame el error. No corrijas nada sin preguntarme.
2. Haz un commit por responsable según la tabla de la sección 6 de `docs/GUIA_WSL.md`, en ese orden: Sigles, Aaron, Anthony, María, Abraham, Angel. Mensajes en español, en imperativo, con el área primero (por ejemplo: `Validadores: V1–V4 con pruebas negativas`). Agrega `Co-authored-by` con el nombre del responsable; te doy los correos cuando me los pidas.
3. Antes de cada commit, muéstrame `git diff --cached --stat` y espera mi confirmación.
4. Al final, corre `git status` (debe estar limpio) y otra vez `python -m pytest -q`.
5. No hagas `push` ni crees la etiqueta hasta que yo lo diga. Cuando lo diga: `git push -u origin auditoria`, `git tag -a v0.1-parte1 -m "Producto 1"` y `git push origin v0.1-parte1`.

No modifiques el campo `respuesta` de `logs/ia/IA-*.json` ni los resultados en `experiments/resultados/`.
