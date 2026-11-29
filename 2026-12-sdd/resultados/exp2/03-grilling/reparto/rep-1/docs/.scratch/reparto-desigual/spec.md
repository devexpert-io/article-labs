Status: resolved

# Reparto desigual de un gasto

## Problem Statement

Hoy un gasto solo se puede repartir a partes iguales entre sus participantes. En la vida real muchos gastos no se reparten así: una habitación de hotel más grande para una pareja, una compra en la que alguien se lleva el doble, un alquiler que se paga según el tamaño de cada cuarto. Los miembros tienen que hacer la cuenta aparte o anotar varios gastos para aproximarse, y los saldos dejan de reflejar lo que acordaron.

## Solution

`gasto anotar` acepta dos formas nuevas de reparto, además del reparto a partes iguales:

- `--porcentajes Ana=50,Bea=30,Carlos=20`: reparto por porcentajes. Cada participante tiene un porcentaje entero y entre todos suman 100 %.
- `--partes Ana=2,Bea=1`: reparto por partes. Cada participante tiene una proporción entera, y a Ana le toca el doble que a Bea.

Los participantes son exactamente los que aparecen en la lista. El mensaje de confirmación es el mismo que con el reparto a partes iguales: las partes de cada participante en euros, por orden alfabético. Cada gasto guarda su reparto, así que los saldos siguen respetándolo cada vez que se recalculan. Los gastos anotados antes de este cambio siguen contando como reparto a partes iguales.

## User Stories

1. Como miembro de un grupo, quiero anotar un gasto por porcentajes, para que a cada participante le toque lo que hemos acordado.
2. Como miembro, quiero anotar un gasto por partes, para decir "a Ana le toca el doble que a Bea" sin calcular porcentajes.
3. Como miembro, quiero que los participantes de un reparto por porcentajes o por partes sean los que escribo en la lista, para no tener que repetirlos en `--participantes`.
4. Como miembro, quiero que el mensaje de confirmación muestre la parte de cada participante en euros, igual que con el reparto a partes iguales, para comprobar de un vistazo que el reparto es el que quería.
5. Como miembro, quiero que las partes sumen siempre exactamente el importe del gasto, para que los saldos del grupo sigan sumando cero.
6. Como miembro, quiero que los céntimos que sobran vayan a quien más cerca está de merecerlos (el mayor resto), para que el reparto se parezca lo más posible a la proporción pedida.
7. Como miembro, quiero que, si dos participantes empatan en el resto, el céntimo vaya por orden alfabético, para que el resultado sea siempre el mismo.
8. Como miembro, quiero que nadie reciba más de un céntimo de más por el redondeo, para que el redondeo no se note.
9. Como miembro, quiero que 1,00 € por partes con Ana=1 y Bea=2 dé 0,33 € para Ana y 0,67 € para Bea, para que el reparto respete la proporción.
10. Como miembro, quiero que un error me diga que los porcentajes no suman 100 % y cuánto suman, para corregirlo sin hacer cuentas.
11. Como miembro, quiero que se rechace un porcentaje o una proporción de 0, negativo o con decimales, para no anotar un reparto que no tiene sentido.
12. Como miembro, quiero que el error diga en qué opción y en qué participante está el valor mal escrito, para encontrarlo enseguida.
13. Como miembro, quiero que un elemento de la lista sin `=`, sin nombre o sin número sea un error claro, para darme cuenta si me he equivocado al escribir.
14. Como miembro, quiero que un nombre que no es miembro del grupo sea un error, igual que en `--participantes`, para no repartir con alguien que no está.
15. Como miembro, quiero poder escribir los nombres sin respetar mayúsculas ni tildes ("ana", "angel"), para escribir rápido, y que se guarden tal como están en el grupo.
16. Como miembro, quiero que un participante repetido en la lista sea un error, para no darle dos porcentajes o dos proporciones por descuido.
17. Como miembro, quiero que combinar `--participantes`, `--porcentajes` y `--partes` sea un error de uso, para que no haya duda de qué reparto se aplica.
18. Como miembro, quiero que el pagador pueda no estar en la lista, para anotar que invita a otros pero con un reparto desigual entre ellos.
19. Como miembro, quiero poder usar una lista con un solo participante (Ana=100 o Ana=3), para que ese participante se lleve todo el importe, como con `--participantes Ana`.
20. Como miembro, quiero que los espacios alrededor de los nombres y los números no importen (`Ana = 2, Bea = 1`), para no tener que ser exacto al escribir.
21. Como miembro con un nombre que contiene `=`, quiero que el número se separe por el último `=`, para poder repartir también con ese miembro.
22. Como miembro, quiero que los importes y las proporciones grandes no den resultados incorrectos, para fiarme del cálculo con cualquier dato válido.
23. Como miembro, quiero que el reparto quede guardado en el gasto, para que los saldos que se calculen más adelante lo respeten.
24. Como miembro de un grupo con gastos anotados antes de este cambio, quiero que esos gastos sigan contando como reparto a partes iguales, para no perder ni rehacer nada.
25. Como miembro, quiero que los gastos a partes iguales se anoten igual que hasta ahora, para que nada cambie si no uso las opciones nuevas.
26. Como miembro, quiero que la ayuda de la CLI explique las tres formas de reparto, para descubrirlas sin leer la documentación.
27. Como miembro, quiero que un error de reparto no guarde nada, para que el grupo quede como estaba.
28. Como miembro, quiero que un fichero de grupo con un reparto mal escrito a mano se lea como ilegible con un motivo claro, para saber qué arreglar.

## Implementation Decisions

**Vocabulario** (ver `GLOSSARY.md`): **Reparto** es la forma de dividir el gasto (a partes iguales, por porcentajes o por partes). **Porcentaje** y **Proporción** son los números de cada participante. **Parte** es siempre el importe en euros que le toca a cada participante. Aunque la opción se llame `--partes`, en código y documentos el número de cada participante se llama "proporción".

**Regla de cálculo** (reglas 4, 5, 14 y 15 de `docs/domain-model.md`; ADR 0001):
- Cada participante tiene un peso: 1 en el reparto a partes iguales, su porcentaje o su proporción.
- A cada uno le toca, redondeado hacia abajo al céntimo, importe × peso / suma de pesos.
- Los céntimos sobrantes van de uno en uno a los participantes con mayor resto en esa división y, si empatan, por orden alfabético, sin distinguir mayúsculas ni tildes.
- Con pesos iguales sale exactamente lo mismo que con la regla actual.
- El cálculo usa aritmética entera exacta (BigInt o equivalente) para que el producto importe × peso no pierda precisión. Nunca se usan decimales.

**Dominio:**
- El reparto a partes iguales actual se generaliza a una función pura que recibe el importe en céntimos y los participantes con su peso, y devuelve las partes por orden alfabético. El reparto a partes iguales es el caso de pesos 1, y los usos actuales de `repartirIgual` pasan por esa función o por un envoltorio fino.
- Los datos que recibe la anotación de un gasto admiten un reparto opcional: el tipo (porcentajes o partes) y la lista de pares nombre-número tal como se escribieron, en texto. El dominio valida esos pares, resuelve los nombres con la búsqueda de miembros de siempre y fija los participantes en el orden de la lista. Leer la opción de la CLI y separarla en pares es trabajo de la orden; validar es trabajo del dominio.
- El gasto lleva un campo opcional `reparto`, con `tipo` (`"porcentajes"` o `"partes"`) y `valores` (cada participante, con el nombre guardado en el grupo, y su número entero). Si falta, el reparto es a partes iguales. Los gastos nuevos a partes iguales tampoco lo llevan, así que su forma guardada no cambia.
- Hay una única función que da las partes de un gasto a partir del gasto guardado (con o sin `reparto`). La usan el mensaje de confirmación y, más adelante, los saldos.

**Orden de validación y mensajes** (todos con código 1, sin guardar nada):
1. Uso: si vienen dos o más de `--participantes`, `--porcentajes` y `--partes`, es un error de uso con la línea de uso al final: `Indica solo una de las opciones --participantes, --porcentajes y --partes.`
2. Antes que el reparto se validan el concepto, el importe y el pagador, igual que ahora.
3. Cada elemento de la lista, en orden. Se separa por el último `=` y se quitan los espacios de alrededor.
   - Sin `=`: `En --partes, "Ana" tiene que tener la forma Nombre=número.`
   - Nombre vacío: `Hay un nombre vacío en --partes.`
   - Valor vacío, que no sea un entero formado solo por dígitos, o igual a 0: `En --partes, el valor de Ana tiene que ser un número entero mayor que 0.`
   - Para `--porcentajes`, los mismos mensajes cambiando el nombre de la opción.
4. Nombres: un nombre que no es miembro da el mensaje de siempre, `"X" no es miembro del grupo "G".` Un nombre repetido (comparado con la clave de nombre) da `Ana aparece más de una vez en --partes.`
5. Solo en porcentajes, la suma: `Los porcentajes suman 90 % y tienen que sumar 100 %.`

**Almacén:**
- La lectura de un grupo valida el `reparto` de cada gasto cuando aparece: tipo conocido, `valores` con exactamente los mismos nombres que `participantes`, enteros mayores que 0 y, en porcentajes, suma de 100. Si algo falla, el grupo es `ilegible` con el motivo.
- Los ficheros sin `reparto` en sus gastos se siguen leyendo como antes.

**CLI:**
- `gasto anotar` admite las opciones `porcentajes` y `partes`.
- La orden separa la lista por comas. Un trozo hecho solo de dígitos detrás de un elemento se toma como la parte decimal de ese elemento, no como un elemento aparte: así `Ana=33,5` da `En --partes, el valor de Ana tiene que ser un número entero mayor que 0.` y no un error de formato sobre `5`.
- Un valor formado solo por dígitos que no cabe en un entero seguro (`Number.MAX_SAFE_INTEGER`) se rechaza con el mismo mensaje de valor, para que el número guardado no pierda precisión.
- El uso muestra las tres opciones como alternativas: `[--participantes Ana,Bea | --porcentajes Ana=50,Bea=50 | --partes Ana=2,Bea=1]`.
- La descripción de la tabla de órdenes pasa a ser "anota un gasto repartido a partes iguales, por porcentajes o por partes".
- El mensaje de confirmación no cambia de formato: `Gasto N anotado en "G": "C", I, pagado por P. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`

## Testing Decisions

- Un buen test comprueba el comportamiento visible (la salida y el código de `ejecutar`, el contenido del fichero del grupo o el resultado de una función pura del dominio) y no cómo está hecho por dentro.
- **Punto principal: `ejecutar` con una carpeta temporal en `CUENTAS_DIR`**, siguiendo los tests actuales de `gasto anotar`. Cubre:
  - el reparto por porcentajes y por partes, con su mensaje de confirmación exacto, incluido el ejemplo de 1,00 € con Ana=1 y Bea=2;
  - el pagador fuera de la lista y la lista de un solo participante;
  - los nombres sin mayúsculas ni tildes y los espacios;
  - cada mensaje de error del orden de validación, con código 1 y el fichero sin cambios;
  - el error por combinar opciones;
  - el `reparto` guardado en el fichero;
  - que un gasto a partes iguales se siga guardando sin `reparto`;
  - un fichero antiguo sin `reparto`, que se lee bien y admite gastos nuevos;
  - un fichero con un `reparto` inválido, que se lee como ilegible;
  - la ayuda, con las opciones nuevas.
- **Punto secundario: la función pura de reparto del dominio**, siguiendo los tests actuales de `repartirIgual`. Cubre las propiedades del cálculo:
  - las partes suman el importe;
  - nadie recibe más de un céntimo por encima de su cuota exacta;
  - los sobrantes van al mayor resto y, si hay empate, por orden alfabético;
  - con pesos iguales da lo mismo que la regla anterior (los tests actuales de `repartirIgual` siguen pasando);
  - con importes y pesos grandes el resultado es exacto.
- Los escenarios de los tests actuales de `gasto anotar` y del reparto tienen que seguir pasando sin cambios.
- Se cierra con `pnpm typecheck` y `pnpm test`.

## Out of Scope

- Porcentajes con decimales y proporciones con decimales.
- Repartos por importes exactos (por ejemplo `--importes Ana=12,50,...`).
- Editar el reparto de un gasto ya anotado: como hoy, se borra y se anota de nuevo.
- Mostrar porcentajes o proporciones en el mensaje de confirmación o en otros listados.
- Saldos, liquidación, pagos y borrado de gastos: no cambian aquí, aunque usarán la misma función de partes cuando existan.
- Cambiar el nombre de la opción `--partes`.

## Further Notes

- La decisión del mayor resto y de guardar el reparto en lugar de las partes está en `docs/adr/0001-reparto-por-mayor-resto.md`. Cambiar el método más adelante cambiaría en silencio los saldos de los gastos ya anotados.
- `GLOSSARY.md` y `docs/domain-model.md` ya están actualizados con estos términos y reglas.
