> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 9 ficheros, 135 tests aprobados. Escenarios cubiertos en tests/saldos.test.ts (R1–R9, a través de ejecutar), tests/saldo.test.ts (R1, R3, R4) y tests/dinero.test.ts (R2). Prueba a mano con CUENTAS_DIR temporal.

# Saldos de un grupo

## Por qué

Hoy los miembros de un grupo pueden anotar gastos, pero la CLI no les dice cómo van las cuentas. Para saber cuánto ha puesto cada uno de más o de menos tienen que sumar a mano las partes de todos los gastos. La orden `saldos` muestra el saldo de cada miembro del grupo (regla 8 de `docs/domain-model.md`): primero a quien más le deben y al final quien más debe.

## Alcance

- Incluye:
  - La orden `saldos "<grupo>"`, que muestra una cabecera y una línea por miembro con su nombre y su saldo.
  - El saldo calculado con los gastos del grupo: lo que el miembro ha pagado menos sus partes.
  - Las líneas ordenadas de mayor a menor saldo. Si dos saldos son iguales, se ordenan alfabéticamente como dice la regla 13.
  - Los mensajes de error cuando el grupo no existe, cuando su fichero no se puede leer o cuando la orden se escribe mal.
- No incluye:
  - Los pagos entre miembros. Todavía no se pueden registrar ni se guardan. Cuando exista esa feature, ella añadirá los pagos al cálculo del saldo.
  - La liquidación y los pagos propuestos.
  - Textos como "le deben" o "debe" junto al importe. El signo ya lo indica.
  - Opciones de la orden, como filtrar por miembro o cambiar el formato de salida.
  - Cualquier cambio en el formato de los ficheros de datos.

## Requisitos

### R1. Mostrar el saldo de cada miembro

El sistema DEBE mostrar una primera línea `Saldos de "<nombre del grupo>":` y después una línea por miembro con la forma `  <Miembro>: <saldo>`. El saldo de cada miembro es lo que ha pagado en gastos menos sus partes (reglas 4 y 8). La orden termina con código 0.

**Escenario:** DADO el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos y un gasto "Cena" de 10,00 € que pagó Ana entre los tres / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES la salida es exactamente:

```text
Saldos de "Piso Lavapiés":
  Ana: +6,66 €
  Bea: -3,33 €
  Carlos: -3,33 €
```

y el código de salida es 0.

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos, un gasto de 10,00 € que pagó Ana entre los tres y un gasto de 20,00 € que pagó Bea solo entre Bea y Carlos / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES las líneas de los miembros son `  Bea: +6,67 €`, `  Ana: +6,66 €` y `  Carlos: -13,33 €`, en ese orden.

### R2. Formato del saldo con signo

El sistema DEBE escribir cada saldo en euros con coma y dos decimales, seguido de ` €`. Un saldo positivo lleva `+` delante, uno negativo lleva `-` y un saldo de cero no lleva signo: `0,00 €`.

**Escenario:** DADO el grupo "Viaje a Oporto" con los miembros Bea, carlos, Ángel y Dani y un gasto "Taxi" de 20,00 € que pagó Dani solo entre Bea y carlos / CUANDO ejecuto `saldos "Viaje a Oporto"` / ENTONCES aparecen las líneas `  Dani: +20,00 €`, `  Ángel: 0,00 €`, `  Bea: -10,00 €` y `  carlos: -10,00 €`.

### R3. Orden de mayor a menor saldo, y alfabético si empatan

El sistema DEBE ordenar las líneas de los miembros de mayor a menor saldo. Los miembros con el mismo saldo DEBEN ir por orden alfabético, sin distinguir mayúsculas ni tildes (regla 13).

**Escenario:** DADO el mismo grupo "Viaje a Oporto" y el mismo gasto que en R2 / CUANDO ejecuto `saldos "Viaje a Oporto"` / ENTONCES la salida es exactamente:

```text
Saldos de "Viaje a Oporto":
  Dani: +20,00 €
  Ángel: 0,00 €
  Bea: -10,00 €
  carlos: -10,00 €
```

**Escenario:** DADO el grupo "Viaje a Oporto" con los miembros Bea, carlos, Ángel y Dani y sin gastos / CUANDO ejecuto `saldos "Viaje a Oporto"` / ENTONCES las líneas de los miembros son `  Ángel: 0,00 €`, `  Bea: 0,00 €`, `  carlos: 0,00 €` y `  Dani: 0,00 €`, en ese orden, y el código de salida es 0.

### R4. Los saldos suman cero

El sistema DEBE calcular saldos que sumen exactamente cero céntimos en cualquier grupo (regla 9).

**Escenario:** DADO un grupo con Ana, Bea y Carlos y los gastos de 10,00 € (pagado por Ana entre los tres), 20,00 € (pagado por Bea entre Bea y Carlos) y 0,01 € (pagado por Carlos entre los tres) / CUANDO se calculan sus saldos / ENTONCES los saldos en céntimos suman 0.

### R5. Grupo escrito de otra forma

El sistema DEBE encontrar el grupo aunque su nombre se escriba con otras mayúsculas, tildes, espacios o signos (reglas 3 y 11). La cabecera DEBE mostrar el nombre tal como está guardado.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `saldos "piso lavapies"` / ENTONCES la primera línea de la salida es `Saldos de "Piso Lavapiés":` y el código de salida es 0.

### R6. Grupo que no existe o que no se puede leer

El sistema DEBE terminar con código 1 y un mensaje claro cuando el grupo no existe o su fichero no se puede leer.

**Escenario:** DADO que no existe ningún grupo "Viaje a Oporto" / CUANDO ejecuto `saldos "Viaje a Oporto"` / ENTONCES la salida es `No existe un grupo con el nombre "Viaje a Oporto".` y el código de salida es 1.

**Escenario:** DADO que el fichero `piso-lavapies.json` de la carpeta de datos contiene `{roto` / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES la salida es `El grupo "Piso Lavapiés" no se puede leer: no es JSON válido.` y el código de salida es 1.

### R7. Orden mal escrita

El sistema DEBE terminar con código 1 cuando falta el nombre del grupo, cuando sobra un argumento o cuando se pasa una opción. En ese caso muestra el motivo y, en la línea siguiente, `Uso: pnpm cuentas saldos "<grupo>"`.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `saldos` sin argumentos / ENTONCES la salida es `Falta el nombre del grupo.` seguida de la línea `Uso: pnpm cuentas saldos "<grupo>"` y el código de salida es 1.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `saldos Piso Lavapiés` sin comillas (dos argumentos) / ENTONCES la salida empieza por `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.` y el código de salida es 1.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `saldos "Piso Lavapiés" --miembro Ana` / ENTONCES la salida empieza por `Opción desconocida: --miembro` y el código de salida es 1.

### R8. Consultar no cambia los datos

El sistema NO DEBE modificar, crear ni borrar ningún fichero de la carpeta de datos al mostrar los saldos.

**Escenario:** DADO el grupo "Piso Lavapiés" con un gasto anotado / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES el contenido de `piso-lavapies.json` es idéntico byte a byte al de antes y la carpeta de datos tiene los mismos ficheros.

### R9. La orden aparece en la ayuda

El sistema DEBE incluir la orden en la ayuda con su uso `saldos "<grupo>"` y una descripción.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `ayuda` / ENTONCES la salida contiene una línea con `saldos "<grupo>"` y la descripción `muestra el saldo de cada miembro del grupo`.
