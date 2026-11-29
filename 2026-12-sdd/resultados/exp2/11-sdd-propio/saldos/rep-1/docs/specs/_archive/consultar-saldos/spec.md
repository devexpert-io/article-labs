> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 9 ficheros y 132 tests aprobados. Cada escenario de R1–R11 tiene su test en tests/saldos.test.ts, tests/saldo.test.ts, tests/dinero.test.ts o tests/cli.test.ts. Prueba a mano con CUENTAS_DIR temporal.

# Consultar saldos

## Por qué

Hoy los miembros de un grupo pueden anotar gastos, pero la CLI no les dice cómo están las cuentas. Para saber cuánto le deben a cada uno, o cuánto debe, tendrían que sumar a mano los gastos y las partes. La orden `saldos "<grupo>"` muestra el saldo de cada miembro de un vistazo, ordenado para que se vea primero a quién más le deben. Además, el cálculo del saldo queda como una función de dominio que la futura liquidación podrá reutilizar.

## Alcance

- Incluye:
  - La orden `saldos "<grupo>"`: una cabecera con el nombre del grupo y, debajo, una línea por miembro con su nombre y su saldo.
  - El cálculo del saldo a partir de los gastos del grupo (regla 8, parte de gastos), con importes en céntimos enteros.
  - El orden de las líneas: de mayor a menor saldo y, si hay empate, por orden alfabético (regla 13).
  - Los errores de uso (falta el grupo, sobran argumentos, opción desconocida), el grupo que no existe y el fichero ilegible.
  - La fila de la orden en la ayuda.
- No incluye:
  - Los pagos entre miembros. Todavía no se pueden registrar y el fichero del grupo no tiene campo `pagos`. La feature que añada los pagos tendrá que sumarlos al cálculo del saldo.
  - El borrado de gastos.
  - La liquidación y los pagos propuestos.
  - El saldo de un solo miembro, los filtros y otros formatos de salida (JSON, CSV).
  - Cualquier cambio en el formato de los ficheros de datos.

## Requisitos

### R1. Mostrar el saldo de cada miembro

El sistema DEBE mostrar, con código de salida 0, la cabecera `Saldos de "<nombre del grupo>":` y, debajo, una línea por miembro con su nombre y su saldo según la regla 8, calculado solo con los gastos. Cada línea empieza por dos espacios. Los nombres se rellenan por la derecha hasta el más largo, siguen dos espacios y los saldos se alinean por la derecha hasta el más ancho.

**Escenario:** DADO el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos y un gasto "Cena" de 10,00 € que pagó Ana entre los tres / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES el código de salida es 0 y la salida es exactamente:

```text
Saldos de "Piso Lavapiés":
  Ana     +6,66 €
  Bea     -3,33 €
  Carlos  -3,33 €
```

### R2. Formato del saldo con signo

El sistema DEBE escribir los saldos en euros con dos decimales y coma: con `+` delante si son positivos, con `-` si son negativos y sin signo si son cero.

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto "Taxi" de 20,00 € que pagó Carlos solo entre Bea y Carlos / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES la salida es exactamente:

```text
Saldos de "Piso Lavapiés":
  Carlos  +10,00 €
  Ana       0,00 €
  Bea     -10,00 €
```

### R3. Orden de las líneas

El sistema DEBE ordenar las líneas de mayor a menor saldo. Si dos miembros tienen el mismo saldo, DEBE ordenarlos alfabéticamente sin distinguir mayúsculas ni tildes (regla 13), sea cual sea el orden en que se crearon.

**Escenario:** DADO el grupo "Viaje a Oporto" con los miembros, en este orden, Dani, carlos, Bea y Ángel, y un gasto "Gasolina" de 30,00 € que pagó Dani solo entre carlos y Bea / CUANDO ejecuto `saldos "Viaje a Oporto"` / ENTONCES la salida es exactamente:

```text
Saldos de "Viaje a Oporto":
  Dani    +30,00 €
  Ángel     0,00 €
  Bea     -15,00 €
  carlos  -15,00 €
```

### R4. Grupo sin gastos

El sistema DEBE mostrar todos los miembros con saldo `0,00 €`, ordenados alfabéticamente, cuando el grupo no tiene gastos. También vale para los ficheros de grupo creados antes de anotar gastos, que no tienen el campo `gastos`.

**Escenario:** DADO el grupo "Piso Lavapiés" recién creado con los miembros Carlos, Ana y Bea y sin gastos / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES el código de salida es 0 y la salida es exactamente:

```text
Saldos de "Piso Lavapiés":
  Ana     0,00 €
  Bea     0,00 €
  Carlos  0,00 €
```

### R5. Los saldos suman cero

El sistema DEBE calcular saldos que sumen exactamente cero céntimos (regla 9), también cuando sobran céntimos en el reparto.

**Escenario:** DADO un grupo con Ana, Bea y Carlos y los gastos "Cena" de 10,00 € pagado por Ana entre los tres, "Pan" de 0,01 € pagado por Bea entre los tres y "Peaje" de 7,00 € pagado por Carlos entre Ana y Bea / CUANDO se calculan los saldos / ENTONCES Ana tiene +315 céntimos, Bea -682 céntimos y Carlos +367 céntimos, y la suma es 0.

### R6. El grupo se busca por su nombre sin distinguir mayúsculas ni tildes

El sistema DEBE encontrar el grupo comparando los nombres como en la regla 11 y DEBE mostrar en la cabecera el nombre tal como está guardado.

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos y sin gastos / CUANDO ejecuto `saldos "piso lavapies"` / ENTONCES el código de salida es 0 y la primera línea de la salida es `Saldos de "Piso Lavapiés":`.

### R7. Errores de uso

El sistema DEBE terminar con código de salida 1, sin mostrar saldos, cuando falta el nombre del grupo, cuando sobra un argumento o cuando hay una opción desconocida. El mensaje DEBE ir seguido de la línea `Uso: pnpm cuentas saldos "<grupo>"`.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `saldos` sin argumentos / ENTONCES el código de salida es 1 y la salida es `Falta el nombre del grupo.\nUso: pnpm cuentas saldos "<grupo>"`.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `saldos Piso Lavapiés` sin comillas (dos argumentos) / ENTONCES el código de salida es 1 y la salida es `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.\nUso: pnpm cuentas saldos "<grupo>"`.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `saldos "Piso Lavapiés" --miembro Ana` / ENTONCES el código de salida es 1 y la salida es `Opción desconocida: --miembro\nUso: pnpm cuentas saldos "<grupo>"`.

### R8. Grupo que no existe

El sistema DEBE terminar con código de salida 1 y un mensaje claro cuando no hay ningún grupo con ese nombre.

**Escenario:** DADO una carpeta de datos sin el grupo "Viaje a Oporto" / CUANDO ejecuto `saldos "Viaje a Oporto"` / ENTONCES el código de salida es 1 y la salida es `No existe un grupo con el nombre "Viaje a Oporto".`

### R9. Fichero del grupo ilegible

El sistema DEBE terminar con código de salida 1 y decir por qué no se puede leer el grupo cuando su fichero está roto o tiene datos imposibles.

**Escenario:** DADO que el fichero `piso-lavapies.json` de la carpeta de datos contiene `{no es json` / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES el código de salida es 1 y la salida es `El grupo "Piso Lavapiés" no se puede leer: no es JSON válido.`

### R10. Consultar no cambia los datos

El sistema NO DEBE crear, modificar ni borrar ficheros en la carpeta de datos al consultar los saldos.

**Escenario:** DADO el grupo "Piso Lavapiés" con un gasto anotado / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES el contenido de `piso-lavapies.json` es idéntico byte a byte al de antes y la carpeta de datos tiene los mismos ficheros.

### R11. La orden aparece en la ayuda

El sistema DEBE incluir la orden en la ayuda con su uso `saldos "<grupo>"` y la descripción `muestra el saldo de cada miembro del grupo`.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `ayuda` / ENTONCES la salida contiene una línea con `saldos "<grupo>"` y `muestra el saldo de cada miembro del grupo`.
