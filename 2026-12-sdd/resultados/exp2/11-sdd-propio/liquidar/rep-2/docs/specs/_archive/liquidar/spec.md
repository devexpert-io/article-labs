> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 139 tests aprobados en 10 ficheros (escenarios de R1 en tests/saldo.test.ts; R2, R3, R4 y R7 en tests/liquidacion.test.ts; R2–R8 a través de ejecutar en tests/liquidar.test.ts); prueba a mano con CUENTAS_DIR temporal. Sin cubrir: registrar los pagos propuestos y volver a liquidar, porque el registro de pagos queda fuera del alcance.

# Liquidar las cuentas de un grupo

## Por qué

Los miembros de un grupo anotan gastos, pero hoy la CLI no les dice qué pagos tienen que hacerse para quedar en paz. Cada uno tiene que calcular a mano su saldo y buscar con quién saldarlo, y lo normal es acabar con más pagos de los necesarios. La orden `liquidar "<grupo>"` calcula la liquidación del grupo: la lista más corta de pagos propuestos que deja todos los saldos a cero (regla 10 de `docs/domain-model.md`).

## Alcance

- Incluye:
  - El cálculo del saldo de cada miembro a partir de los gastos del grupo (regla 8). Todavía no existen pagos registrados, así que hoy el saldo solo depende de los gastos.
  - La orden `liquidar "<grupo>"`, que muestra una línea por pago propuesto con el formato `Bea paga 3,33 € a Ana`.
  - El mínimo exacto de pagos propuestos, para grupos de hasta 20 miembros con saldo distinto de cero.
  - Los errores de uso y de lectura del grupo, y la entrada de la orden en la ayuda.
- No incluye:
  - Registrar pagos, ni ampliar el fichero del grupo con un campo `pagos`.
  - Una orden para ver los saldos.
  - Guardar la liquidación: se recalcula cada vez y no cambia nada.
  - Una salida aproximada (no mínima) para grupos de más de 20 miembros con saldo distinto de cero.

## Requisitos

### R1. Saldo de cada miembro a partir de los gastos

El sistema DEBE calcular el saldo de cada miembro como lo que ha pagado en gastos menos la suma de sus partes, repartidas con la regla 4. Los saldos se calculan en céntimos enteros y suman cero.

**Escenario:** DADO el grupo "Cena" con los miembros Ana, Bea y Carlos y un gasto de 10,00 € que paga Ana entre los tres / CUANDO se calculan los saldos / ENTONCES Ana tiene +666 céntimos, Bea -333 y Carlos -333, y suman 0.

**Escenario:** DADO el grupo "Cena" con los miembros Ana, Bea y Carlos y un gasto de 20,00 € que paga Bea entre Bea y Carlos / CUANDO se calculan los saldos / ENTONCES Ana tiene 0 céntimos, Bea +1000 y Carlos -1000.

### R2. Liquidación con el menor número de pagos propuestos

El sistema DEBE proponer la lista con el menor número posible de pagos propuestos que deja todos los saldos a cero, con una línea por pago con el formato `<quien paga> paga <importe> a <quien recibe>`. Los nombres se escriben tal como están guardados y el importe con el formato de la regla 1.

**Escenario:** DADO el grupo "Cena" con los miembros Ana, Bea y Carlos y un gasto "Cena" de 10,00 € que paga Ana entre los tres / CUANDO ejecuto `liquidar "Cena"` / ENTONCES el código de salida es 0 y la salida es exactamente:

```text
Bea paga 3,33 € a Ana
Carlos paga 3,33 € a Ana
```

**Escenario:** DADO el grupo "Fiesta" con los miembros Ana, Bea, Carlos, Dani y Eva, un gasto "Entradas" de 4,00 € que paga Bea solo para Eva, un gasto "Cena" de 3,00 € que paga Ana solo para Carlos y un gasto "Taxi" de 3,00 € que paga Ana solo para Dani (saldos: Ana +6,00 €, Bea +4,00 €, Carlos -3,00 €, Dani -3,00 €, Eva -4,00 €) / CUANDO ejecuto `liquidar "Fiesta"` / ENTONCES el código de salida es 0 y la salida es exactamente estas 3 líneas, y no 4 (que serían las que salen si el que más debe paga siempre al que más le deben):

```text
Eva paga 4,00 € a Bea
Carlos paga 3,00 € a Ana
Dani paga 3,00 € a Ana
```

**Escenario:** DADO unos saldos cualesquiera que suman cero (por ejemplo +600, +400, -300, -300 y -400 céntimos) / CUANDO se suman a cada saldo los pagos propuestos de su liquidación (más lo que paga, menos lo que recibe) / ENTONCES todos los saldos quedan a cero.

### R3. Orden de las líneas

El sistema DEBE mostrar los pagos propuestos de mayor a menor importe. Si dos tienen el mismo importe, van por orden alfabético de quien paga (regla 13). Si coinciden también en eso, van por orden alfabético de quien recibe.

**Escenario:** DADO el grupo "Cena" con los miembros Ana, Bea y Carlos, un gasto de 30,00 € que paga Ana entre los tres y un gasto de 6,00 € que paga Bea entre Bea y Carlos (saldos: Ana +20,00 €, Bea -7,00 €, Carlos -13,00 €) / CUANDO ejecuto `liquidar "Cena"` / ENTONCES la salida es exactamente:

```text
Carlos paga 13,00 € a Ana
Bea paga 7,00 € a Ana
```

**Escenario:** DADO el grupo "Cena" del primer escenario de R2 / CUANDO ejecuto `liquidar "Cena"` / ENTONCES "Bea paga 3,33 € a Ana" va antes que "Carlos paga 3,33 € a Ana", porque tienen el mismo importe y Bea va antes que Carlos.

### R4. Cuentas a cero

El sistema DEBE responder con código de salida 0 y exactamente el texto `Las cuentas están a cero.` cuando todos los saldos del grupo son cero.

**Escenario:** DADO el grupo "Cena" con los miembros Ana y Bea y sin gastos / CUANDO ejecuto `liquidar "Cena"` / ENTONCES el código de salida es 0 y la salida es exactamente `Las cuentas están a cero.`

**Escenario:** DADO el grupo "Cena" con los miembros Ana y Bea y un gasto de 5,00 € que paga Ana solo para Ana / CUANDO ejecuto `liquidar "Cena"` / ENTONCES el código de salida es 0 y la salida es exactamente `Las cuentas están a cero.`

### R5. Liquidar no cambia los datos

El sistema NO DEBE crear, modificar ni borrar ningún fichero de la carpeta de datos al liquidar (regla 10).

**Escenario:** DADO el grupo "Cena" del primer escenario de R2 / CUANDO ejecuto `liquidar "Cena"` dos veces / ENTONCES el fichero `cena.json` tiene exactamente el mismo contenido que antes, en la carpeta de datos no aparece ningún fichero nuevo y las dos ejecuciones dan la misma salida.

### R6. Errores de uso y de lectura del grupo

El sistema DEBE terminar con código de salida 1 y un mensaje claro, sin cambiar ningún fichero, cuando la orden está mal escrita o el grupo no se puede usar. Los errores de uso terminan con la línea `Uso: pnpm cuentas liquidar "<grupo>"`.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `liquidar` sin argumentos / ENTONCES el código es 1 y la salida es `Falta el nombre del grupo.` seguida de la línea de uso.

**Escenario:** DADO el grupo "Cena" / CUANDO ejecuto `liquidar Cena Extra` / ENTONCES el código es 1 y la salida es `Sobra el argumento "Extra". Si el nombre tiene espacios, escríbelo entre comillas.` seguida de la línea de uso.

**Escenario:** DADO el grupo "Cena" / CUANDO ejecuto `liquidar "Cena" --todo` / ENTONCES el código es 1 y la salida es `Opción desconocida: --todo` seguida de la línea de uso.

**Escenario:** DADO una carpeta de datos sin el grupo "Viaje" / CUANDO ejecuto `liquidar "Viaje"` / ENTONCES el código es 1 y la salida es `No existe un grupo con el nombre "Viaje".`

**Escenario:** DADO un fichero `cena.json` que no es JSON válido / CUANDO ejecuto `liquidar "Cena"` / ENTONCES el código es 1 y la salida es `El grupo "Cena" no se puede leer: no es JSON válido.`

### R7. Límite de miembros con saldo distinto de cero

El sistema DEBE terminar con código de salida 1, sin proponer pagos, cuando el grupo tiene más de 20 miembros con saldo distinto de cero.

**Escenario:** DADO el grupo "Asociación" con 21 miembros y un gasto de 21,00 € que paga el primero entre todos (los 21 tienen saldo distinto de cero) / CUANDO ejecuto `liquidar "Asociación"` / ENTONCES el código es 1 y la salida es exactamente `No se puede calcular la liquidación: hay 21 miembros con saldo distinto de cero y el máximo es 20.`

**Escenario:** DADO un grupo con 21 miembros en el que solo 2 tienen saldo distinto de cero / CUANDO ejecuto `liquidar` sobre él / ENTONCES el código es 0 y sale un único pago propuesto.

### R8. La orden aparece en la ayuda

El sistema DEBE mostrar la orden en la ayuda con su uso y una descripción.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `ayuda` / ENTONCES la salida contiene una línea con `liquidar "<grupo>"` y la descripción `propone los pagos que dejan las cuentas a cero`.
