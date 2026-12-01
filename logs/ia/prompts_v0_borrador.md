# Prompts v0 (borrador propuesto con apoyo de Claude, 30/11/2026)

Versión previa a la redacción definitiva del equipo (`prompts_v1.md`). Se conserva para que la diferencia
entre v0 y v1 muestre las decisiones humanas (redacción natural, "id" libre, S ordenada, W descrita igual en los
cuatro prompts, nota neutra sobre empates en P3 y salida libre en P4 con clasificación manual pre-registrada).

## P1
Considera la mochila 0/1: n objetos con pesos w[i] y valores v[i] enteros positivos (índices 0 a n-1) y una capacidad W entera mayor o igual que 0. El algoritmo voraz por densidad ordena los objetos por v[i]/w[i] de mayor a menor (en empate, menor índice primero) y recorre la lista completa agregando cada objeto que todavía cabe; no se detiene en el primero que no cabe.
Enuncia condiciones bajo las cuales este algoritmo es óptimo o garantiza una fracción del valor óptimo.
Responde solo con un arreglo JSON. Cada elemento debe tener: "id", "tipo" ("optimalidad" o "garantia"), "enunciado", "condicion" (en palabras), "condicion_python" (expresión booleana de Python sobre las listas w, v y el entero W, o null si no se puede expresar), "fraccion" (número entre 0 y 1 para las garantías, o null) y "confianza" ("alta", "media" o "baja").

## P2
Considera la mochila 0/1 resuelta por programación dinámica bottom-up: n objetos con pesos w[i] y valores v[i] enteros positivos (índices 0 a n-1) y capacidad W. La tabla dp tiene n+1 filas y W+1 columnas, y dp[i][c] es el mejor valor posible usando solo los primeros i objetos con capacidad c.
Propón propiedades e invariantes de la tabla dp que se puedan verificar automáticamente.
Responde solo con un arreglo JSON. Cada elemento debe tener: "id", "tipo" ("propiedad" o "invariante"), "enunciado", "verificacion_python" (expresión booleana de Python sobre dp, w, v, W y n, o null) y "detectaria" (qué tipo de error en una implementación detectaría).

## P3
Una función f(w, v, W) resuelve la mochila 0/1 y devuelve (V, S), donde V es el valor óptimo y S es la lista ordenada de los índices elegidos (empezando en 0). Debe lanzar ValueError si w y v tienen distinta longitud, si algún peso o valor no es un entero positivo, o si W no es un entero mayor o igual que 0.
Lista casos límite y entradas inválidas para probar esta función.
Responde solo con un arreglo JSON. Cada elemento debe tener: "id", "caso", "w", "v", "W", "resultado_esperado" (un objeto con "V" y "S", o el texto "ValueError") y "justificacion".

## P4
Revisa esta función de Python que resuelve la mochila 0/1 por programación dinámica. Contrato: recibe listas w y v de enteros positivos y un entero W mayor o igual que 0; devuelve (V, S), con V el valor óptimo y S la lista ordenada de índices elegidos (desde 0); lanza ValueError ante entradas inválidas.
¿Tiene algún error?
Responde solo con un objeto JSON con: "hay_error" (true o false), "linea" (el texto de la línea con el error, o null), "descripcion" y "entrada_que_falla" (un objeto con w, v y W que muestre el error, o null).
[CÓDIGO]
