Status: resolved

# Orden `saldos`

## Problem Statement

Los miembros de un grupo anotan gastos con `gasto anotar`, pero la CLI no les dice cómo van las cuentas. Para saber a quién le deben y quién debe, tienen que sumar a mano lo que ha pagado cada uno y restarle sus partes, gasto por gasto. Es lento, se equivocan con los céntimos sobrantes y nadie se fía del resultado.

## Solution

Una orden nueva, `pnpm cuentas saldos "<grupo>"`, que muestra el saldo de cada miembro del grupo. Primero sale una cabecera con el nombre del grupo y después una línea por miembro con su nombre y su saldo con signo. Las líneas van de mayor a menor saldo: primero a quien más le deben y al final quien más debe.

```
Saldos de "Piso Lavapiés":
Ana     +6,66 €
Bea     -3,33 €
Carlos  -3,33 €
```

## User Stories

1. Como miembro de un grupo, quiero ver el saldo de cada miembro con una sola orden, para saber cómo van las cuentas sin calcular nada a mano.
2. Como miembro, quiero que cada miembro salga en su propia línea, para leer de un vistazo el saldo de cada uno.
3. Como miembro, quiero que salgan todos los miembros del grupo, también los que no han participado en ningún gasto, para que no falte nadie.
4. Como miembro, quiero que un saldo positivo lleve `+` delante, para saber que a ese miembro le deben.
5. Como miembro, quiero que un saldo negativo lleve `-` delante, para saber que ese miembro debe.
6. Como miembro, quiero que un saldo de cero salga como `0,00 €` sin signo, para ver que ese miembro está al día.
7. Como miembro, quiero los importes en euros con coma decimal y dos decimales, como en el resto de la CLI, para leerlos igual que en `gasto anotar`.
8. Como miembro, quiero que los nombres y los importes salgan en columnas alineadas, para comparar saldos con facilidad.
9. Como miembro, quiero que los nombres salgan como se escribieron al crear el grupo, para reconocerlos aunque haya escrito el grupo con otras mayúsculas o sin tildes.
10. Como miembro, quiero que el primero de la lista sea a quien más le deben, para saber enseguida quién tiene que recibir dinero.
11. Como miembro, quiero que el último de la lista sea quien más debe, para saber enseguida quién tiene que poner dinero.
12. Como miembro, quiero que dos saldos iguales salgan por orden alfabético, sin distinguir mayúsculas ni tildes, para que la lista salga siempre igual.
13. Como miembro, quiero una cabecera con el nombre del grupo, para confirmar que estoy viendo el grupo que quería.
14. Como miembro, quiero escribir el nombre del grupo sin respetar mayúsculas, tildes ni espacios de sobra, como en las otras órdenes, para no tener que recordar cómo se escribió exactamente.
15. Como miembro de un grupo sin gastos, quiero ver a todos con `0,00 €`, para saber que todavía no hay nada que repartir.
16. Como miembro, quiero que cada parte se calcule con la regla de los céntimos sobrantes, para que el saldo cuadre con las partes que mostró `gasto anotar`.
17. Como miembro, quiero que los saldos del grupo sumen siempre cero, para fiarme de que no se pierde ni se inventa un céntimo.
18. Como pagador que invitó sin participar, quiero que todo el importe cuente a mi favor, para que mi saldo refleje que pagué por los demás.
19. Como miembro que no participó en un gasto, quiero que ese gasto no cambie mi saldo, para no pagar lo que no consumí.
20. Como pagador de un gasto en el que solo participo yo, quiero que mi saldo no cambie, porque ese gasto no afecta a nadie más.
21. Como miembro que olvida el nombre del grupo, quiero un mensaje claro y el uso de la orden, para saber cómo escribirla.
22. Como miembro que escribe el nombre del grupo con espacios sin comillas, quiero que se me diga qué argumento sobra y que use comillas, para corregirlo enseguida.
23. Como miembro que pasa una opción que la orden no conoce, quiero un error con el uso de la orden, para no creer que la opción ha hecho algo.
24. Como miembro que escribe mal el nombre del grupo, quiero un mensaje que diga que ese grupo no existe, para darme cuenta del error.
25. Como miembro cuyo fichero de datos está dañado, quiero un mensaje que diga que el grupo no se puede leer y por qué, en lugar de un fallo sin explicación.
26. Como miembro, quiero que la orden acabe con código de salida distinto de cero cuando hay un error, para poder usarla en scripts.
27. Como miembro, quiero ver la orden `saldos` en `pnpm cuentas ayuda`, con su uso y una descripción, para descubrir que existe.
28. Como miembro, quiero que consultar los saldos no cambie los datos del grupo, para consultarlos tantas veces como quiera sin riesgo.
29. Como miembro, quiero que la orden funcione con grupos creados antes de que existieran los gastos, para no perder grupos antiguos.

## Implementation Decisions

- **Qué entra en el saldo.** Por ahora, solo los gastos: lo que cada miembro ha pagado en gastos menos sus partes. Es la regla 8 sin la parte de los pagos, que todavía no se pueden registrar. El cálculo queda preparado para sumar los pagos cuando existan, sin cambiar la orden ni su salida.
- **Regla nueva del dominio (regla 14 de `docs/domain-model.md`).** Los saldos se muestran de mayor a menor. Si dos son iguales, van por el orden alfabético de la regla 13. La regla 3 impide nombres repetidos, así que nunca queda un empate sin deshacer.
- **Módulo de dominio nuevo: saldo.** Una función pura que recibe un grupo con sus gastos y devuelve una entrada por miembro (el nombre del miembro y su saldo en céntimos enteros), ya ordenada según la regla 14. Reutiliza el reparto a partes iguales y la comparación de nombres del módulo de gastos. No importa módulos de Node ni de otras capas.
- **Orden nueva de la CLI: `saldos`.** Es una sola palabra, recibe un argumento posicional (el nombre del grupo) y no acepta opciones: la lectura de argumentos común rechaza cualquier opción. Lee el grupo con el almacén, llama al cálculo de saldos y da formato a la salida. No escribe nada.
- **Tabla de órdenes.** Se añade una fila con el uso `saldos "<grupo>"` y la descripción "muestra el saldo de cada miembro". La ayuda sale de esa tabla.
- **Formato de la salida.**
  - Una cabecera `Saldos de "<nombre del grupo tal como se guardó>":`.
  - Después, una línea por miembro: el nombre tal como se guardó, rellenado con espacios hasta el nombre más largo, dos espacios y el importe alineado a la derecha.
  - El importe usa el formato de importes que ya existe, con `+` delante de los positivos, `-` delante de los negativos y sin signo para el cero.
  - No hay coletillas como "(le deben)" o "(debe)", ni mensaje especial para un grupo sin gastos.
- **Errores** (código de salida 1, sin lanzar excepciones):
  - falta el grupo: `Falta el nombre del grupo.` y debajo `Uso: pnpm cuentas saldos "<grupo>"`;
  - sobra un argumento: `Sobra el argumento "X". Si el nombre del grupo tiene espacios, escríbelo entre comillas.` y el uso;
  - opción desconocida: el mensaje de la lectura de argumentos común y el uso;
  - el grupo no existe: `No existe un grupo con el nombre "<nombre normalizado>".`;
  - el fichero no se puede leer: `El grupo "<nombre normalizado>" no se puede leer: <motivo>.`, igual que en `gasto anotar`.
- **Datos.** El formato de los ficheros no cambia. Un grupo sin gastos guardados se lee con la lista de gastos vacía, como ya hace el almacén.

## Testing Decisions

- Un buen test comprueba solo lo que se ve desde fuera: la salida y el código de salida de la orden, o lo que devuelve la función pura. No depende de cómo se calcula ni de funciones auxiliares internas.
- **Primer punto de prueba: la CLI a través de `ejecutar`**, con `CUENTAS_DIR` en una carpeta temporal. El grupo y sus gastos se preparan con las propias órdenes `grupo crear` y `gasto anotar`. Se comprueba:
  - la salida exacta con cabecera, alineación, signos y orden;
  - el grupo sin gastos;
  - el nombre del grupo escrito con otras mayúsculas o sin tildes;
  - cada uno de los errores, con su código de salida;
  - la línea nueva en la ayuda;
  - que el fichero del grupo no cambia después de consultar.

  Prior art: los tests de `gasto anotar` y `grupo crear`.
- **Segundo punto de prueba: la función pura de saldos.** Prueba las reglas del dominio sin pasar por el formato de la salida, como pide `AGENTS.md`. Cubre:
  - la cena de 10,00 € que paga Ana entre Ana, Bea y Carlos: +666, -333 y -333;
  - el taxi que paga Bea solo entre Bea y Carlos: el saldo de Ana no cambia;
  - el pagador que no participa;
  - el gasto de un solo participante que es el propio pagador;
  - el grupo sin gastos, con todos los saldos a cero;
  - que los saldos suman cero (regla 9) en un caso con céntimos sobrantes;
  - el orden de la regla 14, con un empate que solo se deshace sin mayúsculas ni tildes.

  Prior art: los tests del módulo de gastos.
- No se prueban por separado el almacén ni el formato de las líneas: ya los cubre el test a través de `ejecutar`.

## Out of Scope

- Registrar pagos y que cuenten en el saldo. El cálculo los incorporará cuando exista esa funcionalidad.
- Borrar gastos y dejar de contarlos en el saldo: aún no existe la forma de borrarlos.
- La liquidación (los pagos propuestos para dejar los saldos a cero).
- Ver el saldo de un solo miembro, filtrar, cambiar el orden o elegir otro formato de salida (JSON, CSV).
- Explicar en palabras quién debe a quién: el glosario rechaza el término "deuda" y solo existe el saldo de cada miembro frente al grupo.

## Further Notes

- La regla 14 ya está añadida en `docs/domain-model.md`. El glosario no cambia: "Saldo" ya estaba bien definido.
- No hace falta ningún ADR: ninguna decisión es difícil de deshacer.
