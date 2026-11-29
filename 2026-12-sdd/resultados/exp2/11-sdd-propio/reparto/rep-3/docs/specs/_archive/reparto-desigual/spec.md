> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 7 ficheros, 163 tests aprobados. Todos los escenarios de R1–R10 tienen test en tests/gasto.test.ts, tests/gasto-anotar.test.ts y tests/cli.test.ts. Prueba manual con CUENTAS_DIR temporal (R2, R5, R9).

# Reparto desigual de un gasto

## Por qué

Hoy `gasto anotar` solo reparte un gasto a partes iguales entre sus participantes (regla 4 de `docs/domain-model.md`). En muchos grupos no todos consumen lo mismo: en una casa compartida una habitación es más grande, y en un viaje alguien se queda menos noches. Esos gastos no se pueden anotar tal como fueron. Los miembros tienen que dividirlos a mano o aceptar unos saldos que no son justos.

Esta feature permite anotar un gasto repartido **por porcentajes** (`--porcentajes Ana=50,Bea=30,Carlos=20`) o **por partes** (`--partes Ana=2,Bea=1`: a Ana le toca el doble que a Bea). Los participantes son los miembros que aparecen en la lista. El mensaje de confirmación muestra las partes igual que con el reparto a partes iguales.

## Alcance

- Incluye:
  - Las opciones `--porcentajes` y `--partes` en `gasto anotar`. Solo se usa una a la vez, y nunca junto a `--participantes`.
  - El reparto de los céntimos sobrantes por el mayor resto, con empates resueltos por orden alfabético.
  - La validación de las listas: nombres de miembros, valores enteros mayores que cero y porcentajes que suman 100.
  - Guardar en el gasto el reparto elegido (campo opcional `reparto`). Los ficheros anteriores se siguen leyendo.
  - La ayuda de la CLI y la regla 4 de `docs/domain-model.md` actualizadas.
- No incluye:
  - Repartos por importes fijos (`Ana=12,50`) ni porcentajes con decimales.
  - Participantes con valor 0. Quien no participa no aparece en la lista.
  - Editar el reparto de un gasto ya anotado (un gasto no se edita).
  - Saldos, liquidación, pagos o listado de gastos.

## Requisitos

### R1. Reparto por porcentajes

El sistema DEBE anotar un gasto repartido por porcentajes cuando se indica `--porcentajes`. Cada participante recibe ese porcentaje del importe.

**Escenario:** DADO el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos y sin gastos / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Compra" --importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20` / ENTONCES el código de salida es 0, la salida es `Gasto 1 anotado en "Piso Lavapiés": "Compra", 10,00 €, pagado por Ana. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`, y el gasto 1 queda guardado con participantes `["Ana", "Bea", "Carlos"]`.

**Escenario:** DADO el mismo grupo / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cine" --importe 8 --pagador Bea --porcentajes Bea=100` / ENTONCES el código de salida es 0 y la salida termina en `Partes: Bea 8,00 €.`

### R2. Reparto por partes

El sistema DEBE anotar un gasto repartido por partes cuando se indica `--partes`. Cada participante recibe el importe en proporción a su valor dividido entre la suma de todos los valores.

**Escenario:** DADO el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Hotel" --importe 30,00 --pagador Carlos --partes Ana=2,Bea=1` / ENTONCES el código de salida es 0, la salida es `Gasto 1 anotado en "Piso Lavapiés": "Hotel", 30,00 €, pagado por Carlos. Partes: Ana 20,00 € y Bea 10,00 €.`, y el gasto queda guardado con participantes `["Ana", "Bea"]`. Carlos no tiene parte.

### R3. Céntimos sobrantes por el mayor resto

El sistema DEBE dar a cada participante su parte redondeada hacia abajo y repartir los céntimos que sobran de uno en uno, empezando por quien tenga el mayor resto. Si dos restos empatan, va antes el primero por orden alfabético (reglas 4 y 13). Las partes suman exactamente el importe (regla 5).

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO anoto un gasto de 1,00 € con `--partes Ana=1,Bea=2` / ENTONCES la salida termina en `Partes: Ana 0,33 € y Bea 0,67 €.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO anoto un gasto de 0,10 € con `--porcentajes Carlos=50,Bea=25,Ana=25` / ENTONCES la salida termina en `Partes: Ana 0,03 €, Bea 0,02 € y Carlos 0,05 €.`, porque Ana y Bea empatan en resto y Ana va antes.

**Escenario:** DADO cualquier importe entre 0,01 € y 20,00 € y cualquier lista de 1 a 6 participantes con valores entre 1 y 10 / CUANDO se calculan las partes / ENTONCES suman exactamente el importe.

### R4. Los participantes son los de la lista

El sistema DEBE tomar como participantes exactamente los miembros de la lista de `--porcentajes` o `--partes`. Los nombres se resuelven como los miembros del grupo (sin mayúsculas, tildes ni espacios de sobra) y las partes del mensaje salen por orden alfabético, como en el reparto a partes iguales.

**Escenario:** DADO el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Pan" --importe 3 --pagador ana --partes "béa=1, ana=2"` / ENTONCES el código de salida es 0, la salida termina en `pagado por Ana. Partes: Ana 2,00 € y Bea 1,00 €.`, y el gasto queda guardado con pagador `"Ana"` y participantes `["Bea", "Ana"]`.

### R5. Los porcentajes tienen que sumar 100

El sistema NO DEBE anotar un gasto cuyos porcentajes no sumen exactamente 100. Responde con código 1, un mensaje que dice cuánto suman y sin cambiar el fichero del grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Compra" --importe 10 --pagador Ana --porcentajes Ana=50,Bea=40` / ENTONCES el código de salida es 1, la salida es `Los porcentajes suman 90 % y tienen que sumar 100 %.` y el fichero del grupo no cambia.

**Escenario:** DADO el mismo grupo / CUANDO uso `--porcentajes Ana=60,Bea=30,Carlos=20` / ENTONCES el código de salida es 1 y la salida es `Los porcentajes suman 110 % y tienen que sumar 100 %.`

### R6. Solo valores enteros mayores que cero

El sistema NO DEBE aceptar en `--porcentajes` ni en `--partes` un valor que no sea un número entero mayor que cero. Responde con código 1 y sin cambiar el fichero del grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO uso `--porcentajes Ana=66.5,Bea=33.5` / ENTONCES el código de salida es 1 y la salida es `El valor de Ana en --porcentajes tiene que ser un número entero mayor que cero: "66.5".`

**Escenario:** DADO el mismo grupo / CUANDO uso `--partes Ana=2,Bea=0` / ENTONCES el código de salida es 1 y la salida es `El valor de Bea en --partes tiene que ser un número entero mayor que cero: "0".`

**Escenario:** DADO el mismo grupo / CUANDO uso `--porcentajes Ana=33,5,Bea=66,5` (la coma decimal parte el elemento) / ENTONCES el código de salida es 1 y la salida es `"5" no tiene la forma Miembro=número en --porcentajes.`

**Escenario:** DADO el mismo grupo / CUANDO uso `--partes Ana=99999999999999999999,Bea=1` / ENTONCES el código de salida es 1 y la salida es `El valor de Ana en --partes es demasiado grande.`

### R7. Listas mal escritas

El sistema NO DEBE anotar el gasto si la lista de `--porcentajes` o `--partes` tiene un elemento vacío o sin la forma `Miembro=número`, un nombre que no es miembro del grupo o un miembro repetido. Responde con código 1 y sin cambiar el fichero del grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos / CUANDO uso las listas siguientes / ENTONCES el código de salida es 1 y la salida es la indicada:
- `--partes Ana=1,Dani=1` → `"Dani" no es miembro del grupo "Piso Lavapiés".`
- `--partes Ana=1,ana=2` → `Ana aparece más de una vez en --partes.`
- `--partes Ana=1,,Bea=1` → `Hay un elemento vacío en --partes.`
- `--partes Ana` → `"Ana" no tiene la forma Miembro=número en --partes.`
- `--porcentajes =100` → `"=100" no tiene la forma Miembro=número en --porcentajes.`
- `--porcentajes Ana=` → `"Ana=" no tiene la forma Miembro=número en --porcentajes.`

### R8. Una sola forma de reparto

El sistema NO DEBE aceptar a la vez dos de las opciones `--participantes`, `--porcentajes` y `--partes`. Responde con código 1 y un mensaje de uso, y no cambia el fichero del grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Ana --partes Ana=1,Bea=1 --porcentajes Ana=50,Bea=50` / ENTONCES el código de salida es 1, la salida empieza por `Usa solo una de las opciones --participantes, --porcentajes o --partes.` y contiene `Uso: pnpm cuentas gasto anotar`.

**Escenario:** DADO el mismo grupo / CUANDO combino `--participantes Ana,Bea` con `--partes Ana=1,Bea=1` / ENTONCES el código de salida es 1 con el mismo mensaje.

### R9. El reparto se guarda y los ficheros anteriores se siguen leyendo

El sistema DEBE guardar en un gasto repartido por porcentajes o por partes un campo `reparto` con el tipo y el valor de cada participante. Un gasto sin `reparto` DEBE leerse como reparto a partes iguales. Un `reparto` que no cuadra con el gasto hace el fichero ilegible.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO anoto `--importe 30 --pagador Carlos --partes Ana=2,Bea=1` / ENTONCES el gasto guardado es `{ "id": 1, "concepto": "Hotel", "importeCentimos": 3000, "pagador": "Carlos", "participantes": ["Ana", "Bea"], "reparto": { "tipo": "partes", "valores": { "Ana": 2, "Bea": 1 } } }`.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO anoto un gasto sin `--porcentajes` ni `--partes` / ENTONCES el gasto guardado no tiene el campo `reparto`, igual que hoy.

**Escenario:** DADO un fichero de grupo escrito antes de esta feature, con gastos sin `reparto` / CUANDO anoto un gasto nuevo con `--partes Ana=1,Bea=1` / ENTONCES el código de salida es 0 y los gastos anteriores se conservan sin cambios.

**Escenario:** DADO un fichero cuyo gasto 1 tiene `"reparto": { "tipo": "porcentajes", "valores": { "Ana": 50, "Bea": 40 } }` y participantes `["Ana", "Bea"]` / CUANDO ejecuto `gasto anotar` en ese grupo / ENTONCES el código de salida es 1, la salida empieza por `El grupo "Piso Lavapiés" no se puede leer:` y el fichero no cambia.

### R10. La ayuda muestra las opciones nuevas

El sistema DEBE mostrar en la ayuda que `gasto anotar` acepta `--porcentajes` y `--partes`.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `ayuda` / ENTONCES el código de salida es 0 y la línea de `gasto anotar` contiene `--porcentajes Ana=60,Bea=40` y `--partes Ana=2,Bea=1`.
