> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 143 tests aprobados en 10 ficheros (tests/saldo.test.ts, tests/liquidacion.test.ts, tests/liquidar.test.ts y tests/cli.test.ts cubren R1–R9); prueba a mano con CUENTAS_DIR temporal durante sdd-apply.

# Liquidar las cuentas de un grupo

## Por qué

Los miembros de un grupo anotan gastos, pero hoy la CLI no les dice cómo dejar las cuentas a cero. Tienen que calcular a mano los saldos y decidir quién paga a quién, y lo normal es que acaben haciendo más pagos de los necesarios. La orden `liquidar "<grupo>"` propone la liquidación del grupo: la lista con el menor número de pagos propuestos que deja todos los saldos a cero (regla 10 de `docs/domain-model.md`).

## Alcance

- Incluye:
  - La orden `liquidar "<grupo>"`, con una línea por pago propuesto: `Bea paga 3,33 € a Ana`.
  - El cálculo del saldo de cada miembro a partir de los gastos del grupo (reglas 4, 8 y 9).
  - El cálculo de una liquidación con el menor número de pagos propuestos de verdad, no aproximado.
  - La fila de la orden en la ayuda.
- No incluye:
  - Registrar pagos ni que cuenten en los saldos. Hoy el grupo no guarda pagos. Cuando se añadan, el saldo los tendrá que incluir (regla 8).
  - Una orden para ver los saldos.
  - Borrar gastos.
  - Guardar la liquidación o registrar sus pagos propuestos: calcularla no cambia nada.
  - Cambios en el formato del fichero del grupo.

## Requisitos

### R1. Saldos a partir de los gastos

El sistema DEBE calcular el saldo de cada miembro en céntimos enteros: lo que ha pagado en gastos menos sus partes, repartidas según la regla 4. Los saldos del grupo suman cero.

**Escenario:** DADO el grupo "Piso Lavapiés" con miembros Ana, Bea y Carlos y un gasto "Cena" de 10,00 € que paga Ana entre los tres / CUANDO se calculan los saldos / ENTONCES Ana tiene +666 céntimos, Bea -333 y Carlos -333, y suman 0.

**Escenario:** DADO el mismo grupo con un único gasto "Taxi" de 20,00 € que paga Bea entre Bea y Carlos / CUANDO se calculan los saldos / ENTONCES Ana tiene 0 céntimos, Bea +1000 y Carlos -1000.

### R2. Liquidación con el menor número de pagos propuestos

El sistema DEBE proponer una lista de pagos propuestos que deje todos los saldos a cero y que tenga el menor número de pagos posible, aunque emparejar en cada paso al que más debe con el que más le deben dé más pagos.

**Escenario:** DADO un grupo con miembros Ana, Bea, Carlos, Dani y Eva cuyos saldos son Ana +6,00 €, Bea +5,00 €, Carlos -5,00 €, Dani -4,00 € y Eva -2,00 € / CUANDO se calcula la liquidación / ENTONCES tiene exactamente 3 pagos propuestos: Carlos paga 5,00 € a Bea, Dani paga 4,00 € a Ana y Eva paga 2,00 € a Ana. (Emparejar siempre al que más debe con el que más le deben da 4.)

**Escenario:** DADO cualquier grupo de los escenarios de esta spec / CUANDO se aplican a los saldos todos los pagos propuestos de su liquidación (quien paga suma el importe y quien recibe lo resta) / ENTONCES todos los saldos quedan a cero y una liquidación de esos saldos sale vacía.

### R3. Orden `liquidar` con una línea por pago propuesto

El sistema DEBE ofrecer la orden `liquidar "<grupo>"`, que muestra una línea por pago propuesto con el formato `<quien paga> paga <importe> a <quien recibe>`, sin cabecera, y termina con código 0. Las líneas van de mayor a menor importe. Si dos tienen el mismo importe, van por orden alfabético de quien paga (regla 13) y, si también coincide quien paga, por orden alfabético de quien recibe. Los nombres salen como están guardados en el grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" (Ana, Bea, Carlos) con un gasto "Cena" de 10,00 € que paga Ana entre los tres / CUANDO ejecuto `liquidar "Piso Lavapiés"` / ENTONCES la salida es exactamente `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`, en dos líneas y en ese orden, con código 0.

**Escenario:** DADO el grupo de cinco miembros del escenario de R2 / CUANDO ejecuto `liquidar` con su nombre / ENTONCES la salida es exactamente `Carlos paga 5,00 € a Bea`, `Dani paga 4,00 € a Ana` y `Eva paga 2,00 € a Ana`, en tres líneas y en ese orden.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `liquidar "piso lavapies"` / ENTONCES sale la misma liquidación que con `liquidar "Piso Lavapiés"`.

### R4. Cuentas ya a cero

El sistema DEBE mostrar exactamente `Las cuentas están a cero.` con código 0 cuando todos los saldos del grupo son cero.

**Escenario:** DADO el grupo "Piso Lavapiés" sin gastos / CUANDO ejecuto `liquidar "Piso Lavapiés"` / ENTONCES la salida es exactamente `Las cuentas están a cero.` y el código es 0.

**Escenario:** DADO el grupo "Piso Lavapiés" con un único gasto "Pan" de 3,00 € que paga Bea y en el que solo participa Bea / CUANDO ejecuto `liquidar "Piso Lavapiés"` / ENTONCES la salida es exactamente `Las cuentas están a cero.`.

### R5. Calcular no cambia nada

El sistema NO DEBE escribir, crear ni modificar ningún fichero al calcular la liquidación (regla 10).

**Escenario:** DADO el grupo "Piso Lavapiés" con el gasto "Cena" de 10,00 € / CUANDO ejecuto `liquidar "Piso Lavapiés"` dos veces / ENTONCES el contenido de `piso-lavapies.json` es idéntico al de antes, la carpeta de datos tiene los mismos ficheros y las dos salidas son iguales.

### R6. Grupo que no existe

El sistema DEBE terminar con código 1 y el mensaje `No existe un grupo con el nombre "<nombre>".` cuando el grupo no existe, sin crear ningún fichero ni carpeta.

**Escenario:** DADO una carpeta de datos que solo contiene "Piso Lavapiés" / CUANDO ejecuto `liquidar "Viaje a Oporto"` / ENTONCES la salida es exactamente `No existe un grupo con el nombre "Viaje a Oporto".`, el código es 1 y la carpeta solo contiene `piso-lavapies.json`.

**Escenario:** DADO que la carpeta de datos no existe / CUANDO ejecuto `liquidar "Viaje a Oporto"` / ENTONCES el código es 1 y la carpeta de datos sigue sin existir.

### R7. Errores de uso y de lectura

El sistema DEBE terminar con código 1 y un mensaje claro, sin traza de pila, cuando falta el nombre del grupo, sobra un argumento, hay una opción desconocida o el fichero del grupo no se puede leer. Los errores de uso añaden la línea `Uso: pnpm cuentas liquidar "<grupo>"`.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `liquidar` sin argumentos / ENTONCES la salida empieza por `Falta el nombre del grupo.`, contiene `Uso: pnpm cuentas liquidar "<grupo>"` y el código es 1.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `liquidar Piso Lavapiés` sin comillas (dos argumentos) / ENTONCES la salida empieza por `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.`, contiene la línea de uso y el código es 1.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `liquidar "Piso Lavapiés" --todos` / ENTONCES la salida empieza por `Opción desconocida: --todos`, contiene la línea de uso y el código es 1.

**Escenario:** DADO un fichero `piso-lavapies.json` con el contenido `{ nombre` / CUANDO ejecuto `liquidar "Piso Lavapiés"` / ENTONCES la salida cumple `El grupo "Piso Lavapiés" no se puede leer: <motivo>.`, no contiene una traza de pila, el código es 1 y el fichero no cambia.

### R8. Límite de miembros con saldo

El sistema DEBE terminar con código 1 y el mensaje `La liquidación no se puede calcular con más de 16 miembros con saldo distinto de cero.` cuando el grupo tiene más de 16 miembros con saldo distinto de cero. Los miembros con saldo cero no cuentan para el límite.

**Escenario:** DADO un grupo de 18 miembros con un único gasto de 18,00 € que paga uno de ellos entre los 18 (18 saldos distintos de cero) / CUANDO ejecuto `liquidar` con su nombre / ENTONCES la salida es exactamente ese mensaje y el código es 1.

**Escenario:** DADO un grupo de 18 miembros con un único gasto de 10,00 € que paga el primero entre él y el segundo (2 saldos distintos de cero) / CUANDO ejecuto `liquidar` con su nombre / ENTONCES sale una sola línea, `<segundo> paga 5,00 € a <primero>`, con código 0.

### R9. La orden aparece en la ayuda

El sistema DEBE mostrar la orden en la ayuda con el uso `liquidar "<grupo>"` y la descripción `propone los pagos que dejan las cuentas a cero`.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `ayuda` / ENTONCES la salida contiene `liquidar "<grupo>"` y `propone los pagos que dejan las cuentas a cero`.
