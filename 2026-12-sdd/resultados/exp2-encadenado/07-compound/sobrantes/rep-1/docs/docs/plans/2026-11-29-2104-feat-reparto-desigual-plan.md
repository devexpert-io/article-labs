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

- **Objetivo:** un grupo puede anotar un gasto que no se reparte a partes iguales, por porcentajes o por partes, y los saldos reflejan lo que de verdad le toca a cada uno sin cuentas a mano.
- **Medio:** un único cálculo de partes por pesos, con resto mayor (KTD1). El gasto guarda un peso por participante (KTD3).
- **Autoridad:** mandan los requisitos R1–R16 de este plan y las reglas de `docs/domain-model.md`. Las convenciones de `AGENTS.md` y `ARCHITECTURE.md` mandan sobre la forma del código.
- **Perfil de ejecución:** un solo PR con U1–U5, en ese orden.
- **Condiciones de parada:** parar y preguntar si algún test que ya existe del reparto a partes iguales cambia de resultado, o si hiciera falta que los ficheros antiguos dejen de leerse.
- **Quién termina:** `ce-work` o una persona implementa, verifica con el Verification Contract y entrega el PR.
- **Bloqueos abiertos:** ninguno.
- **Preservación del Product Contract:** se ha reorganizado sin cambiar el alcance. Las tres preguntas "Deferred to Planning" se resuelven en KTD3, KTD4 y KTD5, y se quitan de Outstanding Questions.

---

## Product Contract

### Summary

`gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20` o `--partes Ana=2,Bea=1` en lugar de `--participantes`. Los participantes son los nombres de la lista. Los céntimos que no cuadran van a quien más perdió al redondear. El gasto recuerda cómo se repartió, así que los saldos usan esas partes. El mensaje de confirmación es igual que ahora.

### Problem Frame

Hoy todo gasto se reparte a partes iguales entre sus participantes (regla 4). Cuando en un grupo alguien consume más o le toca una parte mayor, como una habitación más grande o un adulto frente a un niño, hay que echar la cuenta fuera de la CLI o partir un gasto en varios para que cuadre. Los saldos salen bien solo si se hace ese trabajo a mano.

### Requirements

**Opciones de reparto**

- R1. `gasto anotar` acepta `--porcentajes` y `--partes`, con el valor `Nombre=número` separado por comas: `--porcentajes Ana=50,Bea=30,Carlos=20`, `--partes Ana=2,Bea=1`.
- R2. Los participantes del gasto son exactamente los nombres de la lista, resueltos como en `--participantes`. Tienen que ser miembros del grupo, se comparan sin mayúsculas ni tildes y no pueden repetirse.
- R3. `--porcentajes`, `--partes` y `--participantes` son excluyentes. Usar más de una en el mismo gasto es un error.
- R4. Sin ninguna de las tres opciones, el gasto se reparte a partes iguales entre todos los miembros, como ahora (regla 6).

**Validación**

- R5. Cada porcentaje es un número entero mayor que cero, y los porcentajes de un gasto suman exactamente 100. Si no suman 100, el error dice cuánto suman.
- R6. Cada parte es un número entero mayor que cero, sin límite superior.
- R7. Un 0, un número negativo, un número con decimales, una entrada sin `=` o un nombre vacío se rechazan con un mensaje que señala la entrada mal escrita.
- R8. Un solo participante es válido (`--partes Ana=3`, `--porcentajes Ana=100`), y ese participante se lleva todo el importe.

**Cálculo de las partes**

- R9. La parte de cada participante es el importe multiplicado por su peso y dividido entre la suma de pesos, redondeado hacia abajo a céntimos. En `--porcentajes` el peso es el porcentaje y en `--partes` es el número de partes. Todo se calcula en céntimos enteros (regla 1).
- R10. Los céntimos que sobran tras redondear se reparten de uno en uno a los participantes con mayor resto de la división. Si hay empate, van por orden alfabético según la regla 13. Así nadie recibe más de un céntimo por encima de su parte exacta.
- R11. Las partes de un gasto suman exactamente su importe (regla 5).

**Gastos guardados y saldos**

- R12. Un gasto anotado con `--porcentajes` o `--partes` conserva su reparto, de forma que sus partes se pueden volver a calcular igual más adelante.
- R13. Los saldos usan las partes de cada gasto según su reparto, sea igual, por porcentajes o por partes (regla 8).
- R14. Los ficheros de grupo creados antes de esta feature se siguen leyendo sin migrarlos, y sus gastos cuentan como repartos a partes iguales.

**Confirmación, ayuda y documentación**

- R15. El mensaje de confirmación tiene el mismo formato que con el reparto a partes iguales: `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €`, por orden alfabético y sin mostrar porcentajes ni pesos.
- R16. `pnpm cuentas ayuda` y la línea de uso de `gasto anotar` muestran las dos opciones nuevas. `docs/domain-model.md` recoge el reparto por porcentajes y por partes y la regla de R10, y tiene un ejemplo de cada uno.

### Key Decisions

- **Céntimos sobrantes por resto mayor, con desempate alfabético.** Gobierna R10. (session-settled: user-directed — chosen over repartirlos por orden alfabético como en la regla 4, o dárselos al participante con más peso: respeta mejor la proporción de cada uno)
- **Porcentajes enteros que suman 100, partes enteras positivas, sin ceros, y opciones excluyentes.** Gobierna R3, R5, R6, R7 y R8. Para repartir en tercios se usa `--partes`, así que los porcentajes no necesitan decimales. (session-settled: user-approved — chosen over porcentajes con decimales y permitir participantes con 0: quien no paga no se pone en la lista)
- **El reparto a partes iguales es un caso particular de R9–R10.** Con todos los pesos iguales, los restos empatan y el desempate alfabético da exactamente la regla 4. Los gastos antiguos y los nuevos sin opción no cambian de resultado.
- **El mensaje de confirmación no cambia de formato.** Gobierna R15. Así lo pidió el encargo: "muestra las partes igual que con el reparto a partes iguales".
- **La opción se llama `--partes`, como pidió el encargo, aunque en el glosario `Parte` es un importe.** En `CONTEXT.md` y `docs/domain-model.md`, el número que va tras el `=` se llama "peso" para no confundirlo con la `Parte` (lo que le toca pagar). Lo decidió el agente y nadie lo ha revisado.

### Acceptance Examples

- AE1. **Covers R1, R9, R15.** **Given** el grupo "Piso" con Ana, Bea y Carlos. **When** se anota "Compra" de 10,00 € que paga Ana con `--porcentajes Ana=50,Bea=30,Carlos=20`. **Then** las partes son Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €, y la confirmación termina en `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`
- AE2. **Covers R9, R10.** **Given** un gasto de 1,00 € con `--partes Ana=1,Bea=2`. **When** se calculan las partes. **Then** Ana tiene 0,33 € y Bea 0,67 €: el céntimo sobrante va a Bea, cuyo resto (0,67) es mayor que el de Ana (0,33).
- AE3. **Covers R10.** **Given** un gasto de 10,01 € con `--porcentajes Ana=50,Bea=50`. **When** se calculan las partes. **Then** los restos empatan, así que el céntimo va a Ana por orden alfabético: Ana 5,01 € y Bea 5,00 €.
- AE4. **Covers R9, R10, R14.** **Given** un gasto de 10,00 € con `--partes Ana=1,Bea=1,Carlos=1`. **When** se calculan las partes. **Then** salen Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, lo mismo que la regla 4.
- AE5. **Covers R2.** **Given** `--partes Ana=2,Bea=1` en un grupo de Ana, Bea y Carlos. **When** se anota el gasto. **Then** Carlos no participa y no se le resta nada.
- AE6. **Covers R12, R13.** **Given** un gasto de 1,00 € que paga Carlos con `--partes Ana=1,Bea=2`, en un grupo sin más gastos. **When** se piden los saldos. **Then** salen Carlos +1,00 €, Ana -0,33 € y Bea -0,67 €, y suman cero.
- AE7. **Covers R5.** **Given** `--porcentajes Ana=50,Bea=40`. **When** se anota el gasto. **Then** termina con código 1, no guarda nada y el mensaje dice que los porcentajes suman 90 y tienen que sumar 100.
- AE8. **Covers R3.** **Given** `--partes Ana=2,Bea=1 --participantes Ana,Bea`. **When** se anota el gasto. **Then** termina con código 1 y el mensaje dice que las opciones no se pueden combinar.
- AE9. **Covers R6, R7.** **Given** `--partes Ana=0,Bea=1`, `--partes Ana=1.5,Bea=1` o `--partes Ana,Bea=1`. **When** se anota el gasto. **Then** termina con código 1 y el mensaje señala la entrada mal escrita.

### Scope Boundaries

- Repartos por importes exactos (`--importes Ana=12,50`) quedan fuera.
- Porcentajes con decimales quedan fuera. Los tercios y otros repartos que no salen enteros se hacen con `--partes`.
- No hay una orden para ver o listar el reparto de un gasto ya anotado.
- Los gastos siguen sin editarse: un reparto equivocado se borra y se anota de nuevo.

### Sources / Research

- `src/dominio/gasto.ts`: `repartirIgual` y la interfaz `Gasto`, que hoy solo guarda `participantes`.
- `src/dominio/saldo.ts`: `calcularSaldos` llama a `repartirIgual` en cada gasto y tiene que pasar a usar el reparto del gasto (R13).
- `src/ordenes/gasto-anotar.ts`: opciones aceptadas y formato del mensaje de confirmación.
- `ARCHITECTURE.md`, sección "Datos": las partes no se guardan, y las features nuevas tienen que leer los ficheros antiguos.
- `docs/plans/2026-11-29-1658-feat-orden-saldos-plan.md`: plan anterior de la orden `saldos`.
- `src/almacen.ts`: `problemaDelGasto` valida los cinco campos que conoce y deja pasar los demás sin revisarlos.
- `src/dominio/dinero.ts`: `parsearImporte` admite importes de hasta `Number.MAX_SAFE_INTEGER` céntimos. Ese límite es el que obliga a KTD2.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Una sola función pura reparte un importe por pesos, y el reparto a partes iguales es esa función con todos los pesos a 1.** Implementa R9–R11. `repartirIgual` delega en ella o desaparece, y los dos que la llaman (`calcularSaldos` y `gasto anotar`) pasan a pedir las partes de un gasto a una función que mira si el gasto tiene pesos. Así la regla 4 y la regla nueva no pueden separarse con el tiempo, y los tests actuales de `repartirIgual` demuestran que el resultado no cambia (Key Decision "caso particular").
- KTD2. **Las cuentas intermedias del reparto se hacen con `BigInt`.** `importe × peso` puede pasar de `Number.MAX_SAFE_INTEGER` con un importe grande o una parte grande (R6 no pone límite). Cada parte final cabe en un número seguro, porque nunca supera el importe. El resto de cada participante es `(importe × peso) mod sumaDePesos`, y como todos comparten denominador, los restos se comparan directamente. Un peso que no es un entero seguro se rechaza como "demasiado grande", igual que el importe en `parsearImporte`.
- KTD3. **El gasto guarda un campo opcional `pesos`: una lista de enteros paralela a `participantes`.** Si falta, el reparto es a partes iguales (R14). No se guarda si se anotó por porcentajes o por partes, porque el cálculo es el mismo y ver el reparto de un gasto queda fuera del alcance. Un gasto a partes iguales no lleva `pesos`, así que los ficheros escritos con reparto igual no cambian. (session-settled: user-approved — chosen over guardar también el tipo de reparto: no hace falta para calcular y ninguna orden lo muestra)
- KTD4. **`leerGrupo` valida `pesos` cuando está presente.** Tiene que ser una lista de la misma longitud que `participantes`, con enteros seguros mayores que cero. Si no, el gasto es `ilegible`, igual que con los demás campos. No se revisa que los porcentajes sumen 100, porque el fichero no sabe que eran porcentajes (KTD3).
- KTD5. **Lectura de `Nombre=número`.** Las entradas se separan por comas y cada una por su último `=`, así que un nombre que contiene `=` sigue funcionando. Se quitan los espacios alrededor del nombre y del número, de modo que `"Ana = 2, Bea = 1"` vale. El número tiene que ser solo dígitos: `+2`, `1.5`, `1,5` (que se partiría por la coma) y `-1` no valen. (session-settled: user-approved — chosen over rechazar los espacios: se comporta igual que `--participantes`, que ya los quita)
- KTD6. **La lectura y la validación de las listas van en el dominio, no en la orden.** `anotarGasto` recibe los textos de `--porcentajes` y `--partes` sin tratar, como ya recibe el importe, y devuelve el error en español. Comprueba también que las opciones no se combinen (R3). La orden solo añade las dos opciones permitidas y pasa los textos. Así lo pide `ARCHITECTURE.md`: `src/ordenes/` no contiene reglas de dominio.
- KTD7. **Mensajes de error**, en el estilo de los que ya existen (frase completa, nombre entre comillas):
  - R3: `Usa solo una de --participantes, --porcentajes o --partes.`
  - R5: `Los porcentajes suman 90 y tienen que sumar 100.`
  - R7: `"Ana" no es válido en --partes: escribe Nombre=número, con un número entero mayor que cero.` La entrada se cita tal como se escribió.
  - Nombre repetido o que no es miembro: los mismos mensajes que da hoy `--participantes`.
  El texto final puede ajustarse al implementar, siempre que diga qué entrada falla y por qué.

### High-Level Technical Design

Flujo del cálculo de partes. Es orientativo, no una especificación:

```text
partesDelGasto(gasto)
  pesos = gasto.pesos ?? [1, 1, …]                       (R14, KTD3)
  repartirPorPesos(importe, participantes, pesos)        (KTD1)
    total = suma(pesos)                                  (BigInt, KTD2)
    para cada participante i:
      base_i  = (importe × peso_i) div total
      resto_i = (importe × peso_i) mod total
    sobrantes = importe − suma(base_i)                   (siempre < nº de participantes)
    ordenar por resto_i desc y, si empatan, por compararNombres   (R10, regla 13)
    los primeros `sobrantes` reciben +1 céntimo
    devolver las partes en orden alfabético              (R15)
```

Con todos los pesos iguales, todos los restos son iguales, el desempate es alfabético y el resultado coincide con la regla 4 (AE4).

### Sequencing

U1 crea el cálculo. U2 lo usa para anotar. U3 lee lo que U2 guarda. U4 conecta la orden. U5 actualiza los documentos. Cada unidad deja los tests en verde.

---

## Implementation Units

### U1. Reparto por pesos en el dominio

- **Goal:** las partes de cualquier gasto, sea igual o con pesos, salen de un mismo cálculo con resto mayor, y los saldos lo usan.
- **Requirements:** R9, R10, R11, R13, R14. AE2, AE3, AE4, AE6.
- **Dependencies:** ninguna.
- **Files:**
  - modificar `src/dominio/gasto.ts`
  - modificar `src/dominio/saldo.ts`
  - modificar `tests/gasto.test.ts`
  - modificar `tests/saldo.test.ts`
- **Approach:**
  1. Añadir `pesos?: number[]` a la interfaz `Gasto` (KTD3).
  2. Crear la función pura de reparto por pesos según el diseño de arriba (KTD1, KTD2), con las partes en orden alfabético como hace hoy `repartirIgual`.
  3. Hacer que `repartirIgual` delegue en ella con pesos a 1, y añadir la función que da las partes de un gasto a partir de su `pesos` o de la regla 4.
  4. `calcularSaldos` usa esa función en lugar de llamar a `repartirIgual` directamente.
  5. Actualizar la cabecera de `gasto.ts` para que cite la regla nueva.
- **Execution note:** primero pasar los tests actuales de `repartirIgual` y `calcularSaldos` por la función nueva sin cambiarlos. Si alguno cambia de resultado, parar (condición de parada).
- **Patterns to follow:** `repartirIgual` y `compararNombres` en `src/dominio/gasto.ts`. El bucle de importes de `tests/gasto.test.ts` que comprueba que las partes suman el importe.
- **Test scenarios:**
  - Covers AE2. 100 céntimos con pesos Ana=1, Bea=2 dan Ana 33 y Bea 67.
  - Covers AE3. 1001 céntimos con pesos 50/50 dan Ana 501 y Bea 500.
  - Covers AE4. 1000 céntimos con pesos 1/1/1 dan 334/333/333, igual que `repartirIgual`.
  - 1000 céntimos con 50/30/20 dan 500/300/200 exactos.
  - Desempate con tildes: pesos iguales para `Bea`, `carlos` y `Ángel`, y el céntimo va a `Ángel` (regla 13).
  - El resto manda sobre el orden alfabético: con pesos Ana=1, Zoe=2 y 100 céntimos, el céntimo va a Zoe.
  - Un solo participante con cualquier peso se lleva todo el importe (R8).
  - Importe muy grande (`Number.MAX_SAFE_INTEGER`) con pesos grandes: las partes suman exactamente el importe y no hay pérdida de precisión (KTD2).
  - Bucle de propiedad: para varios importes y combinaciones de pesos, las partes suman el importe y cada parte difiere en menos de un céntimo de su valor exacto (R10, R11).
  - Los tests de `repartirIgual` que ya existen pasan sin tocarlos.
  - Covers AE6. `calcularSaldos` con un gasto de 100 que paga Carlos con pesos Ana=1, Bea=2 da Carlos +100, Ana -33, Bea -67, y la suma es 0.
  - `calcularSaldos` con un gasto sin `pesos` da lo mismo que hoy.
- **Verification:** los tests del dominio pasan sin tocar ficheros, y `pnpm typecheck` no da errores.

Estos tests encuentran fallos de redondeo y de desempate. No encuentran fallos de lectura de opciones ni de ficheros.

### U2. Anotar con porcentajes y partes en el dominio

- **Goal:** `anotarGasto` acepta los textos de `--porcentajes` y `--partes`, los valida y devuelve un gasto con participantes y pesos.
- **Requirements:** R1, R2, R3, R4, R5, R6, R7, R8, R12. AE1, AE5, AE7, AE8, AE9.
- **Dependencies:** U1.
- **Files:**
  - modificar `src/dominio/gasto.ts`
  - modificar `tests/gasto.test.ts`
- **Approach:**
  1. Añadir a `DatosDelGasto` los campos opcionales con el texto de porcentajes y el de partes (KTD6).
  2. Si llega más de una de las tres formas de indicar participantes, devolver el error de R3 (KTD7).
  3. Leer las entradas según KTD5 y resolver cada nombre con `buscarMiembro`, reutilizando los mensajes de `resolverParticipantes` para nombre vacío, nombre que no es miembro y nombre repetido.
  4. Validar los números (R5–R7, KTD2) y, con porcentajes, la suma de 100.
  5. El gasto resultante tiene `participantes` en el orden de la lista y `pesos` en paralelo. Sin porcentajes ni partes, el gasto no lleva `pesos` (KTD3).
- **Patterns to follow:** `resolverParticipantes` y el tipo de resultado `{ ok, error }` de `src/dominio/gasto.ts`. `parsearImporte` para el límite de números seguros.
- **Test scenarios:**
  - Covers AE1. Porcentajes `Ana=50,Bea=30,Carlos=20` sobre 10,00 € dan un gasto con participantes Ana, Bea, Carlos y pesos 50, 30, 20.
  - Covers AE5. Partes `Ana=2,Bea=1` en un grupo de tres: Carlos no está entre los participantes.
  - Los nombres se resuelven a los del grupo: `ána=1, BEA=2` da Ana y Bea tal como están guardados.
  - Espacios: `" Ana = 2 , Bea = 1 "` vale (KTD5).
  - Sin opciones de reparto: el gasto se reparte entre todos y no lleva `pesos` (R4).
  - Con `--participantes`: el gasto tampoco lleva `pesos`.
  - Un solo participante: `Ana=100` en porcentajes y `Ana=3` en partes son válidos (R8).
  - Covers AE7. Porcentajes que suman 90: error con "suman 90".
  - Porcentajes que suman 110: error con "suman 110".
  - Covers AE8. Partes y participantes a la vez, y porcentajes y partes a la vez: error de R3.
  - Covers AE9. `Ana=0`, `Ana=1.5`, `Ana=-1`, `Ana=+2`, `Ana` sin `=`, `=2` sin nombre y una entrada vacía (`Ana=1,,Bea=1`): cada uno da un error que cita la entrada.
  - Un nombre que no es miembro y un nombre repetido (`Ana=1,ana=2`) dan los mismos mensajes que con `--participantes`.
  - Una parte mayor que `Number.MAX_SAFE_INTEGER`: error "demasiado grande".
  - El grupo que recibe `anotarGasto` no cambia.
- **Verification:** los tests del dominio pasan y cada error es un `{ ok: false }` con mensaje, nunca una excepción.

Estos tests encuentran fallos de validación y de resolución de nombres. No pasan por la lectura de opciones de la CLI.

### U3. Leer y guardar gastos con pesos

- **Goal:** los ficheros guardan `pesos` cuando el gasto los tiene, y `leerGrupo` los valida sin dejar de leer los ficheros antiguos.
- **Requirements:** R12, R14.
- **Dependencies:** U1.
- **Files:**
  - modificar `src/almacen.ts`
  - modificar `tests/gasto-anotar.test.ts`
- **Approach:**
  1. En `problemaDelGasto`, si `pesos` está presente, comprobar lo que pide KTD4 y devolver un motivo claro si falla, por ejemplo `los pesos del gasto 3 no son válidos`.
  2. `guardarGrupo` no necesita cambios: serializa el gasto tal cual, y un gasto sin `pesos` no lo escribe.
- **Patterns to follow:** las comprobaciones de `participantes` en `problemaDelGasto` y los casos de `it.each` del escenario 12 de `tests/gasto-anotar.test.ts`.
- **Test scenarios:**
  - Un fichero antiguo, con gastos sin `pesos`, se lee y se puede ampliar con un gasto por partes sin perder nada (R14).
  - Ficheros ilegibles, añadidos al `it.each` del escenario 12: `pesos` que no es una lista, `pesos` con distinta longitud que `participantes`, un peso 0, un peso con decimales y un peso que no es un número. Todos dan código 1 y "no se puede leer".
- **Verification:** los casos de fichero roto dan `ilegible` con motivo, y los ficheros sin `pesos` se comportan igual que antes.

Este test encuentra fallos de lectura de ficheros. No cubre el cálculo, que ya cubre U1.

### U4. Opciones `--porcentajes` y `--partes` en la orden

- **Goal:** `pnpm cuentas gasto anotar` acepta las dos opciones, guarda el gasto y confirma con las partes calculadas según su reparto.
- **Requirements:** R1, R3, R15, R16 (la parte de la ayuda), y R1–R14 de principio a fin.
- **Dependencies:** U1, U2, U3.
- **Files:**
  - modificar `src/ordenes/gasto-anotar.ts`
  - modificar `src/cli.ts`
  - modificar `tests/gasto-anotar.test.ts`
  - modificar `tests/saldos.test.ts`
  - modificar `tests/cli.test.ts`
- **Approach:**
  1. Añadir `porcentajes` y `partes` a la lista de `leerArgumentos` y pasar sus textos a `anotarGasto` (KTD6).
  2. El mensaje de confirmación pide las partes del gasto a la función de U1, en lugar de llamar a `repartirIgual` (R15).
  3. Actualizar `USO_GASTO_ANOTAR` con `[--participantes Ana,Bea | --porcentajes Ana=50,Bea=50 | --partes Ana=2,Bea=1]`.
  4. Actualizar la descripción de la fila en `src/cli.ts`, que hoy dice "a partes iguales", por ejemplo a "anota un gasto, a partes iguales, por porcentajes o por partes".
- **Patterns to follow:** los escenarios de `tests/gasto-anotar.test.ts`, con carpeta temporal en `CUENTAS_DIR` y lectura del fichero guardado.
- **Test scenarios:**
  - Covers AE1. `gasto anotar "Piso Lavapiés" "Compra" --importe 10 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20` devuelve código 0 y un mensaje que termina en `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`. El fichero guarda `pesos: [50, 30, 20]`.
  - Covers AE2. `--importe 1 --partes Ana=1,Bea=2` confirma `Partes: Ana 0,33 € y Bea 0,67 €.`.
  - `--partes=Ana=2,Bea=1`, con la forma `--opción=valor`, también funciona: `leerArgumentos` corta por el primer `=`.
  - Covers AE7, AE8. Los errores dan código 1, no crean ni cambian el fichero e incluyen la línea `Uso:` solo cuando es un error de lectura de opciones (sigue el patrón actual de `falloDeUso` frente a `fallo`).
  - Covers AE6. En `tests/saldos.test.ts`, después de anotar 1,00 € que paga Carlos con `--partes Ana=1,Bea=2`, `saldos` muestra `Carlos +1,00 €\nAna -0,33 €\nBea -0,67 €`.
  - En `tests/cli.test.ts`, la ayuda incluye `--porcentajes` y `--partes`. Si el test actual compara la línea de uso completa, se actualiza a la nueva.
- **Verification:** los tests de la orden pasan a través de `ejecutar`. Una prueba a mano con `CUENTAS_DIR` en una carpeta temporal anota un gasto por porcentajes y otro por partes, y `saldos` cuadra.

Estos tests encuentran fallos al conectar las opciones, el almacén y el mensaje. No pasan por `src/main.ts`.

### U5. Documentos del dominio y de la arquitectura

- **Goal:** los documentos describen los tres repartos y el campo nuevo del fichero.
- **Requirements:** R16, y la Key Decision sobre el nombre "peso".
- **Dependencies:** U1–U4.
- **Files:**
  - modificar `docs/domain-model.md`
  - modificar `CONTEXT.md`
  - modificar `ARCHITECTURE.md`
- **Approach:**
  1. En `docs/domain-model.md`:
     - reescribir la regla 4: un gasto se reparte a partes iguales, por porcentajes o por partes, y los céntimos sobrantes van por resto mayor con desempate alfabético;
     - añadir una regla nueva con la validación de porcentajes y partes (R5–R8);
     - actualizar "Relationships" y "Core Concepts" del gasto;
     - añadir dos escenarios (AE1 y AE2) y el caso de borde del desempate (AE3).
     Las reglas mantienen su número, y la nueva va al final como regla 14.
  2. En `CONTEXT.md`, añadir el término **Peso** ("número que indica qué proporción del gasto le toca a un participante; en `--porcentajes` es el porcentaje y en `--partes` el número de partes") y ajustar **Gasto** y **Céntimos sobrantes**.
  3. En `ARCHITECTURE.md`, sección "Datos": el gasto puede llevar `pesos`, y si falta, el reparto es a partes iguales.
- **Test expectation:** ninguno. Son solo documentos. Las reglas que describen ya las prueban U1–U4.
- **Verification:** cada regla nueva o cambiada de `docs/domain-model.md` tiene al menos un test en U1 o U2, como pide `AGENTS.md`.

---

## Verification Contract

| Comprobación | Cuándo | Qué demuestra |
|---|---|---|
| `pnpm typecheck` | Después de cada unidad | El tipado estricto se mantiene |
| `pnpm test` | Después de cada unidad | R1–R16 y que los tests que ya existían, sobre todo los de `repartirIgual` y `calcularSaldos`, siguen pasando sin cambios |
| `pnpm cuentas ayuda` y `pnpm cuentas gasto anotar … --porcentajes …` / `--partes …`, y luego `saldos`, con `CUENTAS_DIR` en una carpeta temporal | Al terminar U4 | La feature funciona de principio a fin y nunca toca la `.cuentas/` del repo |

## Definition of Done

- U1–U5 están hechas, y `pnpm typecheck` y `pnpm test` pasan.
- Cada AE de AE1 a AE9 tiene al menos un test que lo cubre.
- Los tests que ya existían del reparto a partes iguales y de los saldos pasan sin modificar sus resultados esperados.
- Un fichero de grupo creado antes de esta feature se lee y se amplía sin migrarlo.
- `docs/domain-model.md`, `CONTEXT.md` y `ARCHITECTURE.md` describen el comportamiento nuevo.
- No queda en el diff código de intentos que se descartaron, ni funciones sin usar.
