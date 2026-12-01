# Lupa 0/1 para instituciones · guion de presentación ejecutiva

> **Ejercicio hipotético.** Esto no forma parte de la entrega académica. Plantea cómo se presentaría Lupa 0/1 como producto a gerentes y a quienes deciden en una institución. Las cifras del sistema son reales, medidas el 30/11/2026. Precios, clientes y plazos de la versión Plus son supuestos que hay que validar.

## 1. Idea central (para decir en 20 segundos)

Muchas decisiones de dinero se toman con algoritmos de optimización: qué proyectos financiar con el presupuesto disponible, cómo repartir servidores, qué carga lleva cada camión. Si ese código tiene un error, **no se cae: decide mal en silencio**. Lupa 0/1 audita ese código antes de que decida, con evidencia que se puede reproducir y sin enviar datos fuera de la institución.

## 2. Público y lo que le importa

| Quién | Lo que quiere oír | Cómo se le responde |
|---|---|---|
| Gerencia general / finanzas | Riesgo y dinero | Un error silencioso en la asignación de presupuesto cuesta más que la auditoría |
| Gerencia de TI | Que no sea otro sistema difícil de operar | Un comando, un contenedor, sin red, panel en el navegador |
| Seguridad de la información | Que el código y los datos no salgan | Corre aislado: sin red, solo lectura, sin privilegios |
| Auditoría interna / cumplimiento | Evidencia trazable | Cada veredicto queda registrado con versión, semilla y contraejemplo |

## 3. Estructura (12 minutos, 7 láminas)

| # | Lámina | Mensaje | Tiempo |
|---|---|---|---|
| 1 | El problema | "Su código de asignación puede estar equivocado y nadie lo nota." Ejemplo: un programa que reporta el valor correcto pero elige objetos que **no caben** (mutante M4) | 1,5 min |
| 2 | Qué es Lupa | Un auditor automático: propone pruebas, las ejecuta aisladas, verifica y corrige su propio plan | 1 min |
| 3 | **Demostración en vivo** | Ver sección 4 | 4 min |
| 4 | Resultados medidos | 8 de 8 errores detectados, 0 falsas alarmas, 304 pruebas, auditoría completa en menos de 1 minuto | 1,5 min |
| 5 | Seguridad y despliegue | Docker sin red, solo lectura, panel solo en la máquina local. Se instala en un servidor propio en una tarde | 1,5 min |
| 6 | Planes | Básico, Institucional y Plus con IA (sección 5) | 1,5 min |
| 7 | Próximo paso | Piloto de 30 días con un algoritmo real de la institución | 1 min |

## 4. Demostración (4 minutos)

1. **Panel** (http://localhost:8080): mostrar 8/8 detectados, 0 falsos positivos y la matriz de detección.
2. **Error silencioso:** `python -m agent auditar --codigo mutants/M4_reconstruccion.py`. Decir: "El valor que reporta es correcto. Un control que solo compara resultados lo aprueba. Lupa revisa la selección y lo rechaza con un contraejemplo concreto."
3. **Código de un tercero:** `python -m agent auditar --codigo revision_p4/codigo/B.py`. Decir: "Esto lo escribió alguien más; Lupa encuentra el caso límite en segundos."
4. **Promesa falsa:** `python -m agent afirmacion "el voraz logra la mitad" --condicion True --fraccion 0.5`. Decir: "Si un proveedor le asegura que su atajo da al menos la mitad del óptimo, Lupa busca el contraejemplo. Aquí lo encontró."
5. **Falsa alarma evitada:** `python -m agent auditar --codigo mutants/M8_equivalente.py` dice "sin errores detectados". Decir: "No lo condena solo por ser distinto. Por eso confían en él los equipos de desarrollo."

Plan B si falla la demo en vivo: video grabado de los mismos 5 pasos.

## 5. Planes (supuestos)

| | Básico | Institucional | Plus con IA (futuro) |
|---|---|---|---|
| Auditoría por comando y panel | ✓ | ✓ | ✓ |
| Validadores V1–V4 y mutantes | ✓ | ✓ | ✓ |
| Despliegue en servidor propio, sin red | ✓ | ✓ | ✓ |
| Integración con el repositorio (cada cambio se audita solo) | | ✓ | ✓ |
| Adaptación a sus algoritmos (presupuesto, rutas, turnos) | | ✓ | ✓ |
| Análisis e informes en tiempo real con IA | | | ✓ |
| Precio | [por definir] | [por definir] | [por definir] |

## 6. Versión Plus con IA en tiempo real (supuesto)

**Sí se puede ofrecer y sí potencia el sistema, siempre que la IA siga sin ser la que decide.** Es la misma regla que hoy aplicamos en el curso: la IA propone y los validadores deciden.

Lo que agregaría:

| Función | Qué hace la IA | Qué sigue siendo determinista |
|---|---|---|
| Hipótesis en vivo | Lee el código y propone casos límite nuevos en cada auditoría | Cada hipótesis se ejecuta aislada y se descarta si rechaza un programa correcto |
| Explicación para gerentes | Traduce el contraejemplo a lenguaje de negocio ("este proyecto quedó por fuera aunque cabía") | El contraejemplo y el veredicto |
| Análisis de tendencias | Resume cómo evolucionan los errores entre versiones del código | Los números vienen de la matriz y del registro |
| Borrador de informe | Redacta el informe de auditoría | Una persona lo revisa y firma |

Argumento de venta basado en nuestra propia evidencia: en este proyecto medimos a la IA. Detectó los errores sembrados en los 3 casos del Prompt 4, pero también cometió **2 imprecisiones** y rotuló como contraejemplo un caso que no lo era (LIM-09). Por eso el plan Plus **no** confía en la IA sin verificar: todo lo que propone pasa por los validadores.

Condiciones que habría que resolver antes de venderla:

1. **Privacidad:** la IA no debe recibir datos de la institución sin autorización. Opción: un modelo instalado en el servidor de la institución.
2. **Reproducibilidad:** guardar cada prompt y cada respuesta con su huella, como en `logs/ia/`.
3. **Costo:** cada auditoría con IA consume tokens. Hay que medirlo en el piloto.
4. **Firma humana:** ningún informe sale sin revisión de una persona.

## 7. Objeciones frecuentes

| Objeción | Respuesta |
|---|---|
| "Nuestro código ya tiene pruebas." | Las pruebas comparan resultados. M4 pasa esa comparación y aun así elige mal. Lupa revisa la selección, la tabla y las afirmaciones. |
| "¿Y si Lupa se equivoca?" | Se mide: tiene un mutante equivalente de control y 0 falsas alarmas. Cuando no puede verificar algo, responde *sin evidencia* en lugar de adivinar. |
| "Solo sirve para la mochila." | Hoy sí, y es una limitación real. El diseño (validadores, mutantes, agente) se extiende a otros problemas de asignación; eso es el plan Institucional. |
| "No queremos IA tocando nuestro código." | Los planes Básico e Institucional no usan IA. En Plus, la IA corre aislada y no decide. |

## 8. Lo que no hay que prometer

- Que el código auditado "es correcto". Lupa dice "sin errores detectados en el dominio probado".
- Cifras de ahorro que no se hayan medido en un piloto.
- La versión Plus como disponible hoy.
