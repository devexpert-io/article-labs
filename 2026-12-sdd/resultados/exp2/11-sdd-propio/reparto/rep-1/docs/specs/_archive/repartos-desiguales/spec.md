> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 200 tests aprobados en 9 ficheros. Escenarios de R1–R11 cubiertos en tests/gasto-anotar-reparto.test.ts (a través de ejecutar, con CUENTAS_DIR temporal) y reglas de dominio en tests/reparto.test.ts. Prueba a mano de R1, R2 y R6 con CUENTAS_DIR temporal.

# Repartos desiguales

## Por qué

Hoy `gasto anotar` solo reparte un gasto a partes iguales entre sus participantes (regla 4 de `docs/domain-model.md`). Muchos gastos de un grupo no son así: en una casa compartida, la habitación grande paga un porcentaje mayor del alquiler, y en un viaje una cena puede tocar el doble a quien pidió dos menús. Ahora los miembros tienen que hacer la cuenta aparte y anotar varios gastos para que salga el reparto correcto. Esta feature permite anotar el gasto una sola vez, repartido por porcentajes o por partes.

## Alcance

- Incluye:
  - Opción `--porcentajes Ana=50,Bea=30,Carlos=20` de `gasto anotar`: el importe se reparte según porcentajes enteros que suman 100.
  - Opción `--partes Ana=2,Bea=1` de `gasto anotar`: el importe se reparte en proporción a partes enteras (Ana paga el doble que Bea).
  - En los dos casos, los participantes del gasto son exactamente los miembros de la lista.
  - Reparto de los céntimos sobrantes cuando el importe no se divide exacto.
  - Mensaje de confirmación con las partes, en el mismo formato que el reparto a partes iguales.
  - Validación de las listas, con mensajes de error y código de salida 1.
  - Guardado del reparto en el fichero del grupo, aceptando los ficheros creados antes.
  - Actualización de la ayuda de `gasto anotar`, de la regla 4 de `docs/domain-model.md` y de la sección "Datos" de `ARCHITECTURE.md`.
- No incluye:
  - Porcentajes o partes con decimales.
  - Repartir por importes fijos por miembro (por ejemplo `--importes Ana=12,50`).
  - Editar el reparto de un gasto ya anotado.
  - Mostrar el tipo de reparto en otras órdenes, o cambiar órdenes distintas de `gasto anotar`.
  - Combinar `--porcentajes` o `--partes` con `--participantes`.

## Requisitos

En los escenarios, el grupo "Piso Lavapiés" tiene los miembros Ana, Bea y Carlos y todavía no tiene gastos.

### R1. Reparto por porcentajes

El sistema DEBE anotar un gasto repartido según los porcentajes de `--porcentajes`. A cada participante le toca la parte del importe que corresponde a su porcentaje. El mensaje de confirmación muestra las partes por orden alfabético, igual que con el reparto a partes iguales.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Alquiler" --importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Piso Lavapiés": "Alquiler", 10,00 €, pagado por Ana. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Luz" --importe 30,00 --pagador Bea --porcentajes Carlos=40,Ana=60` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Piso Lavapiés": "Luz", 30,00 €, pagado por Bea. Partes: Ana 18,00 € y Carlos 12,00 €.`

### R2. Reparto por partes

El sistema DEBE anotar un gasto repartido en proporción a las partes de `--partes`. A cada participante le toca el importe multiplicado por su parte y dividido por la suma de todas las partes. El mensaje de confirmación muestra las partes por orden alfabético, igual que con el reparto a partes iguales.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 30,00 --pagador Carlos --partes Ana=2,Bea=1` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 30,00 €, pagado por Carlos. Partes: Ana 20,00 € y Bea 10,00 €.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Regalo" --importe 12,00 --pagador Ana --partes Bea=5` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Piso Lavapiés": "Regalo", 12,00 €, pagado por Ana. Partes: Bea 12,00 €.`

### R3. Céntimos sobrantes en un reparto desigual

El sistema DEBE dar primero a cada participante su parte redondeada hacia abajo a céntimos enteros. Los céntimos que sobran DEBEN ir de uno en uno a los participantes con mayor resto en esa división. Si dos restos empatan, va antes el participante que va antes por orden alfabético (reglas 4 y 13). Las partes suman exactamente el importe (regla 5).

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Chicles" --importe 0,10 --pagador Ana --porcentajes Ana=33,Bea=33,Carlos=34` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Piso Lavapiés": "Chicles", 0,10 €, pagado por Ana. Partes: Ana 0,03 €, Bea 0,03 € y Carlos 0,04 €.` (Carlos tiene el mayor resto y se queda el céntimo sobrante, aunque Ana va antes por orden alfabético.)

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Pan" --importe 1,00 --pagador Bea --partes Bea=1,Ana=2` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Piso Lavapiés": "Pan", 1,00 €, pagado por Bea. Partes: Ana 0,67 € y Bea 0,33 €.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Carlos --partes Carlos=1,Bea=1,Ana=1` / ENTONCES el código de salida es 0 y las partes son `Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €`, las mismas que con el reparto a partes iguales.

### R4. Los participantes son los de la lista

El sistema DEBE usar como participantes del gasto exactamente los miembros que aparecen en `--porcentajes` o en `--partes`, con su nombre tal como está guardado en el grupo y sin distinguir mayúsculas, tildes ni espacios al escribirlos (regla 3). El pagador PUEDE no estar en la lista: en ese caso paga, pero no le toca parte.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Taxi" --importe 20,00 --pagador Ana --partes " bea =3,CARLOS=1"` / ENTONCES el código de salida es 0, la salida es `Gasto 1 anotado en "Piso Lavapiés": "Taxi", 20,00 €, pagado por Ana. Partes: Bea 15,00 € y Carlos 5,00 €.` y el gasto guardado tiene `participantes` igual a `["Bea", "Carlos"]`.

### R5. Porcentajes enteros entre 1 y 100

El sistema NO DEBE anotar el gasto si algún porcentaje no es un número entero entre 1 y 100. Responde con código de salida 1, el mensaje `El porcentaje de <miembro> tiene que ser un número entero entre 1 y 100: "<valor>".` y no cambia el fichero del grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Luz" --importe 10,00 --pagador Ana --porcentajes Ana=33.5,Bea=66.5` / ENTONCES el código de salida es 1, la salida es `El porcentaje de Ana tiene que ser un número entero entre 1 y 100: "33.5".` y el grupo sigue sin gastos.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Luz" --importe 10,00 --pagador Ana --porcentajes Ana=33,5,Bea=66,5` / ENTONCES el código de salida es 1, la salida es `"5" no tiene la forma Miembro=número, por ejemplo Ana=2.` (la coma separa elementos de la lista, así que `33,5` nunca se lee como decimal) y el grupo sigue sin gastos.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Luz" --importe 10,00 --pagador Ana --porcentajes Ana=100,Bea=0` / ENTONCES el código de salida es 1, la salida es `El porcentaje de Bea tiene que ser un número entero entre 1 y 100: "0".` y el grupo sigue sin gastos.

### R6. Los porcentajes suman 100

El sistema NO DEBE anotar el gasto si los porcentajes no suman exactamente 100. Responde con código de salida 1, el mensaje `Los porcentajes suman <suma> % y tienen que sumar 100 %.` y no cambia el fichero del grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Luz" --importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=20,Carlos=20` / ENTONCES el código de salida es 1, la salida es `Los porcentajes suman 90 % y tienen que sumar 100 %.` y el grupo sigue sin gastos.

### R7. Partes enteras mayores que cero

El sistema NO DEBE anotar el gasto si alguna parte no es un número entero mayor que cero. Responde con código de salida 1, el mensaje `La parte de <miembro> tiene que ser un número entero mayor que cero: "<valor>".` y no cambia el fichero del grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Ana --partes Ana=1,Bea=0` / ENTONCES el código de salida es 1, la salida es `La parte de Bea tiene que ser un número entero mayor que cero: "0".` y el grupo sigue sin gastos.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Ana --partes Ana=1.5,Bea=1` / ENTONCES el código de salida es 1, la salida es `La parte de Ana tiene que ser un número entero mayor que cero: "1.5".` y el grupo sigue sin gastos.

### R8. Lista de reparto bien formada

El sistema NO DEBE anotar el gasto si la lista de `--porcentajes` o de `--partes` está mal formada. En todos los casos responde con código de salida 1 y no cambia el fichero del grupo:

- Un elemento que no tiene la forma `nombre=número`: `"<elemento>" no tiene la forma Miembro=número, por ejemplo Ana=2.`
- Un nombre vacío: `Hay un nombre vacío en el reparto.`
- Un nombre que no es miembro del grupo: `"<nombre>" no es miembro del grupo "<grupo>".`
- Un miembro que aparece más de una vez: `<miembro> aparece más de una vez en el reparto.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Ana --partes Ana2,Bea=1` / ENTONCES el código de salida es 1 y la salida es `"Ana2" no tiene la forma Miembro=número, por ejemplo Ana=2.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Ana --partes =2,Bea=1` / ENTONCES el código de salida es 1 y la salida es `Hay un nombre vacío en el reparto.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Ana --porcentajes Ana=50,Dani=50` / ENTONCES el código de salida es 1 y la salida es `"Dani" no es miembro del grupo "Piso Lavapiés".`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Ana --partes Ana=1,ana=2` / ENTONCES el código de salida es 1 y la salida es `Ana aparece más de una vez en el reparto.`

### R9. Una sola forma de elegir participantes

El sistema NO DEBE aceptar a la vez dos de las opciones `--participantes`, `--porcentajes` y `--partes`. Responde con código de salida 1, el mensaje `Usa solo una de las opciones --participantes, --porcentajes o --partes.` seguido de la línea de uso, y no cambia el fichero del grupo. La línea de uso y la ayuda de `gasto anotar` muestran las dos opciones nuevas.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Ana --participantes Ana,Bea --partes Ana=2,Bea=1` / ENTONCES el código de salida es 1, la salida es `Usa solo una de las opciones --participantes, --porcentajes o --partes.` seguido de `Uso: pnpm cuentas gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]` y el grupo sigue sin gastos.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `ayuda` / ENTONCES la línea de `gasto anotar` muestra el uso anterior y la descripción `anota un gasto repartido a partes iguales, por porcentajes o por partes`.

### R10. El reparto se guarda y los datos anteriores siguen valiendo

El sistema DEBE guardar en el gasto el tipo de reparto y los valores de cada participante, para poder recalcular sus partes. Un gasto sin reparto guardado DEBE seguir repartiéndose a partes iguales, así que los ficheros creados antes de esta feature se leen igual que hoy.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Alquiler" --importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20` / ENTONCES el fichero `piso-lavapies.json` tiene el gasto `{ "id": 1, "concepto": "Alquiler", "importeCentimos": 1000, "pagador": "Ana", "participantes": ["Ana", "Bea", "Carlos"], "reparto": { "tipo": "porcentajes", "valores": { "Ana": 50, "Bea": 30, "Carlos": 20 } } }`.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Ana` / ENTONCES el gasto guardado no tiene el campo `reparto` y la salida es la misma de hoy: `Partes: Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €.`

**Escenario:** DADO un fichero `piso-lavapies.json` con un gasto 1 sin campo `reparto` / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 30,00 --pagador Carlos --partes Ana=2,Bea=1` / ENTONCES el código de salida es 0, la salida empieza por `Gasto 2 anotado en "Piso Lavapiés"` y el gasto 1 se conserva sin cambios.

### R11. Un reparto guardado imposible deja el grupo ilegible

El sistema NO DEBE leer como válido un gasto cuyo `reparto` guardado es imposible: un tipo distinto de `porcentajes` o `partes`, unos miembros en `valores` distintos de los `participantes`, un valor que no es un entero mayor que cero, un porcentaje mayor que 100 o unos porcentajes que no suman 100. En ese caso el grupo es ilegible y la orden responde con código de salida 1.

**Escenario:** DADO un fichero `piso-lavapies.json` con un gasto 1 cuyo `reparto` es `{ "tipo": "porcentajes", "valores": { "Ana": 50, "Bea": 30 } }` y cuyos participantes son `["Ana", "Bea"]` / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Ana` / ENTONCES el código de salida es 1, la salida es `El grupo "Piso Lavapiés" no se puede leer: el reparto del gasto 1 no es válido.` y el fichero no cambia.
