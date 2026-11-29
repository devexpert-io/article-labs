Status: ready-for-agent

# Liquidar: proponer los pagos que dejan las cuentas a cero

## Problema

Los miembros de un grupo anotan sus gastos, pero no tienen forma de saber cómo ponerse al día. Para saber quién tiene que dar dinero a quién y cuánto, hoy tendrían que calcular a mano el saldo de cada miembro y luego buscar una combinación de pagos. Lo normal es que salgan más pagos de los necesarios, o que se equivoquen con los céntimos.

## Solución

Una orden nueva, `liquidar "<grupo>"`, que muestra la liquidación del grupo: la lista con el menor número de pagos propuestos que deja todos los saldos a cero (regla 10 de `docs/domain-model.md`). Cada pago propuesto va en una línea, por ejemplo `Bea paga 3,33 € a Ana`. Si los saldos ya son cero, la orden lo dice. La orden no cambia nada: los pagos propuestos solo contarán cuando se registren como pagos.

## Historias de usuario

1. Como miembro de un grupo, quiero ver qué pagos dejan las cuentas a cero, para no tener que calcularlo a mano.
2. Como miembro de un grupo, quiero que salga el menor número posible de pagos, para que nos pongamos al día con las menos transferencias.
3. Como miembro de un grupo, quiero una línea por pago propuesto con quién paga, cuánto y a quién (`Bea paga 3,33 € a Ana`), para leerla y actuar sin interpretar nada.
4. Como miembro de un grupo, quiero los importes en euros con dos decimales y coma decimal, para leerlos como los demás importes de la CLI.
5. Como miembro de un grupo, quiero los pagos más grandes primero, para ver enseguida lo que más pesa.
6. Como miembro de un grupo, quiero que los pagos del mismo importe salgan en orden alfabético de quien paga, y luego de quien recibe, para que la lista sea fácil de recorrer.
7. Como miembro de un grupo, quiero que la misma situación dé siempre la misma liquidación, para que dos personas que ejecuten la orden vean lo mismo.
8. Como miembro de un grupo, quiero que la liquidación dependa solo de los saldos y no de quién pagó qué gasto a quién, porque el grupo no guarda deudas entre dos miembros, solo el saldo de cada uno.
9. Como miembro de un grupo, quiero que la liquidación cuadre al céntimo con los repartos de los gastos, incluidos los céntimos sobrantes, para que nadie pague ni reciba un céntimo de más.
10. Como miembro de un grupo, quiero que el mensaje sea `Las cuentas están a cero.` cuando no hay nada que pagar, para saber que estamos al día.
11. Como miembro de un grupo recién creado, sin gastos, quiero ver `Las cuentas están a cero.`, para saber que la orden ha funcionado aunque no haya gastos.
12. Como miembro de un grupo, quiero que `liquidar` no cambie los datos del grupo, para poder ejecutarla cuantas veces quiera sin riesgo.
13. Como miembro de un grupo, quiero que los miembros que ya tienen saldo cero no aparezcan en ningún pago propuesto, para no molestar a quien no debe ni le deben.
14. Como miembro de un grupo, quiero escribir el nombre del grupo sin importar mayúsculas, tildes ni espacios de sobra, para no tener que recordar cómo se escribió exactamente.
15. Como miembro de un grupo, quiero que los nombres de los miembros salgan tal como se guardaron, para reconocerlos.
16. Como miembro de un grupo, quiero un error claro si el grupo no existe (`No existe un grupo con el nombre "X".`), igual que en las demás órdenes.
17. Como miembro de un grupo, quiero un error claro si el fichero del grupo no se puede leer, con el motivo, para poder arreglarlo.
18. Como miembro de un grupo, quiero que me avise si olvido el nombre del grupo, y que me enseñe el uso de la orden.
19. Como miembro de un grupo, quiero que me avise si sobra un argumento y me recuerde las comillas, para no equivocarme con nombres de grupo que tienen espacios.
20. Como miembro de un grupo, quiero que me avise si paso una opción que la orden no conoce.
21. Como miembro de un grupo, quiero ver `liquidar` en la ayuda, con su uso y una descripción, para descubrir la orden.
22. Como miembro de un grupo, quiero que un error dé código de salida 1 y que "cuentas a cero" dé código 0, para usar la orden en scripts.
23. Como miembro de un grupo, quiero que, si registramos todos los pagos propuestos (cuando se puedan registrar), los saldos queden a cero y una liquidación nueva salga vacía.
24. Como miembro de un grupo de un viaje con varias personas, quiero que la liquidación aproveche los subgrupos que ya se compensan entre sí, para que no se crucen pagos innecesarios entre ellos.

## Decisiones de implementación

- **Solo propone.** La orden no escribe nada en el almacén.
- **Saldos (reglas 8 y 9).** Un módulo nuevo del dominio calcula, como función pura, el saldo de cada miembro a partir de los gastos del grupo y de una lista de pagos. Usa el reparto a partes iguales que ya existe, con sus céntimos sobrantes. Por ahora no se pueden registrar pagos, así que la orden le pasa una lista vacía. El dominio define un tipo de pago mínimo (quién paga, a quién y el importe en céntimos), pero el almacén no cambia en esta feature.
- **Liquidación (regla 10).** Otro módulo nuevo del dominio, también una función pura. Recibe los saldos y devuelve los pagos propuestos ya ordenados. Trabaja en céntimos enteros.
  - Busca el mínimo de verdad, porque el voraz habitual (el que más debe paga al que más le deben) no siempre lo da. Parte los miembros con saldo distinto de cero en el mayor número posible de subgrupos cuyos saldos suman cero. Para eso prueba combinaciones, por ejemplo con programación dinámica sobre subconjuntos. Un subgrupo de k miembros necesita k − 1 pagos.
  - No tiene límite de tamaño ni un cálculo aproximado de reserva. Este caso límite está documentado en el modelo de dominio.
- **Siempre la misma liquidación (regla 14).**
  - Entre las particiones mínimas, se elige el subgrupo del primer miembro en orden alfabético (regla 13) que sea menor comparando sus miembros uno a uno en ese orden. Luego se repite con los que quedan.
  - Dentro de cada subgrupo, el que más debe paga al que más le deben lo que haga falta para que uno de los dos quede a cero, y se repite. Los empates de saldo se deciden por orden alfabético.
  - En un subgrupo mínimo esto da exactamente k − 1 pagos, porque ningún subconjunto propio del subgrupo suma cero.
- **Orden de los pagos propuestos (regla 15).** De mayor a menor importe. Con el mismo importe, por orden alfabético de quien paga, y luego de quien recibe. El orden alfabético es el de la regla 13.
- **Orden `liquidar`.**
  - Es una palabra, con un argumento posicional (el nombre del grupo) y ninguna opción. Su uso es `liquidar "<grupo>"` y su descripción en la ayuda, "propone los pagos que dejan las cuentas a cero".
  - Se añade como una fila más en la tabla de órdenes de la CLI.
  - La orden solo une las piezas: lee los argumentos, lee el grupo, calcula saldos y liquidación, y redacta las líneas.
- **Salida.**
  - Sin cabecera: una línea por pago propuesto, `<quien paga> paga <importe> a <quien recibe>`. Los nombres van tal como están guardados y el importe, con el formateo de importes que ya existe.
  - Si no hay pagos propuestos, sale exactamente `Las cuentas están a cero.` con código 0.
- **Errores (código 1).**
  - Grupo que no existe: `No existe un grupo con el nombre "X".`, con el nombre normalizado.
  - Grupo ilegible: `El grupo "X" no se puede leer: <motivo>.`
  - Falta el nombre del grupo: `Falta el nombre del grupo.`
  - Argumento que sobra: `Sobra el argumento "Y". Si el nombre del grupo tiene espacios, escríbelo entre comillas.`
  - Opción desconocida: el mensaje que ya da la lectura de argumentos.
  - Los tres errores de uso (falta el grupo, sobra un argumento y opción desconocida) añaden la línea `Uso: pnpm cuentas liquidar "<grupo>"`.
- **Lectura común del grupo.** Un helper de la capa de órdenes lee el grupo y devuelve el grupo, o el resultado de error con los mensajes de "no existe", "ilegible" y error del sistema. `gasto anotar` pasa a usarlo sin cambiar sus mensajes.
- **Documentación.** Las reglas 14 y 15, el escenario "Liquidar la cena" y el caso límite de los grupos grandes ya están en `docs/domain-model.md`. No hay términos nuevos en el glosario: se usan "Liquidación" y "Pago propuesto". No hace falta ADR.

## Decisiones de prueba

- **Qué es un buen test.** Prueba el comportamiento externo (salida, código de salida y ficheros) y no los detalles internos. No se prueba qué algoritmo hay dentro, sino que el resultado tiene el mínimo de pagos y es el que fijan las reglas 14 y 15.
- **Puerta principal: `ejecutar`.**
  - Se prueba con una carpeta temporal en `CUENTAS_DIR`, y los saldos se preparan con `grupo crear` y `gasto anotar`. Es lo que ya hacen los tests de `grupo crear` y `gasto anotar`.
  - **Cena.** Ana paga 10,00 € entre Ana, Bea y Carlos. Sale `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`.
  - **El mínimo frente al voraz.** Con Ana, Bea, Carlos, Dani y Eva, Ana paga 6,00 € entre Bea y Carlos, y Dani paga 5,00 € con participante Eva. Salen 3 pagos (el voraz daría 4): `Eva paga 5,00 € a Dani`, `Bea paga 3,00 € a Ana` y `Carlos paga 3,00 € a Ana`.
  - **Regla 14.** Ana paga 5,00 € con participante Dani y Bea paga 5,00 € con participante Carlos. Sale `Carlos paga 5,00 € a Ana` y `Dani paga 5,00 € a Bea`.
  - **Mismo importe y mismo pagador.** Ana y Bea pagan cada una 5,00 € con participante Carlos. Sale `Carlos paga 5,00 € a Ana` y luego `Carlos paga 5,00 € a Bea`.
  - **Cuentas a cero.** Con un grupo sin gastos, y con gastos que se compensan, sale exactamente `Las cuentas están a cero.` con código 0.
  - **No cambia nada.** El fichero del grupo tiene los mismos bytes antes y después de liquidar.
  - **Nombre del grupo.** Se encuentra aunque se escriba con otras mayúsculas, tildes o espacios.
  - **Errores.** Todos los de arriba, con su código 1 y la línea de uso donde toca.
  - **Ayuda.** La ayuda muestra la orden.
  - **`gasto anotar`.** Sus tests siguen pasando tal cual después de usar el helper común.
- **Segunda puerta: la función de liquidación del dominio.** Se usa solo para lo que `ejecutar` no cubre bien:
  - **Mínimo.** Para muchos conjuntos pequeños de saldos que suman cero, el número de pagos propuestos coincide con el de una búsqueda por fuerza bruta en el test. Además, los pagos dejan todos los saldos a cero.
  - **Saldos a cero.** Si todos los saldos son cero, devuelve una lista vacía.
  - **Liquidar y pagar.** Se calculan los saldos de un grupo, se convierten los pagos propuestos en pagos, se recalculan los saldos con esos pagos y se comprueba que todos quedan a cero y que una liquidación nueva sale vacía. Es el único test que usa la función de saldos con pagos. La función de saldos no tiene tests propios.
- **Precedentes.** Los tests de CLI de `grupo crear` y `gasto anotar` (carpeta temporal y `ejecutar`) y los tests puros de dinero y de gasto en el dominio.

## Fuera de alcance

- Registrar pagos: ni la orden ni el campo de pagos en el fichero del grupo.
- Una orden para ver los saldos.
- Un límite de tamaño o un cálculo aproximado para grupos con muchos miembros con saldo distinto de cero.
- Cualquier cabecera, total o formato alternativo en la salida.

## Notas

- Las cuentas cuadran al céntimo por construcción: los saldos suman cero (regla 9) y cada pago propuesto pone a cero al menos un saldo.
- Cuando exista la feature de pagos, `liquidar` solo tendrá que pasar los pagos del grupo a la función de saldos. El resto no cambia.
