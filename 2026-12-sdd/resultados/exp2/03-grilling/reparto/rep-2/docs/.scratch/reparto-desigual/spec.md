Status: ready-for-agent

# Reparto desigual de gastos

## Problem Statement

Hoy un gasto solo se puede repartir a partes iguales, entre todos los miembros del grupo o entre una lista de participantes. En la vida real muchos gastos no se reparten así. Una habitación más grande paga más alquiler. Alguien que solo come la mitad paga menos. Una compra se divide 50/30/20 según lo acordado. Para anotar esos gastos, los miembros tienen que hacer la cuenta aparte y no tienen forma de dejarla registrada en el grupo, así que los saldos y la liquidación no reflejan lo que acordaron.

## Solution

`gasto anotar` acepta dos formas nuevas de reparto, además de la de partes iguales:

- `--porcentajes Ana=50,Bea=30,Carlos=20`: cada participante paga su porcentaje del importe.
- `--partes Ana=2,Bea=1`: cada participante paga en proporción a su peso. En el ejemplo, Ana paga el doble que Bea.

Los participantes son los que aparecen en la lista. Los céntimos que no se pueden repartir exactos van de uno en uno a quien más perdió al redondear y, si hay empate, por orden alfabético. El mensaje de confirmación muestra las partes igual que con el reparto a partes iguales. El reparto se guarda en el gasto, así que los saldos y la liquidación lo tienen en cuenta.

En el dominio, el número de `--partes` se llama **Peso**. La palabra *Parte* queda para lo que le toca pagar a cada participante, en euros (ver `GLOSSARY.md`). Un porcentaje es un peso cuyos valores suman 100.

## User Stories

1. Como miembro de un grupo, quiero anotar un gasto por porcentajes, para que cada participante pague el porcentaje que acordamos.
2. Como miembro de un grupo, quiero anotar un gasto por partes, para decir que alguien paga el doble o el triple que otro sin calcular porcentajes.
3. Como miembro, quiero repartir en tercios exactos con `--partes Ana=1,Bea=1,Carlos=1`, para no tener que escribir porcentajes con decimales.
4. Como miembro, quiero que los participantes sean los que escribo en la lista, para no tener que repetirlos en `--participantes`.
5. Como miembro, quiero que quien no aparece en la lista no participe en el gasto, para que su saldo no cambie.
6. Como miembro, quiero que el pagador pueda no estar en la lista, para anotar que alguien invita a los demás en proporciones distintas.
7. Como miembro, quiero escribir los nombres sin preocuparme de las mayúsculas ni de las tildes, igual que en `--participantes`, para que "ana" y "Ana" sean la misma persona.
8. Como miembro, quiero poder poner espacios alrededor de los nombres y de los números (`"Ana = 50, Bea=50"`), para que la orden no falle por un espacio.
9. Como miembro, quiero que la confirmación muestre la parte en euros de cada participante, por orden alfabético y con el mismo formato que el reparto a partes iguales, para comprobar que el reparto es el que quería.
10. Como miembro, quiero que las partes sumen siempre exactamente el importe del gasto, para que no aparezcan ni desaparezcan céntimos.
11. Como miembro, quiero que los céntimos que sobran vayan a quien más perdió al redondear, para que el reparto se acerque lo más posible a la proporción que acordamos. Por ejemplo, 1,00 € con Ana=1 y Bea=2 son 0,33 € para Ana y 0,67 € para Bea.
12. Como miembro, quiero que los empates al repartir céntimos se resuelvan por orden alfabético, para que el resultado sea siempre el mismo.
13. Como miembro, quiero que el reparto a partes iguales siga dando exactamente lo mismo que antes, para que los gastos anotados no cambien.
14. Como miembro, quiero un error claro si combino `--participantes`, `--porcentajes` o `--partes` en la misma orden, para no tener dudas de qué reparto se aplica.
15. Como miembro, quiero un error si los porcentajes no suman 100, con lo que suman, para corregirlos enseguida: "Los porcentajes suman 90 % y tienen que sumar 100 %."
16. Como miembro, quiero un error si escribo un porcentaje o una parte con decimales, como 33,5, para saber que solo se admiten enteros.
17. Como miembro, quiero un error si pongo un 0 a alguien, que me diga que lo quite de la lista, para que solo participen los que pagan algo.
18. Como miembro, quiero un error si un nombre de la lista no es miembro del grupo, con el mismo mensaje que da `--participantes`.
19. Como miembro, quiero un error si un nombre aparece dos veces en la lista, aunque cambien las mayúsculas o las tildes, con el mismo mensaje que da `--participantes`.
20. Como miembro, quiero un error si un elemento de la lista no tiene la forma `Nombre=valor`, o tiene el nombre o el valor vacíos, para encontrar la errata.
21. Como miembro, quiero un error si los pesos son tan grandes que las cuentas dejarían de ser exactas, que me sugiera usar números más pequeños con la misma proporción.
22. Como miembro, quiero que todos los errores de reparto terminen con código 1 y no anoten nada, para que el grupo quede como estaba.
23. Como miembro, quiero que los errores de uso de la orden vayan seguidos de la línea `Uso:`, como los demás errores de uso.
24. Como miembro, quiero que `ayuda` explique las tres formas de repartir, para descubrir `--porcentajes` y `--partes` sin leer el código.
25. Como miembro, quiero poder repartir con un solo participante (`--porcentajes Ana=100` o `--partes Ana=3`), y que se lleve todo el importe.
26. Como miembro, quiero que un participante pueda quedar con 0,00 € si el importe es muy pequeño, igual que ya pasa a partes iguales, sin que la orden falle.
27. Como miembro con un grupo creado antes de esta funcionalidad, quiero que sus gastos se sigan leyendo como gastos a partes iguales, para no perder nada.
28. Como miembro, quiero que, si el reparto guardado en el fichero no es coherente, el grupo se dé por ilegible con un motivo claro en lugar de calcular partes equivocadas.
29. Como miembro, quiero que se guarde si el reparto fue por porcentajes o por partes, con los valores escritos, para que una futura orden pueda mostrarlo tal cual.

## Implementation Decisions

- **Dominio: reparto general.** La función pura que reparte a partes iguales se generaliza en una función que reparte un importe en céntimos entre participantes con pesos enteros positivos. A cada participante le toca `floor(importe × peso / suma de pesos)`. Los céntimos sobrantes van de uno en uno por resto mayor y, si empatan, por orden alfabético sin mayúsculas ni tildes. Devuelve las partes en orden alfabético. El reparto a partes iguales es el caso de pesos iguales y tiene que dar exactamente lo mismo que hoy. Las cuentas se hacen con enteros: los restos se comparan como enteros (`importe × peso mod suma`), nunca con decimales.
- **Dominio: anotación.** Los datos del gasto aceptan un reparto opcional: tipo (`porcentajes` o `partes`) y una lista de pares nombre–valor tal como se escribieron. `anotarGasto` valida en este orden: nombres resueltos a los miembros del grupo, sin repetidos; valores enteros mayores que cero; y, con porcentajes, que sumen 100. Los participantes del gasto son los de la lista, en el orden escrito. Si `importe × suma de pesos` no es un entero seguro, falla con "Las partes son demasiado grandes. Usa números más pequeños con la misma proporción."
- **Excluyentes.** Solo se puede usar una de `--participantes`, `--porcentajes` y `--partes`. Si vienen varias, error de uso: "Usa solo una de --participantes, --porcentajes o --partes." Sin ninguna, se reparte a partes iguales entre todos los miembros (regla 6).
- **Lectura de la lista.** El valor de la opción se separa por comas y cada elemento por el primer `=`. Se quitan los espacios de alrededor. Un valor admite solo dígitos (`050` vale 50). Los nombres se resuelven como en `--participantes`. Un elemento formado solo por dígitos justo después de `Nombre=dígitos` se toma como la parte decimal de ese valor (`Ana=33,5` es 33,5), para que el error diga que no se admiten decimales.
- **Mensajes de error**, todos con código 1:
  - `"Ana" no tiene el formato Nombre=valor en --porcentajes.` (o `en --partes`), para un elemento sin `=` o con el nombre o el valor vacíos.
  - `El porcentaje de Ana tiene que ser un número entero, sin decimales: "33,5".` Con `--partes` dice "La parte de Ana".
  - `El porcentaje de Ana tiene que ser mayor que cero. Si no participa, quítalo de la lista.` Con `--partes` dice "La parte de Ana".
  - `Los porcentajes suman 90 % y tienen que sumar 100 %.`
  - Un nombre que no es miembro o repetido da los mismos mensajes que `--participantes`.
- **Confirmación.** El mismo texto que hoy: `Gasto N anotado en "<grupo>": "<concepto>", <importe>, pagado por <pagador>. Partes: <Nombre importe>, ...`, con las partes del reparto general en orden alfabético. No muestra ni porcentajes ni pesos.
- **Ayuda.** La descripción de la orden pasa a ser "anota un gasto y lo reparte entre sus participantes". El uso pasa a ser: `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`.
- **Esquema del fichero.** Cada gasto conserva `participantes` y gana un campo opcional `reparto`:

  ```json
  { "tipo": "porcentajes", "pesos": { "Ana": 50, "Bea": 30, "Carlos": 20 } }
  ```

  `tipo` es `"porcentajes"` o `"partes"`. Un gasto a partes iguales no lleva `reparto`, y un gasto sin `reparto` (todos los ficheros anteriores) se reparte a partes iguales entre sus `participantes`. Las partes en céntimos siguen sin guardarse: se recalculan.
- **Validación al leer.** El almacén da el grupo por `ilegible` si `reparto` no es un objeto con un `tipo` válido, si los nombres de `pesos` no coinciden exactamente con `participantes`, si algún peso no es un entero mayor que cero si, con `porcentajes`, no suman 100, o si `importe × suma de pesos` no es un entero seguro. Cada caso da su propio motivo.
- **Documentación.** `GLOSSARY.md` (Reparto, Peso) y `docs/domain-model.md` (regla 4 reescrita, reglas 14 y 15, escenarios y casos límite) ya están actualizados. Al implementar, `ARCHITECTURE.md` tiene que describir el campo `reparto` y la función de reparto general en lugar de `repartirIgual`.

## Testing Decisions

- Un buen test comprueba lo que ve el usuario (salida, código y contenido del fichero) o el resultado de una función pura. No comprueba cómo está hecho por dentro.
- **Punto principal: `ejecutar`**, con una carpeta temporal en `CUENTAS_DIR`, como en los tests actuales de `gasto anotar`. Cubre:
  - anotar por porcentajes (10,00 € al 50/30/20: 5,00 €, 3,00 € y 2,00 €) y por partes (1,00 € con Ana=1 y Bea=2: 0,33 € y 0,67 €), con el mensaje y el JSON guardado;
  - cada mensaje de error, con código 1, y que el fichero no cambia;
  - las opciones combinadas;
  - la ayuda;
  - un fichero antiguo sin `reparto`, que sigue funcionando;
  - un `reparto` incoherente en el fichero, que se lee como ilegible.
- **Punto secundario: la función pura de reparto**, como en los tests actuales de `repartirIgual`. Cubre:
  - los ejemplos de la regla 4;
  - el resto mayor frente al orden alfabético;
  - los empates;
  - pesos iguales, que dan lo mismo que el reparto a partes iguales de antes;
  - una propiedad comprobada en un barrido de importes y pesos: las partes suman el importe y nadie recibe más de un céntimo de más sobre su parte exacta.
- No hay que crear ningún punto de prueba nuevo.

## Out of Scope

- Repartir por importes fijos (Ana paga 12,00 € y el resto a partes iguales).
- Porcentajes o pesos con decimales.
- Mostrar o editar el reparto de un gasto ya anotado: no existe una orden "gasto ver" ni "gasto editar".
- Mostrar los porcentajes o pesos en el mensaje de confirmación.
- Cambios en los pagos, los saldos o la liquidación. Usan las partes de cada gasto y no necesitan saber cómo se calcularon.

## Further Notes

- El nombre de la opción `--partes` lo fija el encargo. En el resto del código y los documentos, el concepto se llama Peso, para no confundirlo con *Parte*.
- Con pesos iguales, todos los restos empatan, y por eso la regla nueva coincide con la regla 4 anterior. Los tests actuales del reparto a partes iguales tienen que seguir pasando sin cambios.
