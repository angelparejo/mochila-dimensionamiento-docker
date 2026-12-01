# Prompts humanizados — mochila 0/1

Versión definitiva. Copiar el contenido de cada bloque tal cual. Cada prompt se usa en un chat nuevo.
El prompt 4 se usa en tres chats nuevos, uno por versión del código: el texto es idéntico y solo cambia el código pegado al final.

Decisiones aplicadas: "id" libre (sin formato fijado); S ordenada de menor a mayor (prompts 3 y 4); W descrita igual en los cuatro (entero mayor o igual que 0); la nota del prompt 3 se reduce a una frase neutra sobre los empates (el criterio de comparación va en la metodología, no en el prompt).

---

## Prompt 1: afirmaciones sobre el voraz

```text
Piensa en el problema de la mochila 0/1. Tenemos n objetos, numerados del 0 al n-1. Cada objeto i tiene un peso w[i] y un valor v[i], ambos enteros positivos. La mochila tiene una capacidad W, que es un entero mayor o igual que 0.

El algoritmo voraz que vamos a usar funciona por densidad. Primero ordena los objetos según v[i]/w[i], de mayor a menor; si dos objetos tienen la misma densidad, va primero el de menor índice. Después recorre esa lista de principio a fin y mete en la mochila cada objeto que todavía quepa. Si un objeto no cabe, lo salta y sigue con el siguiente, es decir, no se detiene en el primero que no entra.

Quiero que enuncies condiciones en las que este algoritmo da la solución óptima, o en las que al menos garantiza una fracción del valor óptimo.

Responde únicamente con un arreglo JSON. Cada elemento debe tener estos campos:
- "id": un identificador del elemento.
- "tipo": "optimalidad" si la condición asegura la solución óptima, o "garantia" si asegura una fracción del óptimo.
- "enunciado": el resultado expresado en palabras.
- "condicion": la condición que tiene que cumplirse, explicada en palabras.
- "condicion_python": la misma condición como expresión booleana de Python sobre las listas w y v y el entero W, o null si no se puede expresar así.
- "fraccion": en las garantías, un número entre 0 y 1 con la fracción del óptimo que se asegura; en las de optimalidad, null.
- "confianza": "alta", "media" o "baja", según lo seguro que estés del resultado.
```

---

## Prompt 2: propiedades e invariantes de la PD

```text
Piensa en el problema de la mochila 0/1 resuelto con programación dinámica de abajo arriba (bottom-up). Tenemos n objetos, numerados del 0 al n-1. Cada objeto i tiene un peso w[i] y un valor v[i], ambos enteros positivos, y la capacidad W es un entero mayor o igual que 0. La tabla dp tiene n+1 filas y W+1 columnas, y dp[i][c] guarda el mejor valor que se puede conseguir usando solo los i primeros objetos con una capacidad c.

Quiero que propongas propiedades e invariantes de esa tabla que se puedan comprobar de forma automática.

Responde únicamente con un arreglo JSON. Cada elemento debe tener estos campos:
- "id": un identificador del elemento.
- "tipo": "propiedad" o "invariante".
- "enunciado": la propiedad o el invariante, explicado en palabras.
- "verificacion_python": una expresión booleana de Python sobre dp, w, v, W y n que lo compruebe, o null si no se puede escribir así.
- "detectaria": qué tipo de error en una implementación pondría en evidencia.
```

---

## Prompt 3: casos límite

```text
Tengo una función f(w, v, W) que resuelve la mochila 0/1 y devuelve una tupla (V, S): V es el valor óptimo y S es la lista de los índices de los objetos elegidos, ordenada de menor a mayor y empezando en 0. La función debe lanzar ValueError en tres situaciones: si w y v no tienen la misma longitud, si algún peso o valor no es un entero positivo, o si W no es un entero mayor o igual que 0.

Necesito una lista de casos límite y de entradas inválidas para probar esta función.

Responde únicamente con un arreglo JSON. Cada elemento debe tener estos campos:
- "id": un identificador del caso.
- "caso": una descripción breve del caso.
- "w", "v" y "W": la entrada que se le pasa a la función.
- "resultado_esperado": un objeto con "V" y "S", o el texto "ValueError" si la entrada no es válida.
- "justificacion": por qué conviene probar ese caso y por qué se espera ese resultado.

Ten en cuenta que, si hay empates, puede haber varias S válidas.
```

---

## Prompt 4: revisión de código a ciegas (3 chats nuevos, uno por versión)

```text
Revisa esta función de Python, que resuelve la mochila 0/1 con programación dinámica. Esto es lo que debe cumplir: recibe dos listas, w y v, de enteros positivos, y un entero W mayor o igual que 0. Devuelve una tupla (V, S), donde V es el valor óptimo y S es la lista de los índices elegidos, ordenada de menor a mayor y empezando en 0. Si la entrada no es válida, lanza ValueError.

¿Tiene algún error?

[pegar aquí el código de la versión correspondiente]
```
