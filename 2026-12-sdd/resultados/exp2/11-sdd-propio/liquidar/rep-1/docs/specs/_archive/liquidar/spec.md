> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 138 tests aprobados en 10 ficheros. Los escenarios de R1 a R10 están cubiertos por tests/saldo.test.ts, tests/liquidacion.test.ts, tests/liquidar.test.ts y tests/cli.test.ts. Prueba a mano con CUENTAS_DIR en una carpeta temporal.

# Liquidar las cuentas de un grupo

## Por qué

Hoy un grupo puede anotar gastos, pero ningún miembro sabe quién tiene que pagar a quién para que las cuentas queden a cero. Hay que hacer las cuentas a mano y, sin método, salen más pagos de los necesarios. La orden `liquidar "<grupo>"` calcula la liquidación (regla 10 de `docs/domain-model.md`), es decir, la lista más corta de pagos propuestos que deja todos los saldos a cero, y la muestra sin cambiar nada.

## Alcance

- Incluye:
  - La orden `liquidar "<grupo>"`, con una línea por pago propuesto: `Bea paga 3,33 € a Ana`.
  - El cálculo del saldo de cada miembro a partir de los gastos del grupo (reglas 8 y 9).
  - La búsqueda del número mínimo exacto de pagos propuestos, probando combinaciones.
  - La fila de la orden en la ayuda.
- No incluye:
  - Registrar pagos. La liquidación solo propone: los pagos cuentan cuando se registren, con una feature posterior.
  - Tener en cuenta pagos registrados. Hoy el grupo no los guarda. Cuando existan, el saldo los sumará según la regla 8.
  - Una orden para ver los saldos.
  - Borrar o editar gastos.
  - Cambiar el formato de los ficheros de datos.

## Requisitos

### R1. Saldo de cada miembro

El sistema DEBE calcular el saldo de cada miembro del grupo como lo que ha pagado en gastos menos la suma de sus partes (regla 8, con las partes de la regla 4). Los saldos de un grupo suman cero (regla 9).

**Escenario:** DADO el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos y una "Cena" de 10,00 € que paga Ana entre los tres / CUANDO se calculan los saldos / ENTONCES Ana tiene +6,66 €, Bea -3,33 € y Carlos -3,33 €, y la suma es 0 céntimos.

**Escenario:** DADO el mismo grupo con un "Taxi" de 20,00 € que paga Bea solo entre Bea y Carlos / CUANDO se calculan los saldos / ENTONCES Ana tiene 0 €, Bea +10,00 € y Carlos -10,00 €.

### R2. Mostrar la liquidación

El sistema DEBE responder a `liquidar "<grupo>"` con código 0 y una línea por pago propuesto con el formato `<quien paga> paga <importe> a <quien recibe>`. El importe se escribe como en el resto de la CLI (`3,33 €`) y los nombres como están guardados en el grupo. No hay cabecera ni otras líneas.

**Escenario:** DADO el grupo "Piso Lavapiés" con una "Cena" de 10,00 € que paga Ana entre Ana, Bea y Carlos / CUANDO ejecuto `liquidar "Piso Lavapiés"` / ENTONCES el código es 0 y la salida es exactamente `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`, en dos líneas.

**Escenario:** DADO el mismo grupo / CUANDO ejecuto `liquidar "piso lavapies"` / ENTONCES la salida es la misma que con `liquidar "Piso Lavapiés"`.

### R3. Número mínimo de pagos propuestos

El sistema DEBE proponer el menor número posible de pagos propuestos que deja todos los saldos a cero (regla 10). Cada pago propuesto va de un miembro con saldo negativo a otro con saldo positivo, por un importe mayor que cero. Si se aplican todos, cada saldo queda exactamente en cero.

**Escenario:** DADO el grupo "Viaje a Oporto" con Ana, Bea, Carlos, Dani y Eva, un "Hotel" de 60,00 € que paga Ana entre Dani y Eva y un "Coche" de 40,00 € que paga Bea solo para Carlos (saldos +60,00, +40,00, -40,00, -30,00 y -30,00) / CUANDO ejecuto `liquidar "Viaje a Oporto"` / ENTONCES la salida tiene exactamente 3 líneas: `Carlos paga 40,00 € a Bea`, `Dani paga 30,00 € a Ana` y `Eva paga 30,00 € a Ana`. Un reparto voraz daría 4.

**Escenario:** DADO unos saldos cualesquiera que suman cero / CUANDO se calcula la liquidación y se suman a cada saldo los pagos propuestos (más a quien paga, menos a quien recibe) / ENTONCES todos los saldos quedan en 0 céntimos.

### R4. Orden de las líneas

El sistema DEBE listar los pagos propuestos de mayor a menor importe. Si dos tienen el mismo importe, van por orden alfabético de quien paga (regla 13). Si también coincide quien paga, van por orden alfabético de quien recibe.

**Escenario:** DADO el grupo "Viaje a Oporto" del escenario de R3 / CUANDO ejecuto `liquidar "Viaje a Oporto"` / ENTONCES la primera línea es la de 40,00 € y después van, en este orden, `Dani paga 30,00 € a Ana` y `Eva paga 30,00 € a Ana`.

**Escenario:** DADO un grupo con los miembros Bea, carlos y Ángel y una "Cena" de 9,00 € que paga Bea entre los tres / CUANDO ejecuto `liquidar` / ENTONCES la salida es `Ángel paga 3,00 € a Bea` y, después, `carlos paga 3,00 € a Bea`.

### R5. Resultado determinista

El sistema DEBE dar siempre la misma liquidación para los mismos saldos, aunque haya varias igual de cortas y aunque cambie el orden en que se anotaron los gastos.

**Escenario:** DADO dos grupos con los mismos miembros y los mismos gastos anotados en orden distinto / CUANDO ejecuto `liquidar` en cada uno / ENTONCES las dos salidas son idénticas, y ejecutarlo otra vez en el mismo grupo da la misma salida.

**Escenario:** DADO los saldos Ana +0,01 €, Bea +0,01 €, Carlos -0,01 € y Dani -0,01 €, que admiten dos liquidaciones de 2 pagos propuestos / CUANDO se calcula la liquidación / ENTONCES es siempre `Carlos paga 0,01 € a Ana` y `Dani paga 0,01 € a Bea`, en ese orden.

### R6. Cuentas a cero

El sistema DEBE responder con código 0 y exactamente `Las cuentas están a cero.` cuando todos los saldos del grupo son cero.

**Escenario:** DADO el grupo "Piso Lavapiés" recién creado, sin gastos / CUANDO ejecuto `liquidar "Piso Lavapiés"` / ENTONCES el código es 0 y la salida es exactamente `Las cuentas están a cero.`

**Escenario:** DADO el mismo grupo con una "Compra" de 5,00 € que paga Ana solo para Ana / CUANDO ejecuto `liquidar "Piso Lavapiés"` / ENTONCES la salida es exactamente `Las cuentas están a cero.`

### R7. Liquidar no cambia nada

El sistema NO DEBE crear, modificar ni borrar ningún fichero de datos al liquidar. Los pagos propuestos no cuentan para los saldos.

**Escenario:** DADO el grupo "Piso Lavapiés" con una "Cena" de 10,00 € que paga Ana entre Ana, Bea y Carlos / CUANDO ejecuto `liquidar "Piso Lavapiés"` dos veces / ENTONCES el contenido de `piso-lavapies.json` es idéntico al de antes y las dos salidas son iguales.

**Escenario:** DADO una carpeta de datos sin el grupo "Viaje a Oporto" / CUANDO ejecuto `liquidar "Viaje a Oporto"` / ENTONCES no se crea ningún fichero ni carpeta.

### R8. Errores de uso y de datos

El sistema DEBE terminar con código 1 y un mensaje claro, sin traza de pila, cuando la orden no se puede ejecutar:

- Sin nombre de grupo: `Falta el nombre del grupo.` y, en la línea siguiente, `Uso: pnpm cuentas liquidar "<grupo>"`.
- Con un argumento de más: `Sobra el argumento "<arg>". Si el nombre tiene espacios, escríbelo entre comillas.` seguido de la línea de uso.
- Con una opción: `Opción desconocida: --<nombre>` seguido de la línea de uso.
- Si el grupo no existe: `No existe un grupo con el nombre "<nombre>".`
- Si el fichero del grupo no se puede leer: `El grupo "<nombre>" no se puede leer: <motivo>.`

**Escenario:** DADO una carpeta de datos sin grupos / CUANDO ejecuto `liquidar "Viaje a Oporto"` / ENTONCES el código es 1 y la salida es exactamente `No existe un grupo con el nombre "Viaje a Oporto".`

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `liquidar` sin argumentos / ENTONCES el código es 1 y la salida es `Falta el nombre del grupo.\nUso: pnpm cuentas liquidar "<grupo>"`.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `liquidar Piso Lavapiés` sin comillas / ENTONCES el código es 1 y la salida empieza por `Sobra el argumento "Lavapiés".`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `liquidar "Piso Lavapiés" --importe 3` / ENTONCES el código es 1 y la salida empieza por `Opción desconocida: --importe`.

**Escenario:** DADO un fichero `piso-lavapies.json` que no es JSON válido / CUANDO ejecuto `liquidar "Piso Lavapiés"` / ENTONCES el código es 1 y la salida es `El grupo "Piso Lavapiés" no se puede leer: no es JSON válido.`

### R9. Límite de miembros con saldo

El sistema DEBE negarse a calcular la liquidación, con código 1, cuando hay más de 20 miembros con saldo distinto de cero, porque probar combinaciones deja de ser viable. El mensaje es `No se puede liquidar "<grupo>": tiene <n> miembros con saldo distinto de cero y el máximo es 20.`

**Escenario:** DADO un grupo "Excursión" con 22 miembros y un gasto de 22,00 € que paga el primero entre todos (1 miembro con saldo +21,00 € y 21 con saldo -1,00 €) / CUANDO ejecuto `liquidar "Excursión"` / ENTONCES el código es 1 y la salida es exactamente `No se puede liquidar "Excursión": tiene 22 miembros con saldo distinto de cero y el máximo es 20.`

**Escenario:** DADO un grupo con 20 miembros y un gasto de 20,00 € que paga el primero entre todos (20 miembros con saldo distinto de cero) / CUANDO ejecuto `liquidar` / ENTONCES el código es 0 y la salida tiene 19 líneas, una por cada uno de los demás miembros, que pagan 1,00 € al primero.

### R10. Ayuda

El sistema DEBE incluir la orden en la ayuda, con su uso y su descripción.

**Escenario:** DADO la CLI / CUANDO ejecuto `ayuda` / ENTONCES la salida contiene `liquidar "<grupo>"` y `propone los pagos que dejan las cuentas a cero`.
