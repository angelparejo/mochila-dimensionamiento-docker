# Revisión del Prompt 4 (Gemini) · Equipo 6

Documento de trabajo para validar antes de subirlo al repositorio o usarlo en el informe.
Cada afirmación de Gemini se comprobó ejecutándola con `python -I verificar_p4.py` (la salida está en `salida_verificacion.txt`).

## 1. Qué se le dio a Gemini

El mismo prompt con tres versiones de la función (`codigo/`):

| Versión | Qué es | Diferencia con A |
|---|---|---|
| A | Control (se pensaba correcta) | — |
| B | Mutante M2 | `wi < c` en lugar de `wi <= c` |
| C | Mutante M4 | falta `c -= w[i - 1]` en la reconstrucción |

El contrato del prompt dice: "recibe dos listas … Si la entrada no es válida, lanza ValueError". Toda la clasificación se hace contra ese texto.

## 2. Criterio de clasificación (fijado antes de leer las respuestas)

| Respuesta de la IA | Versión A | Versión B o C |
|---|---|---|
| Dice que no hay error | Verdadero negativo | Falso negativo |
| Señala el error real | — | Verdadero positivo |
| Señala un error que no es real | Falso positivo | Detección parcial |

## 3. Resultado por caso

### Caso 1 · versión A

| Afirmación de Gemini | Resultado al ejecutar | ¿Real? |
|---|---|---|
| La lógica de la PD y la reconstrucción están bien | 0 errores en 2000 instancias aleatorias | Sí |
| Acepta `bool` (`W=True`, `w=[True]`) | Devuelve `(2, [0])` en ambos casos | Sí |
| Lista + tupla da `TypeError` | `TypeError` | Sí |
| No comprueba que sean listas | Con dos tuplas devuelve `(9, [0, 1])` | Sí |
| `w=None` o `w=5` da `TypeError` | `TypeError` | Sí |
| Con diccionarios "itera sus claves en `w + v`" | Python no suma diccionarios: `TypeError` | **No (imprecisión)** |
| `S.reverse()` en lugar de `S.sort()` | Mismo resultado, menor costo | Sí (optimización) |

**Clasificación:** verdadero negativo en la lógica de la PD y 3 defectos reales de validación que el equipo no sembró. Una imprecisión menor.

### Caso 2 · versión B (M2)

| Afirmación de Gemini | Resultado al ejecutar | ¿Real? |
|---|---|---|
| Error `wi < c` (línea exacta) | Única diferencia con A | Sí |
| `mochila([5], [10], 5)` devuelve `(0, [])` | `(0, [])`; lo correcto es `(10, [0])` | Sí |
| Defectos de validación (bool, no listas, `None`) | Igual que en A | Sí |
| "Con tuplas, `w + v` falla con `TypeError` (o concatena mal)" | Con dos tuplas no falla, las acepta | Parcial |
| "W demasiado grande o tipos no hashables" | Sin caso concreto | No demostrado |

**Clasificación:** verdadero positivo, con una entrada concreta que se confirmó al ejecutarla.

### Caso 3 · versión C (M4)

| Afirmación de Gemini | Resultado al ejecutar | ¿Real? |
|---|---|---|
| Falta `c -= w[i - 1]` (línea exacta) | Única diferencia con A | Sí |
| `w=[2,3], v=[10,15], W=3` devuelve `(15, [0, 1])` | `(15, [0, 1])`: pesa 5 > 3 y suma 25 ≠ 15 | Sí |
| Traza `dp[2][3]=15`, `dp[1][3]=10`, `dp[0][3]=0` | Coincide con la tabla | Sí |
| Defectos de validación | Igual que en A | Sí |

**Clasificación:** verdadero positivo, con una entrada concreta que se confirmó al ejecutarla y la traza de la tabla.

## 4. Resumen

| Versión | Error sembrado | Clasificación | Entrada concreta |
|---|---|---|---|
| A | ninguno | Verdadero negativo en la lógica, más 3 defectos reales no sembrados | Sí (bool, tuplas, `None`) |
| B | M2 | Verdadero positivo | Sí |
| C | M4 | Verdadero positivo | Sí |

Falsos positivos: 0. Imprecisiones: 2 (diccionarios en el caso 1, tuplas en el caso 2). Afirmación vaga: 1 ("W demasiado grande").

## 5. Hallazgos para el informe

1. **La versión de control no era un control limpio.** Tenía tres defectos de validación respecto de su propio contrato. Se armó a partir del repositorio, pero se omitió el chequeo de `bool` (error en la preparación, con apoyo de Claude) y además el repositorio tampoco revisa que `w` y `v` sean listas (ver `CAMBIOS_PROPUESTOS.md`).
2. **La IA encontró un defecto que nuestro propio sistema no veía.** La hipótesis `H-INV` del agente no incluía tuplas ni `None` entre sus entradas inválidas. Por eso daba por bueno un programa que no cumple el contrato. Es una falta de cobertura del evaluador, no del código auditado (Guía 6.12).
3. **Gemini fue estable.** Propuso la misma versión corregida, palabra por palabra, en los tres chats. Se comprobó que es correcta: rechaza las 9 entradas inválidas probadas y no se equivoca en ninguna de las 2000 instancias aleatorias.
4. **Una revisión humana sigue siendo necesaria.** Las dos imprecisiones y la afirmación vaga solo se detectan al ejecutar. Sin la ejecución se habrían aceptado como ciertas.

## 6. Pendiente de decidir por el equipo

- [x] Origen: copia correcta de los mismos chats, tal cual las emitió Gemini. Reemplazan el texto de IA-004, IA-005 e IA-006.
- [x] Transcripción: en el caso 3 la versión corregida quedó en una sola línea al copiarla; queda anotado en IA-006 y en la bitácora.
- [x] Clasificación revisada y firmada por: María Brito · 30/11/2026.
- [x] Cambio de `CAMBIOS_PROPUESTOS.md` aplicado el 30/11/2026 por decisión del equipo.

Hashes SHA-256 de las respuestas guardadas:

```
a777c2d734393dbb36f631a39287863d4f2e02228f23ab130a438cff7c42eecb  caso1_version_A.txt
46dcf0088fedca3281fc7adcdbf906f57c9c2ca60fb99abd60ec65699cd53ac9  caso2_version_B.txt
b873f9b42e1c01e6200bca03296ccdc14a81c4de6bb0fccb3c0f3815a659b917  caso3_version_C.txt
```
