> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 7 ficheros, 183 tests aprobados. R1–R12 cubiertos por tests en tests/gasto.test.ts, tests/gasto-anotar.test.ts y tests/cli.test.ts. R13 comprobado en docs/domain-model.md (reglas 4, 14 y 15 y el escenario del alquiler), CONTEXT.md (Reparto) y ARCHITECTURE.md (campo reparto). El uso nuevo en los errores de uso (R12) se comprobó a mano con CUENTAS_DIR temporal; los tests solo comprueban que aparece la línea "Uso:".

# Reparto desigual de un gasto

## Por qué

Hoy `gasto anotar` solo reparte un gasto a partes iguales entre sus participantes (regla 4 de `docs/domain-model.md`). En un grupo real no siempre es así. En una casa compartida, la habitación grande paga más alquiler. En un viaje, quien va con su pareja paga por dos. Ahora mismo, un miembro que quiere anotar un gasto así tiene que partirlo a mano en varios gastos, y aun así no puede expresar un "70 % / 30 %" o un "el doble que". Esta feature permite anotar un gasto repartido por porcentajes o por partes, y deja que la CLI calcule la parte de cada participante en céntimos exactos.

## Alcance

- Incluye:
  - La opción `--porcentajes Ana=50,Bea=30,Carlos=20` de `gasto anotar`.
  - La opción `--partes Ana=2,Bea=1` de `gasto anotar`.
  - El reparto de los céntimos sobrantes por mayor resto.
  - La validación de las listas y la exclusividad entre `--participantes`, `--porcentajes` y `--partes`.
  - Guardar el reparto en el gasto y seguir leyendo los ficheros anteriores.
  - La ayuda y la documentación del dominio.
- No incluye:
  - Porcentajes o partes con decimales.
  - Repartos por importes fijos (`Ana=12,50`).
  - Editar el reparto de un gasto ya anotado. Un gasto no se edita.
  - Órdenes nuevas (listar gastos, saldos, liquidación).
  - Cambios en el reparto a partes iguales, ni en sus mensajes ni en su formato guardado.

Todos los escenarios parten del grupo "Piso Lavapiés", con los miembros Ana, Bea y Carlos y sin gastos, salvo que se diga otra cosa. Las órdenes se escriben sin el prefijo `pnpm cuentas`.

## Requisitos

### R1. Reparto por porcentajes

El sistema DEBE anotar un gasto con `--porcentajes`. Cada participante de la lista tiene una parte proporcional a su porcentaje.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Carlos --porcentajes Ana=50,Bea=30,Carlos=20` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`

### R2. Reparto por partes

El sistema DEBE anotar un gasto con `--partes`. Cada participante tiene una parte proporcional a su número de partes respecto al total de partes de la lista.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Alquiler" --importe 30,00 --pagador Ana --partes Ana=2,Bea=1` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Piso Lavapiés": "Alquiler", 30,00 €, pagado por Ana. Partes: Ana 20,00 € y Bea 10,00 €.`

### R3. Céntimos sobrantes por mayor resto

El sistema DEBE calcular cada parte redondeando hacia abajo al céntimo. Los céntimos que sobran se dan de uno en uno a los participantes que más han perdido al redondear. Si dos participantes empatan, va antes el primero por orden alfabético, sin distinguir mayúsculas ni tildes (regla 13). Las partes suman exactamente el importe (regla 5).

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Pan" --importe 1,00 --pagador Ana --partes Ana=1,Bea=2` / ENTONCES la salida termina en `Partes: Ana 0,33 € y Bea 0,67 €.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,01 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20` / ENTONCES la salida termina en `Partes: Ana 5,01 €, Bea 3,00 € y Carlos 2,00 €.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Fruta" --importe 1,00 --pagador Ana --partes Carlos=1,Bea=1,Ana=1` / ENTONCES la salida termina en `Partes: Ana 0,34 €, Bea 0,33 € y Carlos 0,33 €.`

**Escenario:** DADO cualquier importe entre 0,01 € y 20,00 € y cualquier lista de 1 a 6 participantes con partes entre 1 y 10 / CUANDO se calculan las partes / ENTONCES suman exactamente el importe.

### R4. Los participantes son los de la lista

El sistema DEBE tomar como participantes exactamente a los miembros que aparecen en `--porcentajes` o en `--partes`. El pagador puede no estar en la lista. En ese caso paga, pero no le toca parte.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Taxi" --importe 20,00 --pagador Carlos --partes Ana=3,Bea=1` / ENTONCES el código de salida es 0, la salida termina en `Partes: Ana 15,00 € y Bea 5,00 €.` y el gasto guardado tiene `pagador` "Carlos" y `participantes` `["Ana", "Bea"]`.

### R5. Nombres resueltos y partes en orden alfabético

El sistema DEBE resolver los nombres de la lista como los del grupo, igual que con `--participantes`: sin distinguir mayúsculas, tildes ni espacios de sobra. El mensaje de confirmación DEBE mostrar las partes con el mismo formato que el reparto a partes iguales, por orden alfabético.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Luz" --importe 40 --pagador bea --partes "carlos=1, ána=3"` / ENTONCES el código de salida es 0, la salida es `Gasto 1 anotado en "Piso Lavapiés": "Luz", 40,00 €, pagado por Bea. Partes: Ana 30,00 € y Carlos 10,00 €.` y el gasto guardado tiene `participantes` `["Carlos", "Ana"]`.

### R6. Los porcentajes suman 100

El sistema NO DEBE anotar un gasto cuyos porcentajes no sumen exactamente 100. Responde con código 1, un mensaje con la suma y sin cambiar el fichero del grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Ana --porcentajes Ana=50,Bea=40` / ENTONCES el código de salida es 1, la salida es `Los porcentajes suman 90 % y tienen que sumar 100 %.` y el fichero del grupo no cambia.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto la misma orden con `--porcentajes Ana=60,Bea=50` / ENTONCES el código de salida es 1 y la salida es `Los porcentajes suman 110 % y tienen que sumar 100 %.`

### R7. Solo enteros mayores que cero

El sistema NO DEBE aceptar un porcentaje o un número de partes que no sea un número entero mayor que cero. Esto incluye decimales, el 0, texto, un valor vacío o un número mayor que el entero más grande que se guarda sin perder precisión (9007199254740991). Responde con código 1 y sin cambiar el fichero del grupo. Los mensajes son:

- `El porcentaje de <miembro> tiene que ser un número entero mayor que cero, no "<valor>".`
- `Las partes de <miembro> tienen que ser un número entero mayor que cero, no "<valor>".`

En el mensaje, `<miembro>` es el nombre tal como está guardado en el grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Ana --porcentajes Ana=33,5,Bea=66,5` / ENTONCES el código de salida es 1 y el fichero del grupo no cambia. La coma separa los elementos de la lista, así que `5` llega como un elemento sin `=` y se rechaza con el mensaje de R8: `A "5" le falta el valor en --porcentajes. Escríbelo así: 5=50.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Ana --porcentajes Ana=33.5,Bea=66.5` / ENTONCES el código de salida es 1, la salida es `El porcentaje de Ana tiene que ser un número entero mayor que cero, no "33.5".` y el fichero del grupo no cambia.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Ana --partes Ana=2,Bea=0` / ENTONCES el código de salida es 1 y la salida es `Las partes de Bea tienen que ser un número entero mayor que cero, no "0".`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar` con `--partes Ana=dos,Bea=1`, con `--partes Ana=,Bea=1`, con `--partes Ana=-1,Bea=1` o con `--partes Ana=9007199254740992,Bea=1` / ENTONCES el código de salida es 1 y la salida es `Las partes de Ana tienen que ser un número entero mayor que cero, no "<valor escrito>".`, con `dos`, ``, `-1` o `9007199254740992` como valor.

### R8. Formato de cada elemento de la lista

El sistema NO DEBE aceptar una lista de `--porcentajes` o de `--partes` con un elemento mal formado. Responde con código 1 y sin cambiar el fichero del grupo. Los elementos se comprueban por orden y se informa del primer error. En cada elemento se mira, por este orden, el `=`, el nombre vacío, que sea miembro, que no esté repetido y el valor (R7). La suma de los porcentajes (R6) se comprueba al final.

- Un elemento sin `=`: `A "Ana" le falta el valor en --porcentajes. Escríbelo así: Ana=50.` (o `en --partes. Escríbelo así: Ana=2.`).
- Un nombre vacío, por ejemplo `=50` o `Ana=50,,Bea=50`: `Hay un nombre vacío en la lista de participantes.`
- Un nombre que no es miembro: `"Dani" no es miembro del grupo "Piso Lavapiés".`
- Un miembro repetido: `Ana aparece más de una vez entre los participantes.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Ana --porcentajes Ana,Bea=100` / ENTONCES el código de salida es 1 y la salida es `A "Ana" le falta el valor en --porcentajes. Escríbelo así: Ana=50.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Ana --partes Bea,Ana=1` / ENTONCES el código de salida es 1 y la salida es `A "Bea" le falta el valor en --partes. Escríbelo así: Bea=2.`

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar` con `--partes Ana=1,Dani=1`, con `--partes Ana=1,ana=2` o con `--partes =1,Bea=1` / ENTONCES el código de salida es 1 y la salida es, respectivamente, `"Dani" no es miembro del grupo "Piso Lavapiés".`, `Ana aparece más de una vez entre los participantes.` y `Hay un nombre vacío en la lista de participantes.`, y el fichero del grupo no cambia.

### R9. Una sola forma de elegir participantes

El sistema NO DEBE aceptar a la vez dos o más de las opciones `--participantes`, `--porcentajes` y `--partes`. Responde con código 1, el mensaje `Usa solo una de estas opciones: --participantes, --porcentajes o --partes.` seguido del uso de la orden, y sin cambiar el fichero del grupo.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Ana --participantes Ana,Bea --partes Ana=2,Bea=1` / ENTONCES el código de salida es 1, la salida empieza por `Usa solo una de estas opciones: --participantes, --porcentajes o --partes.`, contiene `Uso: pnpm cuentas gasto anotar` y el fichero del grupo no cambia.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto la misma orden con `--porcentajes Ana=50,Bea=50 --partes Ana=1,Bea=1` / ENTONCES el código de salida es 1 y la salida empieza por el mismo mensaje.

### R10. El reparto se guarda en el gasto

El sistema DEBE guardar en el gasto anotado con `--porcentajes` o `--partes` un campo `reparto` con el tipo y el valor de cada participante, además de `participantes`. Un gasto a partes iguales NO DEBE llevar el campo `reparto`, y se guarda igual que hasta ahora.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Alquiler" --importe 30 --pagador Ana --partes Ana=2,Bea=1` y después `gasto anotar "Piso Lavapiés" "Pan" --importe 3 --pagador Bea` / ENTONCES `gastos` en `piso-lavapies.json` es `[{ "id": 1, "concepto": "Alquiler", "importeCentimos": 3000, "pagador": "Ana", "participantes": ["Ana", "Bea"], "reparto": { "tipo": "partes", "valores": { "Ana": 2, "Bea": 1 } } }, { "id": 2, "concepto": "Pan", "importeCentimos": 300, "pagador": "Bea", "participantes": ["Ana", "Bea", "Carlos"] }]`.

**Escenario:** DADO el grupo "Piso Lavapiés" / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Carlos --porcentajes Ana=50,Bea=30,Carlos=20` / ENTONCES el gasto guardado tiene `"reparto": { "tipo": "porcentajes", "valores": { "Ana": 50, "Bea": 30, "Carlos": 20 } }`.

### R11. Compatibilidad con los ficheros guardados

El sistema DEBE leer un gasto guardado sin `reparto` como un reparto a partes iguales. El sistema NO DEBE aceptar un `reparto` guardado imposible: el grupo se trata como ilegible. Es imposible un tipo desconocido, unos valores que no coinciden exactamente con los participantes, un valor que no es un entero mayor que cero o unos porcentajes que no suman 100.

**Escenario:** DADO un `piso-lavapies.json` con un gasto anterior a esta feature, `{ "id": 1, "concepto": "Pan", "importeCentimos": 300, "pagador": "Ana", "participantes": ["Ana", "Bea"] }` / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Luz" --importe 40 --pagador Bea --partes Ana=3,Carlos=1` / ENTONCES el código de salida es 0, la salida empieza por `Gasto 2 anotado` y el gasto 1 sigue guardado igual, sin `reparto`.

**Escenario:** DADO un `piso-lavapies.json` con un gasto cuyo `reparto` es `{ "tipo": "partes", "valores": { "Ana": 2, "Dani": 1 } }` y cuyos `participantes` son `["Ana", "Bea"]` / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Ana` / ENTONCES el código de salida es 1, la salida empieza por `El grupo "Piso Lavapiés" no se puede leer: ` y el fichero no cambia. Pasa lo mismo con `"tipo": "pesos"`, con un valor `0` o `1.5` y con `"tipo": "porcentajes"` cuyos valores suman 90.

### R12. La ayuda muestra las opciones nuevas

El sistema DEBE mostrar en `ayuda`, y en el uso que acompaña a los errores de uso de `gasto anotar`, las opciones `--porcentajes` y `--partes`.

**Escenario:** DADO cualquier carpeta de datos / CUANDO ejecuto `ayuda` / ENTONCES la salida contiene `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]` y la descripción `anota un gasto a partes iguales, por porcentajes o por partes`.

### R13. La documentación del dominio describe el reparto desigual

La documentación DEBE recoger las reglas nuevas, de modo que `docs/domain-model.md`, `CONTEXT.md` y `ARCHITECTURE.md` no contradigan lo que hace la CLI.

**Escenario:** DADO el repositorio tras la feature / CUANDO leo `docs/domain-model.md` / ENTONCES:
- La regla 4 dice que el reparto a partes iguales es el que se usa por defecto.
- Hay una regla nueva para el reparto por porcentajes y por partes, con el ejemplo de 1,00 € con `Ana=1,Bea=2` (0,33 € y 0,67 €).
- Hay una regla nueva para los valores válidos (enteros mayores que cero y porcentajes que suman 100).

`CONTEXT.md` define el término `Reparto`, y `ARCHITECTURE.md` describe el campo `reparto` del gasto guardado.
