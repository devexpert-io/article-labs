---
title: Reparto desigual de gastos - Plan
type: feat
date: 2026-11-29
topic: reparto-desigual
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Reparto desigual de gastos - Plan

## Goal Capsule

- **Objetivo:** un grupo puede anotar un gasto que no se reparte a partes iguales, por porcentajes o por partes, y la parte de cada participante queda fijada con ese reparto.
- **Medio:** un único cálculo por pesos con resto mayor (KTD1), y el reparto guardado junto al gasto solo cuando es desigual (KTD2).
- **Autoridad de producto:** el Product Contract de este plan, aprobado por el usuario el 2026-11-29. Las reglas de `docs/domain-model.md` y el glosario de `CONTEXT.md` siguen vigentes salvo donde este plan las cambia (R11, R12). Si un KTD o una unidad contradice un requisito, gana el requisito.
- **Perfil de ejecución:** un solo PR. Las unidades van en orden de dependencia, U1 → U2 → U3 → U4 → U5.
- **Condiciones de parada:** parar y preguntar si hiciera falta cambiar el resultado de un reparto a partes iguales que ya existe, o el JSON que se guarda para esos gastos (los tests de `tests/gasto-anotar.test.ts` lo comprueban).
- **Bloqueos abiertos:** ninguno.
- **Quién termina:** `ce-work` o una persona, siguiendo este plan. Aún no se implementa nada: el usuario lo pidió así.

---

## Product Contract

> Product Contract preservation: restructured, no scope change: R6 reescrito para llamar "peso" al valor de `--partes`, porque en `CONTEXT.md` "Parte" es el importe que le toca a cada participante (KTD6).

### Summary

`gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20` o `--partes Ana=2,Bea=1`. Los participantes son los nombres de esa lista. El gasto guarda cómo se reparte, y los céntimos sobrantes van a quien tiene la fracción mayor. El mensaje de confirmación es el mismo que con el reparto a partes iguales.

### Problem Frame

Hoy cada gasto se reparte a partes iguales entre sus participantes (regla 4). Muchas veces no es así: una habitación más grande, alguien que solo come la mitad o un gasto que se paga en proporción a los ingresos. Ahora, para anotarlo, hay que calcular las partes a mano y partir el gasto en varios gastos, que es justo lo que la CLI tendría que evitar.

### Key Decisions

- **Los céntimos sobrantes van a quien tiene la fracción mayor y, si empatan, decide el orden alfabético de la regla 13.** Es el reparto en céntimos más cercano al exacto. Con pesos iguales todos empatan, así que el reparto a partes iguales sale igual que hoy. Rige R9 y R10. (session-settled: user-directed — chosen over aplicar siempre el orden alfabético de la regla 4: con pesos desiguales, ese orden puede dar el céntimo a quien menos le corresponde)
- **Los porcentajes son números enteros que suman exactamente 100.** No hay redondeos ocultos y los errores son fáciles de explicar. Los tercios exactos se consiguen con `--partes`. Rige R4 y R5. (session-settled: user-directed — chosen over porcentajes con hasta dos decimales: chocan con la coma que separa los participantes y la suma exacta se complica)
- **El gasto guarda cómo se reparte, no solo quiénes participan.** Las partes se recalculan cada vez que hacen falta (por ejemplo, para los saldos), y con solo la lista de participantes no saldrían. Rige R11.

### Requirements

**Opciones de reparto**

- R1. `gasto anotar` acepta `--porcentajes` y `--partes`. Cada una recibe una lista de entradas `Nombre=número` separadas por comas.
- R2. Los participantes del gasto son exactamente los nombres de la lista. Cada nombre se resuelve como en `--participantes`: se compara sin mayúsculas ni tildes, tiene que ser miembro del grupo, no puede repetirse y no puede estar vacío.
- R3. Solo se puede usar una de `--porcentajes`, `--partes` y `--participantes`. Si se usan dos o más, la orden falla con código 1 y no anota nada. Sin ninguna de las tres, el gasto se reparte a partes iguales entre todos los miembros, igual que hoy (regla 6).
- R4. Cada porcentaje es un número entero mayor que cero. Un valor con decimales (`33,5`), un cero, un negativo o un texto que no es un número hace fallar la orden con código 1.
- R5. Los porcentajes tienen que sumar exactamente 100. Si no, la orden falla con código 1 y el mensaje dice cuánto suman.
- R6. Cada valor de `--partes` es un peso entero mayor que cero e indica cuánto le toca a cada uno frente a los demás: con `Ana=2,Bea=1`, a Ana le toca el doble que a Bea.
- R7. Una entrada sin `=`, sin nombre o sin número hace fallar la orden con código 1 y el mensaje dice qué entrada está mal.
- R8. El pagador no tiene que aparecer en la lista, igual que ahora con `--participantes`.

**Cálculo de las partes**

- R9. A cada participante le corresponde el importe multiplicado por su peso y dividido por la suma de los pesos. El peso es su porcentaje o su parte. Primero cada uno recibe ese valor redondeado hacia abajo, en céntimos.
- R10. Los céntimos que sobran se dan de uno en uno, empezando por quien tiene la fracción descartada mayor. Si empatan, decide el orden alfabético de la regla 13. Así las partes suman el importe (regla 5) y nadie recibe más de un céntimo por encima de lo exacto.

**Datos y reglas del dominio**

- R11. El gasto guardado conserva su forma de reparto y los pesos de cada participante. Un gasto de un fichero creado antes, que no tiene ese dato, se lee como reparto a partes iguales entre sus participantes.
- R12. `docs/domain-model.md` y `CONTEXT.md` recogen las tres formas de reparto y el criterio de céntimos de R10. Ese criterio reemplaza el de la regla 4 para todos los gastos, sin cambiar el resultado de los repartos a partes iguales.

**Confirmación y ayuda**

- R13. El mensaje de confirmación tiene el mismo formato que con el reparto a partes iguales: el identificador, el grupo, el concepto, el importe, el pagador y `Partes:` con cada participante y su importe, en orden alfabético. No dice qué forma de reparto se ha usado.
- R14. El uso de `gasto anotar` que muestran la ayuda y los errores de uso incluye `--porcentajes` y `--partes`.

### Acceptance Examples

Todos en un grupo con los miembros Ana, Bea y Carlos, con Ana como pagadora.

- AE1. **Covers R1, R5, R13.** `--importe 10,00 --porcentajes Ana=50,Bea=30,Carlos=20` → `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €`.
- AE2. **Covers R6, R9, R10.** `--importe 10,00 --partes Ana=2,Bea=1` → Ana 6,67 € y Bea 3,33 €. Carlos no participa.
- AE3. **Covers R10.** `--importe 10,00 --partes Ana=1,Bea=2` → Ana 3,33 € y Bea 6,67 €. El céntimo va a Bea, que tiene la fracción mayor, y no a Ana por orden alfabético.
- AE4. **Covers R10.** `--importe 0,05 --partes Ana=1,Bea=1,Carlos=2` → Ana 0,01 €, Bea 0,01 € y Carlos 0,03 €.
- AE5. **Covers R10, R12.** `--importe 10,00 --partes Ana=1,Bea=1,Carlos=1` → Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, lo mismo que el reparto a partes iguales de hoy.
- AE6. **Covers R4, R7.** `--porcentajes Ana=33.5,Bea=66.5` y `--porcentajes Ana=33,5,Bea=66,5` → las dos fallan con código 1 y no anotan nada. En la segunda, la coma separa entradas, así que `5` es una entrada sin `=`.
- AE7. **Covers R5.** `--porcentajes Ana=50,Bea=30` → falla con código 1 y el mensaje dice que los porcentajes suman 80.
- AE8. **Covers R3.** `--partes Ana=2,Bea=1 --participantes Ana,Bea` → falla con código 1 y no anota nada.
- AE9. **Covers R2.** `--partes ana=2,Ángel=1` en un grupo sin Ángel → falla con código 1: "Ángel" no es miembro del grupo. `--partes Ana=1,ana=2` → falla porque Ana aparece dos veces.
- AE10. **Covers R4, R6.** `--partes Ana=0,Bea=1` → falla con código 1.
- AE11. **Covers R2, R9.** `--porcentajes Bea=100` → Bea 10,00 €. Ana paga, pero no le toca parte.
- AE12. **Covers R11.** Un grupo guardado antes de este cambio, con gastos que solo tienen `participantes`, se sigue leyendo y sus partes no cambian.

### Scope Boundaries

- Importes fijos por persona (`--importes Ana=12,50,Bea=7,50`): queda para más adelante.
- Porcentajes con decimales: no se admiten (ver Key Decisions).
- Mezclar `--participantes` con pesos, o dar un peso por defecto a los que no aparecen en la lista: no se hace. La lista define a los participantes.
- Mostrar en el mensaje de confirmación la forma de reparto o los pesos: no se hace (R13).
- Editar el reparto de un gasto ya anotado: no se hace. Se mantiene la regla del dominio de que un gasto no se edita.

### Outstanding Questions

**Deferred to Implementation**

- El texto exacto de cada mensaje de error de R3 a R7. Tiene que seguir el estilo de los mensajes actuales de `src/dominio/gasto.ts`, y para R5 y R7 incluir la suma o la entrada que falla.

El formato guardado y su validación al leer, que estaban pendientes, quedan resueltos en KTD2 y U3.

### Sources / Research

- `src/dominio/gasto.ts`: `repartirIgual`, `anotarGasto` y `resolverParticipantes`. Hoy se guardan solo los participantes y las partes se recalculan.
- `src/ordenes/gasto-anotar.ts`: lectura de opciones, `USO_GASTO_ANOTAR` y el formato del mensaje de confirmación.
- `src/argumentos.ts`: `leerArgumentos` rechaza las opciones que no conoce y las repetidas.
- `ARCHITECTURE.md`, sección Datos: formato del fichero del grupo y compatibilidad con ficheros antiguos.
- `docs/domain-model.md`: reglas 4, 5, 6, 7 y 13.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Un solo cálculo por pesos, con BigInt dentro.** Una función pura de `src/dominio/gasto.ts` reparte un importe entre participantes con pesos enteros. Usa resto mayor: cada uno recibe `importe × peso / suma` redondeado hacia abajo, y los céntimos que sobran van de uno en uno a los mayores restos `(importe × peso) mod suma`. Si empatan, decide `compararNombres`. Devuelve las partes en orden alfabético. Los productos se calculan con `BigInt` porque `importe × peso` puede pasar de `Number.MAX_SAFE_INTEGER`; el resultado vuelve a `number`, porque cada parte es como mucho el importe. `repartirIgual` se mantiene como envoltorio con todos los pesos a 1, así que con pesos iguales el resultado es el de hoy. Cumple R9, R10 y R12, y aplica la decisión session-settled de los céntimos sobrantes (Key Decisions, Governs R9, R10).
- KTD2. **Formato guardado: dos campos opcionales y planos en el gasto.** Un gasto desigual añade `reparto: "porcentajes" | "partes"` y `pesos: number[]`, en el mismo orden que `participantes`. Un gasto a partes iguales no lleva ninguno de los dos y se guarda exactamente como ahora. Así los ficheros antiguos siguen siendo válidos sin migrar nada y los tests actuales, que comparan el JSON exacto, no cambian. Se descartó un mapa `{ nombre: peso }` porque repetiría los nombres que ya están en `participantes` y obligaría a validar dos fuentes. Cumple R11.
- KTD3. **Un único punto de entrada para obtener las partes de un gasto guardado.** Una función pura, por ejemplo `partesDelGasto(gasto)`, elige entre pesos guardados y pesos 1. La usa la orden para el mensaje y la podrán usar los saldos más adelante. Ninguna capa vuelve a llamar a `repartirIgual` directamente con `gasto.participantes`. Cumple R11 y R13.
- KTD4. **La orden separa la lista y el dominio la interpreta.** La orden divide el valor de la opción por comas, igual que hace hoy con `--participantes`, y pasa las entradas en crudo. `anotarGasto` recibe la forma y las entradas, separa `Nombre=número`, resuelve los nombres reutilizando `resolverParticipantes`, valida que los números sean enteros y, en porcentajes, que sumen 100. Los mensajes de error en español salen del dominio, como los de ahora. Cumple R2, R4, R5, R6 y R7.
- KTD5. **La exclusión entre opciones es un error de uso de la orden.** Se comprueba al leer las opciones, antes de abrir el grupo, y responde con `falloDeUso`, que añade la línea `Uso:`. Cumple R3.
- KTD6. **Al valor de `--partes` se le llama "peso" en el código y en los documentos.** En `CONTEXT.md`, "Parte" ya es el importe que le toca a un participante, y el tipo `Parte` del código significa lo mismo. La opción de la CLI sigue siendo `--partes` porque la eligió el usuario. Se añade la entrada "Peso" al glosario.

### High-Level Technical Design

Por dónde pasa un `gasto anotar` con reparto desigual. Es una guía: la prosa de los KTD y de las unidades manda.

```mermaid
flowchart LR
  A["gasto-anotar.ts<br/>lee opciones, exclusión (KTD5),<br/>divide la lista por comas"] --> B["anotarGasto<br/>Nombre=número, nombres, enteros, suma 100 (KTD4)"]
  B --> C["Gasto<br/>participantes + reparto + pesos (KTD2)"]
  C --> D["almacen.ts<br/>guardar / validar al leer"]
  C --> E["partesDelGasto (KTD3)"]
  E --> F["repartir por pesos<br/>resto mayor, empate alfabético (KTD1)"]
  F --> G["mensaje: Partes: Ana 5,00 €, ..."]
```

### Assumptions

- Se acepta un número escrito con ceros a la izquierda (`Ana=05` vale 5) y con espacios alrededor del nombre o del número (`Ana = 50`), por coherencia con `--participantes`, que ya recorta espacios.
- Un peso tiene que ser un entero seguro de JavaScript. Si no lo es, se responde con el mismo error de número no válido de R4 y R6, y no con un mensaje aparte.

---

## Implementation Units

### U1. Cálculo de partes por pesos

- **Goal:** repartir un importe en céntimos entre participantes con pesos enteros, con el redondeo de R10, y obtener las partes de cualquier gasto guardado.
- **Requirements:** R9, R10, R12, y R11 en su parte de lectura. Aplica KTD1 y KTD3.
- **Dependencies:** ninguna.
- **Files:** `src/dominio/gasto.ts`, `tests/gasto.test.ts`.
- **Approach:**
  1. Añadir al tipo `Gasto` los campos opcionales `reparto` y `pesos` (KTD2).
  2. Añadir la función de reparto por pesos (KTD1) y convertir `repartirIgual` en un envoltorio con todos los pesos a 1.
  3. Añadir `partesDelGasto(gasto)` (KTD3).
  4. Actualizar el comentario de cabecera del módulo con las reglas que cubre.
- **Execution note:** escribir primero los tests nuevos del cálculo. Los tests actuales de `repartirIgual` deben seguir pasando sin tocarlos.
- **Patterns to follow:** `repartirIgual` y `compararNombres` en `src/dominio/gasto.ts`. Las propiedades del bloque actual de `tests/gasto.test.ts` ("las partes suman el importe" para varios importes y números de participantes).
- **Test scenarios:**
  - Covers AE1. 1000 céntimos con pesos 50/30/20 para Ana, Bea y Carlos dan 500/300/200.
  - Covers AE2. 1000 con Ana=2 y Bea=1 dan Ana 667 y Bea 333.
  - Covers AE3. 1000 con Ana=1 y Bea=2 dan Ana 333 y Bea 667: el céntimo va al resto mayor, no al primero por orden alfabético.
  - Covers AE4. 5 con Ana=1, Bea=1 y Carlos=2 dan 1/1/3.
  - Covers AE5. 1000 con tres pesos iguales a 1 dan 334/333/333, lo mismo que `repartirIgual`.
  - Empate de restos entre nombres con tilde y mayúsculas (`Ángel`, `Bea`, `carlos`): el céntimo sigue el orden de la regla 13.
  - Propiedad: con varios importes y combinaciones de pesos, las partes suman el importe, y ninguna se aleja del valor exacto `importe × peso / suma` en un céntimo o más.
  - Pesos enormes (por ejemplo 10¹⁵ y 1) con un importe grande dan partes exactas que suman el importe, sin pérdida de precisión.
  - Un solo participante con cualquier peso recibe todo el importe.
  - El orden de salida es alfabético aunque los participantes entren en otro orden.
  - `partesDelGasto` de un gasto sin `reparto` devuelve lo mismo que `repartirIgual(importe, participantes)`, y de un gasto con `reparto` y `pesos` usa esos pesos.
- **Verification:** los tests nuevos y los de `repartirIgual` pasan, y `pnpm typecheck` no da errores.

### U2. Anotar un gasto con porcentajes o partes

- **Goal:** que `anotarGasto` acepte una forma de reparto con sus entradas, las valide y devuelva el gasto con `participantes`, `reparto` y `pesos`.
- **Requirements:** R2, R4, R5, R6, R7, R8. Aplica KTD4 y la decisión session-settled de los porcentajes (Key Decisions, Governs R4, R5).
- **Dependencies:** U1.
- **Files:** `src/dominio/gasto.ts`, `tests/gasto.test.ts`.
- **Approach:**
  1. Ampliar `DatosDelGasto` con un reparto opcional: forma (`porcentajes` o `partes`) y entradas en crudo. Se puede pasar `participantes` o el reparto, nunca los dos (la orden lo garantiza con KTD5).
  2. Por cada entrada, separar en el primer `=`, recortar espacios y comprobar que hay nombre y número (R7).
  3. Resolver los nombres con `resolverParticipantes`, que ya da los errores de nombre vacío, no miembro y repetido (R2).
  4. Validar cada número como entero seguro mayor que cero (R4, R6) y, en porcentajes, que sumen 100, diciendo cuánto suman si no (R5).
  5. Validar el reparto después del pagador, para que el orden de los errores siga siendo el de hoy.
- **Patterns to follow:** `resolverParticipantes` y el tipo `{ ok: false; error }` de `src/dominio/gasto.ts`. Los mensajes de error con el nombre entre comillas, como `"Dani" no es miembro del grupo "..."`.
- **Test scenarios:**
  - Porcentajes 50/30/20 válidos: el gasto lleva `reparto: "porcentajes"`, `pesos: [50, 30, 20]` y los participantes con el nombre guardado en el grupo.
  - Partes `ana=2,Bea=1`: el nombre se resuelve a `Ana` y Carlos no participa.
  - Covers AE6. `33.5` falla por número no válido, y la entrada `5` (sin `=`) falla por entrada mal escrita.
  - Covers AE7. Porcentajes 50 y 30 fallan, y el mensaje contiene "80".
  - Porcentajes que suman 120 fallan, y el mensaje contiene "120".
  - Covers AE9. Un nombre que no es miembro falla con el mismo mensaje que da `--participantes`, y un nombre repetido (`Ana=1,ana=2`) falla por repetido.
  - Covers AE10. Un peso igual a 0 falla, y también un negativo (`-1`) y un texto (`dos`).
  - Las entradas `=5`, `Ana=` y `Ana` fallan por entrada mal escrita, y el mensaje cita la entrada.
  - Covers AE11. `Bea=100` con Ana como pagadora es válido: Bea es la única participante.
  - Un peso mayor que `Number.MAX_SAFE_INTEGER` falla por número no válido.
  - Un error en el reparto no cambia el grupo que se pasa (la función sigue siendo pura).
- **Verification:** los tests nuevos de `anotarGasto` pasan y los actuales no cambian.

### U3. Guardar y leer los gastos con reparto desigual

- **Goal:** que el almacén acepte y valide los campos `reparto` y `pesos`, y siga leyendo los ficheros antiguos como reparto a partes iguales.
- **Requirements:** R11. Aplica KTD2.
- **Dependencies:** U1.
- **Files:** `src/almacen.ts`, `tests/gasto-anotar.test.ts`.
- **Approach:**
  1. Ampliar `problemaDelGasto`. Si no hay ni `reparto` ni `pesos`, el gasto es válido como hoy.
  2. Si hay uno de los dos, tienen que estar ambos, y `reparto` tiene que ser `"porcentajes"` o `"partes"`.
  3. `pesos` tiene que ser una lista de enteros seguros mayores que cero con la misma longitud que `participantes`. Si `reparto` es `"porcentajes"`, la suma tiene que ser 100.
  4. Los problemas devuelven `ilegible` con un motivo en español, siguiendo el patrón actual.
  5. `guardarGrupo` no cambia, porque serializa el gasto tal cual.
- **Patterns to follow:** `problemaDelGasto` en `src/almacen.ts` y la tabla `it.each` del "escenario 12" de `tests/gasto-anotar.test.ts`.
- **Test scenarios:**
  - Covers AE12. Un fichero con gastos que solo tienen `participantes` se sigue leyendo, y un gasto nuevo se añade sin cambiar los anteriores (el "escenario 10" ya lo cubre y debe seguir pasando).
  - Casos nuevos del "escenario 12", cada uno ilegible y con el fichero intacto: `pesos` sin `reparto`, `reparto` sin `pesos`, un `reparto` desconocido, una longitud de `pesos` distinta de la de `participantes`, un peso 0 o con decimales, y `"porcentajes"` cuyos pesos no suman 100.
  - Un gasto desigual guardado por `gasto anotar` se vuelve a leer al anotar el siguiente gasto sin problemas (escenario de integración por `ejecutar`).
- **Verification:** los tests nuevos del almacén pasan. El JSON de un gasto a partes iguales es igual byte a byte que antes (los "escenarios 1 y 10" no cambian).

### U4. Opciones `--porcentajes` y `--partes` en la orden

- **Goal:** que `gasto anotar` lea las dos opciones nuevas, rechace las combinaciones, anote el gasto y confirme las partes con el formato de siempre.
- **Requirements:** R1, R3, R13, R14. Aplica KTD3 y KTD5.
- **Dependencies:** U2, U3.
- **Files:** `src/ordenes/gasto-anotar.ts`, `src/cli.ts`, `tests/gasto-anotar.test.ts`, `tests/cli.test.ts`.
- **Approach:**
  1. Añadir `porcentajes` y `partes` a las opciones permitidas de `leerArgumentos`.
  2. Si aparecen dos o más de `--porcentajes`, `--partes` y `--participantes`, responder con `falloDeUso` antes de leer el grupo (KTD5).
  3. Dividir el valor por comas y pasarlo a `anotarGasto` con su forma (KTD4).
  4. Construir el mensaje con `partesDelGasto(gasto)` en lugar de `repartirIgual` (KTD3).
  5. Actualizar `USO_GASTO_ANOTAR`, por ejemplo `[--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`, y la descripción de la fila en `src/cli.ts`, que ya no puede decir "a partes iguales".
- **Patterns to follow:** el bloque actual de `gastoAnotar` para `--participantes` y la redacción de los escenarios en `tests/gasto-anotar.test.ts`, que comparan la salida completa con `toEqual`.
- **Test scenarios:**
  - Covers AE1. `--importe 10,00 --porcentajes Ana=50,Bea=30,Carlos=20` da código 0 y exactamente `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Ana. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`, y el JSON guardado lleva `reparto` y `pesos`.
  - Covers AE2, AE3. `--partes Ana=2,Bea=1` confirma Ana 6,67 € y Bea 3,33 €, y `--partes Ana=1,Bea=2` confirma Ana 3,33 € y Bea 6,67 €.
  - Las partes salen en orden alfabético aunque la lista venga en otro orden (`--partes Carlos=1,Ana=1`).
  - Covers AE8. `--partes ... --participantes ...` da código 1 y un mensaje con la línea `Uso:`, y el fichero del grupo no cambia. Lo mismo con `--porcentajes ... --partes ...`.
  - `--porcentajes` y `--partes` repetidas dan el error actual de opción repetida.
  - Covers AE7. Una suma de porcentajes de 80 da código 1, el mensaje contiene "80" y el fichero no cambia.
  - Covers AE11. `--pagador Ana --porcentajes Bea=100` confirma solo la parte de Bea.
  - La ayuda (`tests/cli.test.ts`) contiene el uso nuevo, con `--porcentajes` y `--partes`. El test actual que espera el uso antiguo se actualiza.
- **Verification:** `pnpm test` pasa entero, y `pnpm cuentas ayuda` muestra el uso nuevo, probado a mano con `CUENTAS_DIR` apuntando a una carpeta temporal.

### U5. Reglas del dominio, glosario y arquitectura

- **Goal:** que los documentos digan lo mismo que el código.
- **Requirements:** R12. Aplica KTD2 y KTD6.
- **Dependencies:** U1 a U4, para que los documentos describan lo que se ha construido.
- **Files:** `docs/domain-model.md`, `CONTEXT.md`, `ARCHITECTURE.md`.
- **Approach:**
  1. En `docs/domain-model.md`, reescribir la regla 4 con las tres formas de reparto (partes iguales, porcentajes y partes) y el criterio de céntimos de R10. Añadir reglas nuevas, numeradas a partir de la 14 para no cambiar las referencias que ya existen, para los porcentajes enteros que suman 100 y los pesos enteros mayores que cero.
  2. En el mismo documento, actualizar la regla 13 para que hable del desempate de los céntimos sobrantes, añadir los ejemplos AE1 y AE3 a Important Scenarios, y ajustar en Edge Cases el "nadie recibe más de un céntimo de más".
  3. En `CONTEXT.md`, añadir "Peso" y "Reparto" (la forma: partes iguales, porcentajes o partes) y matizar "Céntimos sobrantes".
  4. En `ARCHITECTURE.md`, sección Datos, describir los campos opcionales `reparto` y `pesos` y cambiar "se recalculan con `repartirIgual`" por la función de KTD3. Actualizar también la línea de capas que describe `gasto.ts`.
- **Test expectation:** ninguna, porque solo cambian documentos. Las reglas que describen ya las prueban U1 a U4.
- **Verification:** ninguna regla ni ningún documento contradice R9 a R13, y ningún texto sigue diciendo que todos los gastos se reparten a partes iguales.

---

## Verification Contract

| Comprobación | Cuándo | Qué demuestra |
|---|---|---|
| `pnpm typecheck` | después de cada unidad | TypeScript estricto sin errores |
| `pnpm test` | después de U1 a U4 | los tests nuevos y los actuales pasan, con los de reparto a partes iguales sin cambios salvo el uso en `tests/cli.test.ts` |
| `pnpm cuentas ayuda` y un `gasto anotar` con `--porcentajes` y otro con `--partes`, con `CUENTAS_DIR` en una carpeta temporal | después de U4 | la CLI real confirma las partes de AE1 y AE3 |

Todos los tests usan una carpeta temporal en `CUENTAS_DIR`, nunca la `.cuentas/` del repo, y prueban la CLI a través de `ejecutar`.

---

## Definition of Done

- R1 a R14 se cumplen, y cada uno de AE1 a AE12 tiene al menos un test que lo comprueba (U1 a U4).
- Los tests actuales de reparto a partes iguales pasan sin cambios, y también el JSON guardado de esos gastos. El único test que se edita es el del uso en `tests/cli.test.ts`.
- `pnpm typecheck` y `pnpm test` pasan.
- `docs/domain-model.md`, `CONTEXT.md` y `ARCHITECTURE.md` están actualizados (U5).
- No quedan en el diff ni código de intentos descartados ni llamadas directas a `repartirIgual` con `gasto.participantes` fuera de la función de KTD3.
