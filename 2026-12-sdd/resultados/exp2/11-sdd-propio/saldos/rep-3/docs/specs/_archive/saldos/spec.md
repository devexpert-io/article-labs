> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 136 tests aprobados en 9 ficheros. Los 14 escenarios de R1–R9 están cubiertos por tests/saldos.test.ts (a través de `ejecutar`) y tests/saldo.test.ts (funciones puras), más una prueba a mano con CUENTAS_DIR temporal.

# Ver los saldos de un grupo

## Por qué

Los miembros de un grupo anotan gastos con `gasto anotar`, pero hoy no hay forma de saber cómo van las cuentas: para conocer el saldo de cada miembro habría que sumar a mano lo que ha pagado y restarle sus partes. La orden `saldos "<grupo>"` muestra el saldo de cada miembro, para que el grupo vea de un vistazo a quién le deben y quién debe.

## Alcance

- Incluye:
  - La orden `saldos "<grupo>"`, que muestra una línea por miembro con su nombre y su saldo.
  - El cálculo del saldo a partir de los gastos del grupo (reglas 4, 5, 8 y 9 de `docs/domain-model.md`).
  - El orden de las líneas: de mayor a menor saldo y, si empatan, por orden alfabético (regla 13).
  - Los errores de uso y de lectura del grupo.
  - La fila de la orden en la ayuda.
- No incluye:
  - Los pagos entre miembros: todavía no existen. El saldo se calcula solo con los gastos; la feature de pagos ampliará el cálculo.
  - La liquidación ni los pagos propuestos.
  - El saldo de un solo miembro, filtros u otros formatos de salida (JSON, CSV).
  - Cambios en el formato de los datos guardados.

## Requisitos

### R1. Saldo de cada miembro

El sistema DEBE mostrar, al ejecutar `saldos "<grupo>"`, una línea por cada miembro del grupo con su nombre tal como está guardado, un espacio y su saldo, y terminar con código 0. El saldo es lo que el miembro ha pagado en gastos menos la suma de sus partes (regla 8, sin pagos), y los saldos del grupo suman cero (regla 9).

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto "Cena" de 10,00 € que pagó Ana entre los tres / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES la salida es exactamente estas tres líneas, el código es 0 y los saldos suman cero:
```
Ana +6,66 €
Bea -3,33 €
Carlos -3,33 €
```

**Escenario:** DADO ese mismo grupo con la "Cena" anterior y un gasto "Taxi" de 20,00 € que pagó Bea solo entre Bea y Carlos / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES la salida es exactamente la siguiente (Ana no participa en el taxi y su saldo no cambia):
```
Bea +6,67 €
Ana +6,66 €
Carlos -13,33 €
```

### R2. Formato del saldo

El sistema DEBE escribir el saldo en euros con dos decimales y coma, seguido de " €", con `+` delante si es positivo, `-` delante si es negativo y sin signo si es cero.

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto "Café" de 3,00 € que pagó Ana solo para Bea / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES la salida es:
```
Ana +3,00 €
Carlos 0,00 €
Bea -3,00 €
```

### R3. Orden de las líneas

El sistema DEBE ordenar las líneas de mayor a menor saldo, y las de miembros con el mismo saldo por orden alfabético sin distinguir mayúsculas ni tildes (regla 13).

**Escenario:** DADO el grupo "Viaje" con los miembros Carlos, bea y Ángel (en ese orden) y un gasto "Gasolina" de 30,00 € que pagó Carlos entre los tres / CUANDO ejecuto `saldos "Viaje"` / ENTONCES la salida es:
```
Carlos +20,00 €
Ángel -10,00 €
bea -10,00 €
```

### R4. Grupo sin gastos

El sistema DEBE mostrar saldo cero para todos los miembros si el grupo no tiene gastos, incluidos los ficheros guardados antes de que existieran los gastos (sin el campo `gastos`).

**Escenario:** DADO el grupo "Piso Lavapiés" recién creado con los miembros Carlos, Bea y Ana, cuyo fichero aún no tiene el campo `gastos` / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES la salida es la siguiente y el código es 0:
```
Ana 0,00 €
Bea 0,00 €
Carlos 0,00 €
```

### R5. El nombre del grupo no distingue mayúsculas ni tildes

El sistema DEBE encontrar el grupo aunque su nombre se escriba con otras mayúsculas, tildes o espacios (regla 11).

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos y sin gastos / CUANDO ejecuto `saldos "  piso   lavapies "` / ENTONCES la salida es la misma que con `saldos "Piso Lavapiés"` y el código es 0.

### R6. Grupo inexistente o ilegible

El sistema NO DEBE mostrar saldos si el grupo no existe o su fichero no se puede leer: termina con código 1 y un mensaje que lo explica.

**Escenario:** DADO que no existe ningún grupo "Viaje a Roma" / CUANDO ejecuto `saldos "Viaje a Roma"` / ENTONCES la salida es `No existe un grupo con el nombre "Viaje a Roma".` y el código es 1.

**Escenario:** DADO que el fichero `piso-lavapies.json` contiene `{ roto` / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES la salida es `El grupo "Piso Lavapiés" no se puede leer: no es JSON válido.` y el código es 1.

### R7. Errores de uso

El sistema NO DEBE aceptar la orden sin el nombre del grupo, con argumentos de más ni con opciones: termina con código 1, un mensaje que explica el error y la línea de uso `Uso: pnpm cuentas saldos "<grupo>"`.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `saldos` sin argumentos / ENTONCES la salida es `Falta el nombre del grupo.` seguida en otra línea de `Uso: pnpm cuentas saldos "<grupo>"`, y el código es 1.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `saldos Piso Lavapiés` (sin comillas) / ENTONCES la salida es `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.` seguida de la línea de uso, y el código es 1.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `saldos "Piso Lavapiés" --miembro Ana` / ENTONCES la salida es `Opción desconocida: --miembro` seguida de la línea de uso, y el código es 1.

### R8. Solo lectura

El sistema NO DEBE crear, modificar ni borrar ningún fichero de la carpeta de datos al mostrar los saldos (los saldos no se guardan, según `docs/domain-model.md`).

**Escenario:** DADO el grupo "Piso Lavapiés" con un gasto anotado / CUANDO ejecuto `saldos "Piso Lavapiés"` / ENTONCES el contenido de `piso-lavapies.json` es idéntico byte a byte al de antes y la carpeta de datos tiene los mismos ficheros.

### R9. Ayuda

El sistema DEBE incluir la orden en la ayuda, con el uso `saldos "<grupo>"` y la descripción "muestra el saldo de cada miembro del grupo".

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `ayuda` / ENTONCES la salida contiene una línea con `saldos "<grupo>"` y `muestra el saldo de cada miembro del grupo`.
