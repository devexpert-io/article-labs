Status: ready-for-agent

# Reparto desigual de gastos

## Problema

Hoy, un gasto solo se puede repartir a partes iguales entre sus participantes. En la vida real muchos gastos no se reparten así. En una casa compartida, quien tiene la habitación grande paga más alquiler. En una cena, alguien pide el doble. Algunos gastos se acuerdan por porcentajes. Para anotarlos, el grupo tiene que hacer las cuentas a mano y partir el gasto en varios, o aceptar saldos que no se corresponden con lo acordado.

## Solución

`gasto anotar` acepta dos formas nuevas de repartir un gasto, además del reparto a partes iguales:

- **Por porcentajes**: `--porcentajes Ana=50,Bea=30,Carlos=20`. Cada participante paga ese porcentaje del importe.
- **Por proporciones**: `--partes Ana=2,Bea=1`. A Ana le toca el doble que a Bea.

Los participantes son los miembros que aparecen en la lista. El mensaje de confirmación muestra las partes de cada participante igual que con el reparto a partes iguales. Los saldos tienen en cuenta el reparto de cada gasto.

Vocabulario (`GLOSSARY.md`):
- **Reparto**: la forma en que se divide el importe de un gasto: a partes iguales, por porcentajes o por proporciones.
- **Proporción**: el número entero de cada participante en un reparto por proporciones.
- **Parte**: siempre un importe en euros, nunca el número del reparto.

La opción de la CLI se llama `--partes`, pero en el dominio, el código y los mensajes sus números son **proporciones**.

## Historias de usuario

1. Como miembro de un grupo, quiero anotar un gasto por porcentajes, para reflejar un acuerdo como «Ana paga el 50 %, Bea el 30 % y Carlos el 20 %».
2. Como miembro, quiero anotar un gasto por proporciones, para decir «a Ana le toca el doble que a Bea» sin calcular porcentajes.
3. Como miembro, quiero que los participantes de un reparto desigual sean exactamente los miembros de la lista, para no tener que repetirlos en `--participantes`.
4. Como miembro, quiero que un miembro que no está en la lista no tenga parte en el gasto, para que su saldo no cambie.
5. Como miembro, quiero que el mensaje de confirmación muestre la parte en euros de cada participante, en el mismo formato y orden alfabético que el reparto a partes iguales, para comprobar de un vistazo que el gasto está bien anotado.
6. Como miembro, quiero que las partes sumen siempre exactamente el importe del gasto, para que los saldos del grupo sigan sumando cero.
7. Como miembro, quiero que, cuando el importe no se divida exacto, los céntimos sobrantes vayan a quien más se acerque al céntimo siguiente, para que nadie se aleje más de un céntimo de lo que le toca de verdad.
8. Como miembro, quiero que los empates de céntimos se resuelvan por orden alfabético, como en el reparto a partes iguales, para que el resultado sea predecible.
9. Como miembro, quiero que un reparto por proporciones con todas iguales dé lo mismo que el reparto a partes iguales, para que las dos formas no se contradigan.
10. Como miembro, quiero escribir los nombres sin preocuparme de mayúsculas ni tildes (`ana=50`), igual que en `--participantes`, para no tener que acordarme de cómo se guardó cada nombre.
11. Como miembro, quiero ver un error si un nombre de la lista no es miembro del grupo, para no anotar un gasto con alguien equivocado.
12. Como miembro, quiero ver un error si un miembro aparece dos veces en la lista, para no darle por error dos porcentajes.
13. Como miembro, quiero ver un error si la lista tiene un nombre vacío (por ejemplo, una coma de más), para darme cuenta de que la escribí mal.
14. Como miembro, quiero ver un error si una entrada no tiene `=` o no tiene valor, con un ejemplo de cómo escribirla, para corregirla sin buscar en la ayuda.
15. Como miembro, quiero ver un error si los porcentajes no suman 100, con lo que suman («Los porcentajes suman 90 % y tienen que sumar 100 %.»), para saber cuánto me falta o me sobra.
16. Como miembro, quiero ver un error si escribo un porcentaje de 0, negativo, con decimales, con `%` o que no es un número, para que los porcentajes sean siempre enteros mayores que cero.
17. Como miembro, quiero ver un error claro si escribo un decimal con coma, como `Ana=33,5`, que diga que tienen que ser números enteros sin decimales, en lugar de un error confuso sobre un nombre «5».
18. Como miembro, quiero ver un error si una proporción es 0, negativa, decimal, no es un número o pasa de 1000, para que las proporciones sean siempre enteros razonables.
19. Como miembro, quiero ver un error de uso si escribo a la vez dos o más de `--participantes`, `--porcentajes` y `--partes`, para no dejar en duda cómo se reparte el gasto.
20. Como miembro, quiero que todos estos errores terminen con código 1 y no anoten ni guarden nada, para que un error nunca deje el grupo a medias.
21. Como miembro, quiero poder anotar un gasto por porcentajes o proporciones en el que el pagador no está en la lista, para cuando alguien paga por otros sin participar.
22. Como miembro, quiero poder anotar un reparto desigual con un solo participante (`Ana=100`, `Ana=3`), para que valga igual que en el reparto a partes iguales.
23. Como miembro, quiero que el reparto del gasto quede guardado, para que las partes y los saldos salgan siempre igual cada vez que se calculan.
24. Como miembro de un grupo creado antes de esta funcionalidad, quiero que mis gastos ya anotados se sigan leyendo como repartidos a partes iguales, para no perder ni rehacer nada.
25. Como miembro, quiero que un grupo con un reparto dañado en su fichero se marque como ilegible y diga el motivo, para no calcular saldos con datos inconsistentes.
26. Como miembro, quiero que la ayuda de la CLI explique las tres formas de repartir y su sintaxis, para descubrirlas sin leer la documentación.

## Decisiones de implementación

- **Regla de reparto única por el mayor resto** (`docs/adr/0001-reparto-por-mayor-resto.md`):
  - La parte exacta de cada participante es el importe por su proporción, dividido entre la suma de proporciones. Todo se calcula en céntimos enteros.
  - Cada participante recibe primero su parte exacta redondeada hacia abajo. Los céntimos sobrantes van de uno en uno a quien tenga mayor resto.
  - Si hay empate, va primero quien esté antes por el orden alfabético de la regla 13 (sin distinguir mayúsculas ni tildes).
  - El reparto a partes iguales es el caso con todas las proporciones a 1, y los porcentajes son proporciones que suman 100.
  - La función pura de reparto del dominio, que hoy reparte a partes iguales, pasa a ser esta regla general. Recibe el importe en céntimos y los participantes con su proporción, y devuelve las partes en orden alfabético. A partes iguales tiene que dar exactamente lo mismo que la regla 4 actual.
- **Modelo del gasto**: el gasto conserva sus participantes y gana un reparto opcional. Si no tiene reparto, es a partes iguales. Si lo tiene, se compone de un tipo (porcentajes o proporciones) y una lista de pares miembro–valor. Los miembros del reparto coinciden con los participantes. Las partes no se guardan: se recalculan siempre a partir del reparto.
- **Formato del fichero**:
  - Cada gasto del JSON del grupo puede llevar un campo `reparto` con `tipo` (`"porcentajes"` o `"partes"`) y `valores` (lista de objetos con `miembro` y `valor`). Un gasto a partes iguales no lleva el campo.
  - Al leer, un gasto sin `reparto` es a partes iguales, así que los ficheros antiguos siguen valiendo.
  - La lectura del grupo lo marca como ilegible, con el motivo, si el reparto no cuadra: un tipo desconocido, valores que no son enteros o están fuera de rango, porcentajes que no suman 100, o miembros que no coinciden con los participantes.
- **Anotación en el dominio**: los datos del gasto que recibe la anotación aceptan, como alternativa a los participantes, una lista de entradas de porcentaje o de proporción tal como se escribieron. El dominio hace toda la validación de valores y nombres y devuelve un error con su mensaje en español. La orden no contiene reglas de dominio.
- **Orden `gasto anotar`**:
  - Acepta las opciones `porcentajes` y `partes`. Si recibe más de una de `participantes`, `porcentajes` y `partes`, responde con un error de uso, que va con la línea de uso: «Usa solo una de estas opciones: --participantes, --porcentajes o --partes.».
  - Divide la lista por comas y cada entrada por el primer `=`.
  - Al confirmar, calcula las partes con la regla general y mantiene el mensaje actual sin cambios.
- **Uso y ayuda**:
  - Uso: `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`.
  - Descripción: «anota un gasto, repartido a partes iguales, por porcentajes o por partes».
- **Validación y mensajes** (todos con código 1, sin guardar nada):
  - Porcentajes: enteros mayores que cero, sin `%` ni decimales, que sumen exactamente 100. Si no suman 100: «Los porcentajes suman 90 % y tienen que sumar 100 %.».
  - Proporciones: enteros del 1 al 1000. El tope mantiene los cálculos en céntimos dentro de los enteros seguros.
  - Entrada sin `=` o sin valor: «Falta el porcentaje de "Ana" en --porcentajes. Escríbelo así: Ana=50.», o «Falta la proporción de "Ana" en --partes. Escríbelo así: Ana=2.».
  - Entrada que es solo un número (el `5` que sale al partir `Ana=33,5` por las comas): «Los porcentajes tienen que ser números enteros, sin decimales.», o «Las proporciones tienen que ser números enteros, sin decimales.».
  - Valor no válido: «El porcentaje de Ana tiene que ser un número entero mayor que cero: "0".», o «La proporción de Ana tiene que ser un número entero entre 1 y 1000: "0".».
  - Nombre que no es miembro, repetido o vacío: los mismos mensajes que ya usa `--participantes`.
- **El pagador** puede no estar en la lista. Un solo participante es válido.
- **Documentación**:
  - Modelo de dominio: reescribir la regla 4 como la regla general del mayor resto y añadir las reglas de porcentajes (enteros, suman 100) y de proporciones (enteros del 1 al 1000). Añadir como escenarios y casos límite los ejemplos de los tests.
  - Arquitectura: documentar el campo `reparto` en el formato del fichero y que las partes se recalculan con la función general de reparto.

## Decisiones de pruebas

- Un buen test comprueba el comportamiento externo: la salida y el código de `ejecutar`, el contenido del fichero guardado y el resultado de las funciones puras del dominio. Nunca los detalles internos de cómo se parsea o se calcula.
- **Punto principal de prueba: `ejecutar`**, con una carpeta temporal en `CUENTAS_DIR`. Toma como modelo los tests actuales de `gasto anotar`. Cubre:
  - anotar por porcentajes y por proporciones, con el mensaje de confirmación exacto;
  - el `reparto` guardado en el fichero, y que un gasto a partes iguales no lo guarda;
  - nombres escritos con otras mayúsculas o tildes;
  - el pagador fuera de la lista y el caso de un solo participante;
  - que no se puedan combinar las opciones de reparto;
  - cada mensaje de error con su texto exacto y código 1, comprobando que el fichero no cambia;
  - un fichero antiguo sin `reparto`, que se lee como reparto a partes iguales al anotar un gasto nuevo;
  - ficheros con un `reparto` inconsistente, que se leen como ilegibles con su motivo;
  - la ayuda actualizada.
- **Punto secundario de prueba: la función pura de reparto del dominio**. Toma como modelo los tests actuales del reparto a partes iguales. Es solo para las reglas numéricas, que la convención del repo prueba en funciones puras:
  - 10,00 € con Ana=1, Bea=1, Carlos=1 → Ana 3,34 €, Bea 3,33 €, Carlos 3,33 € (igual que la regla 4).
  - 10,00 € con Ana=2, Bea=1 → Ana 6,67 €, Bea 3,33 €.
  - 1,00 € con Ana=1, Bea=2 → Ana 0,33 €, Bea 0,67 €.
  - 10,00 € con Ana=50, Bea=30, Carlos=20 → 5,00 €, 3,00 € y 2,00 €.
  - 0,10 € con Ana=33, Bea=33, Carlos=34 → 0,03 €, 0,03 € y 0,04 € (desempate alfabético).
  - Las partes suman siempre el importe, y nadie se aleja más de un céntimo de su parte exacta.
- No se crean puntos de prueba nuevos.

## Fuera de alcance

- Porcentajes con decimales.
- Mostrar los porcentajes o las proporciones en el mensaje de confirmación o en otros listados.
- Editar el reparto de un gasto ya anotado: como hasta ahora, se borra y se anota de nuevo.
- Mezclar formas de reparto en un mismo gasto, por ejemplo unos por porcentaje y el resto a partes iguales.
- Guardar las partes calculadas o versionar la regla de redondeo (ver las consecuencias en el ADR 0001).

## Notas

- Como las partes se recalculan en cada lectura, la regla del mayor resto fija los saldos de todos los gastos anotados. Cambiarla más adelante exige guardar las partes o versionar el reparto (ADR 0001).
- La opción se llama `--partes` porque es la que pidió el usuario y suena natural en la CLI. En el resto del sistema, «parte» es solo el importe y los números del reparto son proporciones.
