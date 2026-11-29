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

- **Objetivo:** los miembros de un grupo pueden anotar un gasto que no se reparte a partes iguales, por porcentajes o por partes, y lo que le toca a cada uno sale de una única regla de céntimos que se puede predecir.
- **Medio:** una única función pura de reparto proporcional, con aritmética entera exacta, que también cubre el reparto a partes iguales (KTD1, KTD2). El gasto guarda cómo se repartió (KTD4).
- **Autoridad:** primero el Product Contract (las R mandan sobre el comportamiento), luego los KTD del Planning Contract (mandan sobre el mecanismo) y por último las unidades. `AGENTS.md`, `ARCHITECTURE.md` y `docs/domain-model.md` siguen vigentes, salvo la regla de importaciones del almacén que cambia KTD5.
- **Perfil de ejecución:** un solo PR con las unidades U1 a U5, en ese orden.
- **Condiciones de parada:** parar y preguntar si una regla de R5 a R11 resulta imposible de cumplir tal como está escrita, o si cumplirla obliga a cambiar el formato de ficheros ya guardados.
- **Quién lo termina:** `ce-work` o una persona, sin decisiones de producto pendientes.
- **Bloqueos abiertos:** ninguno.

---

## Product Contract

Preservación del Product Contract: se añade AE11 para ilustrar R5 con un empate exacto, sin cambiar el alcance. Las Outstanding Questions de planificación se han resuelto en los KTD y se han quitado. Lo demás no cambia.

### Summary

`gasto anotar` acepta dos opciones nuevas, `--porcentajes Ana=50,Bea=30,Carlos=20` y `--partes Ana=2,Bea=1`. Las dos reparten el importe en proporción a los valores de la lista, y los participantes son los miembros que aparecen en ella.
Los céntimos que sobran van al que más ha perdido al redondear, con la misma regla en los tres modos, y el mensaje de confirmación no cambia de formato.

### Problem Frame

Hoy todo gasto se reparte a partes iguales entre sus participantes (regla 4 de `docs/domain-model.md`). Cuando alguien consume más (una habitación más grande, dos menús en vez de uno), el grupo tiene que hacer la cuenta fuera de la CLI o aceptar un saldo que no refleja lo que le toca a cada uno.
La regla de céntimos sobrantes actual solo tiene sentido con partes iguales, y ninguna regla del dominio cubre un reparto desigual.

### Key Decisions

- **Céntimos sobrantes al resto mayor, con empates por orden alfabético.** Gana el que más pierde al redondear, y con partes iguales todos empatan, así que coincide con la regla 4 y los gastos ya anotados no cambian. Governs R5, R6. (session-settled: user-directed — chosen over repartir los sobrantes por orden alfabético sin mirar las fracciones, y over dar todos al primero por orden alfabético: cada céntimo va a quien más perdió al redondear y nadie recibe más de un céntimo de más)
- **Porcentajes solo enteros.** La coma ya separa las entradas de la lista, así que un decimal con coma no se puede escribir sin ambigüedad. Governs R7. (session-settled: user-approved — chosen over aceptar decimales escritos con punto: evita una sintaxis de número distinta a la del importe)
- **Un solo modo de reparto por gasto.** Las listas de `--porcentajes` y `--partes` ya dicen quién participa, así que combinarlas con `--participantes` o entre sí no tendría un significado claro. Governs R4. (session-settled: user-approved — chosen over permitir combinaciones: no hay una interpretación evidente)
- **Un valor 0 se rechaza.** Un miembro que no paga nada no debe estar en la lista. Governs R8. (session-settled: user-approved — chosen over aceptar 0 como "participa sin pagar": no añade nada a no ponerlo)
- **Una parte de 0,00 € por importe pequeño se acepta sin aviso.** Ya pasa hoy con el reparto a partes iguales. Governs R11. (session-settled: user-approved — chosen over avisar o rechazar el gasto: sería incoherente con el reparto actual)
- **El gasto guarda cómo se repartió.** Las partes no se guardan, se recalculan, así que sin esa información un gasto desigual se leería como reparto a partes iguales. Governs R12. (session-settled: user-approved — chosen over guardar las partes ya calculadas: mantiene el principio actual de recalcular)

### Requirements

**Formas de repartir**

- R1. `gasto anotar` acepta `--porcentajes` con una lista `Nombre=valor` separada por comas, y reparte el importe en proporción a esos porcentajes.
- R2. `gasto anotar` acepta `--partes` con una lista `Nombre=valor` separada por comas, y reparte el importe en proporción a esas partes: con `Ana=2,Bea=1`, a Ana le toca el doble que a Bea.
- R3. Con `--porcentajes` o `--partes`, los participantes del gasto son exactamente los miembros de la lista. El pagador puede estar en ella o no.
- R4. Un gasto usa como mucho una de `--participantes`, `--porcentajes` o `--partes`. Si se dan dos o más, es un error de uso. Sin ninguna, el gasto se reparte a partes iguales entre todos los miembros (regla 6, sin cambios).

**Céntimos sobrantes**

- R5. En los tres modos, cada participante recibe su parte proporcional redondeada hacia abajo al céntimo. Los céntimos que sobran se dan de uno en uno a los participantes con mayor fracción descartada, y los empates se deciden por el orden alfabético de la regla 13. Las partes suman exactamente el importe (regla 5).
- R6. Con partes iguales, R5 da el mismo resultado que la regla 4 actual, así que las partes de los gastos ya anotados no cambian.

**Validación**

- R7. Cada porcentaje es un entero de 1 a 100, y los porcentajes de un gasto suman exactamente 100.
- R8. Cada parte es un entero mayor que cero.
- R9. Cada entrada tiene la forma `Nombre=valor`, y el nombre es un miembro del grupo que no se repite en la lista. Se compara igual que en `--participantes`: sin distinguir mayúsculas, tildes, espacios ni signos. Si una entrada está mal formada, el nombre no es miembro, se repite o el valor no es válido, la orden devuelve un error claro con `codigo: 1` y no guarda nada.
- R10. Si en la lista solo hay un miembro, a ese miembro le toca todo el importe.
- R11. A un participante le puede tocar 0,00 € cuando el importe es pequeño. Se acepta sin aviso.

**Datos y salida**

- R12. Cada gasto guarda cómo se repartió, de modo que sus partes salgan iguales cada vez que se recalculen. Un gasto guardado antes de este cambio, sin esa información, se lee como reparto a partes iguales entre sus participantes.
- R13. El mensaje de confirmación mantiene el formato actual y lista las partes en orden alfabético: `Partes: Ana 0,33 € y Bea 0,67 €.`
- R14. El uso de `gasto anotar` y su descripción en `pnpm cuentas ayuda` incluyen las dos opciones nuevas.
- R15. `docs/domain-model.md` recoge la regla de R5 en lugar de la regla 4 actual y las reglas de R7 a R9. Cada una tiene su test, como pide `AGENTS.md`.

### Acceptance Examples

- AE1. Partes con un céntimo sobrante
  - **Covers R2, R5.**
  - **Given:** un grupo con Ana y Bea.
  - **When:** se anota 1,00 € con `--partes Ana=1,Bea=2`.
  - **Then:** Ana 0,33 € y Bea 0,67 €. Bea tenía 66,67 céntimos y Ana 33,33, así que el céntimo sobrante va a Bea.
- AE2. Porcentajes exactos
  - **Covers R1, R7.**
  - **When:** se anotan 10,00 € con `--porcentajes Ana=50,Bea=30,Carlos=20`.
  - **Then:** Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.
- AE3. Partes iguales coinciden con la regla 4
  - **Covers R5, R6.**
  - **When:** se anotan 10,00 € con `--partes Ana=1,Bea=1,Carlos=1`.
  - **Then:** Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, lo mismo que sin opciones de reparto.
- AE4. Empate en la fracción
  - **Covers R5.**
  - **When:** se anotan 0,05 € con `--porcentajes Ana=50,Bea=50`.
  - **Then:** los dos pierden medio céntimo, así que el empate se decide por orden alfabético: Ana 0,03 € y Bea 0,02 €.
- AE5. Pagador fuera de la lista
  - **Covers R3.**
  - **When:** Carlos paga 30,00 € con `--partes Ana=2,Bea=1`.
  - **Then:** Ana 20,00 € y Bea 10,00 €. Carlos no tiene parte.
- AE6. Porcentajes que no suman 100
  - **Covers R7, R9.**
  - **When:** se anota un gasto con `--porcentajes Ana=50,Bea=40`.
  - **Then:** error con `codigo: 1` y el grupo no cambia.
- AE7. Modos combinados
  - **Covers R4.**
  - **When:** se anota un gasto con `--participantes Ana,Bea --partes Ana=2,Bea=1`.
  - **Then:** error de uso y no se guarda nada.
- AE8. Parte cero
  - **Covers R8.**
  - **When:** se anota un gasto con `--partes Ana=2,Bea=0`.
  - **Then:** error con `codigo: 1` y no se guarda nada.
- AE9. Importe más pequeño que el número de participantes
  - **Covers R11.**
  - **When:** se anota 0,01 € con `--partes Ana=1,Bea=1`.
  - **Then:** Ana 0,01 € y Bea 0,00 €. El gasto se guarda.
- AE10. Fichero de antes del cambio
  - **Covers R6, R12.**
  - **Given:** un grupo guardado antes del cambio, con un gasto de 10,00 € entre Ana, Bea y Carlos.
  - **When:** se lee el grupo y se anota un gasto nuevo.
  - **Then:** el gasto antiguo sigue repartido 3,34 €, 3,33 € y 3,33 €, y el fichero se guarda sin errores.
- AE11. Empate exacto con partes desiguales
  - **Covers R5.**
  - **When:** se anotan 10,00 € con `--partes Ana=4,Bea=1,Carlos=1`.
  - **Then:** los tres pierden exactamente dos tercios de céntimo y sobran 2 céntimos, que van a Ana y a Bea por orden alfabético: Ana 6,67 €, Bea 1,67 € y Carlos 1,66 €.

### Scope Boundaries

- Repartir por importes exactos (`Ana=12,50`).
- Porcentajes con decimales.
- Cambiar el reparto de un gasto ya anotado: los gastos no se editan, se borran y se anotan de nuevo.
- Mostrar en el mensaje de confirmación qué modo de reparto se usó: el formato no cambia (R13).
- Considerado y no construido: un tope de producto para el valor de una parte. KTD3 ya rechaza los valores que no se pueden calcular con exactitud. Cambiaría si aparece un uso real que lo pida.

### Sources / Research

- `src/dominio/gasto.ts:34-39`: `repartirIgual` y el reparto de céntimos sobrantes por orden alfabético.
- `src/ordenes/gasto-anotar.ts:15`, `:38` y `:65-70`: opciones aceptadas, lectura de `--participantes` y mensaje de confirmación. Es el único sitio que llama a `repartirIgual`.
- `src/argumentos.ts:23-28`: rechazo de opciones desconocidas o repetidas.
- `src/almacen.ts:74-88` y `:91-112`: lectura de ficheros sin `gastos`, reconstrucción del nivel superior y validación de cada gasto.
- `src/dominio/dinero.ts`: `parsearImporte` y su error "demasiado grande" para importes que no son enteros seguros.
- `src/cli.ts:29` y `tests/cli.test.ts:24-28`: descripción de la orden y test del texto de uso.
- `docs/domain-model.md`: reglas 4, 5, 6 y 13.
- `ARCHITECTURE.md:23` y `:29-30`: la regla de importaciones del almacén y la sección Datos.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Una sola función de reparto proporcional para los tres modos.** Recibe el importe, los participantes y un peso entero por participante, y devuelve las partes en orden alfabético. El reparto a partes iguales es el caso en que todos los pesos valen 1, así que `repartirIgual` pasa a delegar en ella o se sustituye. R6 se demuestra con los tests actuales de `repartirIgual`. Los porcentajes son pesos que suman 100. Governs R5, R6. (session-settled: user-directed — chosen over sobrantes por orden alfabético sin mirar las fracciones: hereda la Key Decision del resto mayor)
- KTD2. **Aritmética entera exacta con BigInt.** Para cada participante se calcula el producto importe × peso, y de él el cociente y el resto de dividirlo por la suma de pesos. Los sobrantes van a quien tenga el resto entero mayor. El empate se decide con `compararNombres`, y la ordenación no depende de que `sort` sea estable. Con decimales, el ruido de la coma flotante rompe empates de verdad, como en AE11. Governs R5.
- KTD3. **Valores demasiado grandes se rechazan.** Cada valor y la suma de pesos tienen que ser enteros seguros (`Number.isSafeInteger`). Si no lo son, el error es "demasiado grande", igual que en `parsearImporte`. Cada parte calculada es como mucho el importe, que ya es un entero seguro. Governs R7, R8.
- KTD4. **El reparto se guarda en un campo opcional `reparto` dentro de cada gasto.** El campo tiene la forma `{ "modo": "porcentajes" | "partes", "valores": [...] }`, con los valores en el mismo orden que `participantes`. Si no hay campo, el gasto se reparte a partes iguales. Un gasto anotado a partes iguales no lo escribe, así que los ficheros nuevos de esos gastos son idénticos a los de hoy. No va a nivel de grupo, porque `validarGrupo` reconstruye ese nivel solo con `nombre`, `miembros` y `gastos` (`src/almacen.ts:88`). No va como objeto con los nombres de clave, porque no encaja con la comparación exacta de nombres del almacén y falla con un miembro llamado `__proto__`. Governs R12. (session-settled: user-approved — chosen over guardar las partes calculadas: hereda la Key Decision "El gasto guarda cómo se repartió")
- KTD5. **El almacén valida el reparto guardado con un validador puro del dominio.** El validador recibe el modo y los valores y aplica R7, R8 y KTD3. Lo usan `anotarGasto` y `problemaDelGasto`, así que las reglas solo están escritas una vez. El almacén comprueba además que el número de valores coincide con el de participantes. Un reparto guardado incorrecto deja el grupo `ilegible` con el motivo. Cambia la regla de `ARCHITECTURE.md:23`: el almacén ya no usa del dominio solo `claveDeNombre`. Governs R7, R8, R12. (session-settled: user-approved — chosen over copiar las reglas de validación en `src/almacen.ts`: dos copias se desincronizan)
- KTD6. **Cómo se lee cada entrada.** La orden separa el texto por comas, igual que `--participantes`, y pasa las entradas al dominio, que las interpreta con una función pura:
  1. Una entrada vacía (`Ana=2,`) es un error.
  2. Nombre y valor se separan por el último `=`, porque un nombre puede contener `=`.
  3. Al nombre se le aplica `normalizarNombre` y se busca con `buscarMiembro`, como en `resolverParticipantes`.
  4. El valor, sin espacios alrededor, tiene que cumplir `^\d+$`, que acepta `050` y rechaza `+2`, `2.0` y `50%`.
  5. Una entrada sin `=` que solo tiene dígitos (lo que queda de `Ana=33,5`) da un error que recuerda que los valores son enteros.

  Governs R9. (session-settled: user-approved — chosen over una gramática más laxa o más estricta: sigue lo que ya hacen `--participantes` y `parsearImporte`)
- KTD7. **Los modos combinados son un error de uso de la orden.** Se comprueba en `gastoAnotar` con `falloDeUso`, antes de leer el grupo, como los otros errores de opciones. Governs R4.
- KTD8. **El mensaje y cualquier recálculo usan la misma función.** Una función del dominio da las partes de un gasto guardado a partir de su `reparto`, o de pesos 1 si no lo tiene. La orden la usa para el mensaje, en lugar de llamar a `repartirIgual`. Las futuras órdenes de saldo tendrán que usarla también. Governs R12, R13.

### High-Level Technical Design

Flujo de `gasto anotar` con reparto desigual (guía de dirección, no especificación):

```mermaid
flowchart TB
  A[gastoAnotar: leerArgumentos con porcentajes y partes] --> B{más de un modo?}
  B -->|sí| E1[falloDeUso, codigo 1]
  B -->|no| C[leerGrupo: valida gastos y reparto guardado con el validador del dominio]
  C -->|ilegible| E2[error con el motivo]
  C --> D[anotarGasto: interpreta entradas, resuelve miembros, valida modo y valores]
  D -->|error| E3[fallo con el mensaje, no guarda]
  D --> F[gasto con participantes en el orden de la lista y reparto si no es igual]
  F --> G[guardarGrupo]
  G --> H[partesDelGasto: reparto proporcional exacto]
  H --> I[mensaje: Partes en orden alfabético]
```

Reparto proporcional (pseudocódigo de dirección):

```text
total = suma(pesos)
para cada participante p:  producto = importe * peso(p)   (BigInt)
                           base(p) = producto div total ; resto(p) = producto mod total
sobrantes = importe - suma(base)          (siempre < número de participantes)
ordenar por resto descendente y, si empatan, por compararNombres
los 'sobrantes' primeros reciben +1
devolver las partes ordenadas por compararNombres
```

Con todos los pesos a 1, todos los restos son iguales, así que el orden alfabético decide los sobrantes y el resultado coincide con la regla 4 actual.

### Assumptions

- Las listas de `--porcentajes` y `--partes` se separan por comas igual que `--participantes`. No hay forma de escribir una coma dentro de un nombre de miembro en estas opciones, igual que hoy.
- El orden de `participantes` guardado es el orden de la lista escrita. La salida no depende de él, porque las partes siempre se muestran en orden alfabético.

---

## Implementation Units

### U1. Reparto proporcional exacto en el dominio

**Goal:** una función pura que reparte un importe por pesos enteros, con la regla de R5 y la aritmética de KTD2. `repartirIgual` queda como caso particular.

**Requirements:** R5, R6, R10, R11. KTD1, KTD2, KTD3.

**Dependencies:** ninguna.

**Files:**
- `src/dominio/gasto.ts`
- `tests/gasto.test.ts`

**Approach:**
1. Añadir la función de reparto con pesos junto a `repartirIgual` y hacer que `repartirIgual` delegue en ella con pesos 1, o sustituir sus usos.
2. Calcular con BigInt y convertir cada parte a `number` al final.
3. Desempatar con `compararNombres`, sin depender de la estabilidad de `sort`.

**Patterns to follow:** el estilo de `repartirIgual` y de `compararNombres` en `src/dominio/gasto.ts`. Los tests en tabla de `tests/gasto.test.ts`.

**Test scenarios:**
- Covers AE1. 100 céntimos con Ana=1 y Bea=2 dan Ana 33 y Bea 67.
- Covers AE2. 1000 con 50, 30 y 20 dan 500, 300 y 200.
- Covers AE3. 1000 con pesos 1, 1 y 1 dan 334, 333 y 333 para Ana, Bea y Carlos.
- Covers AE4. 5 con 50 y 50 dan Ana 3 y Bea 2.
- Covers AE11. 1000 con Ana=4, Bea=1 y Carlos=1 dan 667, 167 y 166.
- Covers AE9. 1 con 1 y 1 da Ana 1 y Bea 0.
- Un solo participante con cualquier peso recibe todo el importe.
- Los tests actuales de `repartirIgual` (orden sin mayúsculas ni tildes, un céntimo entre tres, la suma siempre es el importe) siguen pasando sin cambios. Es la prueba de R6.
- Propiedad: para varios importes y pesos, las partes suman el importe y ninguna se aleja más de un céntimo de su valor proporcional exacto.
- Un importe grande con un peso grande (importe cercano a `Number.MAX_SAFE_INTEGER`, pesos 1 y 3) da partes exactas que suman el importe.
- Los nombres que solo se diferencian en mayúsculas o tildes en el empate siguen el orden de la regla 13 ("Ángel" antes que "Bea").

**Verification:** los escenarios pasan y los tests actuales de `repartirIgual` no se han modificado.

### U2. Lectura y validación del reparto al anotar

**Goal:** `anotarGasto` acepta porcentajes o partes, valida las entradas y devuelve el gasto con sus participantes y su `reparto`.

**Requirements:** R1, R2, R3, R7, R8, R9, R10. KTD3, KTD4, KTD5, KTD6.

**Dependencies:** U1.

**Files:**
- `src/dominio/gasto.ts`
- `tests/gasto.test.ts`

**Approach:**
1. Ampliar `DatosDelGasto` con las entradas de porcentajes o de partes, todavía como texto.
2. Añadir la función pura que interpreta las entradas (KTD6) y el validador de modo y valores (KTD5), y exportarlos.
3. En `anotarGasto`, los participantes son los nombres de la lista resueltos con `buscarMiembro`, en el orden escrito. Se añade `reparto` al gasto solo con porcentajes o partes (KTD4).
4. Mantener los errores como `{ ok: false, error }` con mensajes en español, al estilo de `resolverParticipantes`.

**Patterns to follow:** `resolverParticipantes` y `buscarMiembro` para resolver nombres y detectar repeticiones. `parsearImporte` para la forma de los errores de número.

**Test scenarios:**
- Con `porcentajes` Ana=50, Bea=30 y Carlos=20, el gasto tiene esos tres participantes y `reparto` `{ modo: "porcentajes", valores: [50, 30, 20] }`.
- Con `partes` y nombres escritos " ana " y "BEA", se resuelven a "Ana" y "Bea".
- Covers AE5. El pagador Carlos no está en la lista de partes y el gasto se anota sin parte para él.
- Sin porcentajes ni partes, el gasto no tiene `reparto`, igual que hoy.
- Covers AE6. Porcentajes que suman 90 o 110 dan un error.
- Un porcentaje 0 o 101 da un error.
- Covers AE8. Una parte 0 da un error.
- Valores mal formados (`+2`, `2.0`, `50%`, vacío, `-1`) dan un error que cita la entrada.
- `050` se acepta como 50.
- Entradas sin `=`, como `Ana`, o sin nombre, como `=2`, dan un error de entrada mal formada.
- Una entrada vacía por una coma final (`Ana=2,`) da un error.
- `Ana=33` más `5` (lo que deja `Ana=33,5`) da el error que recuerda que los valores son enteros.
- Un nombre que no es miembro da el mismo error que con `--participantes`.
- El mismo miembro dos veces, por ejemplo "Ana" y "ána", da un error de miembro repetido.
- Un miembro cuyo nombre contiene `=` se separa por el último `=`.
- Un valor de parte mayor que `Number.MAX_SAFE_INTEGER`, o partes cuya suma lo supera, dan "demasiado grande".
- Covers R10. Una lista con un solo miembro se acepta.
- El grupo que se recibe no cambia.

**Verification:** los escenarios pasan y los tests actuales de `anotarGasto` siguen pasando.

### U3. Guardar y leer el reparto en el fichero del grupo

**Goal:** el fichero guarda `reparto` dentro del gasto y `leerGrupo` lo valida. Los ficheros antiguos se siguen leyendo.

**Requirements:** R6, R12. KTD4, KTD5.

**Dependencies:** U2.

**Files:**
- `src/almacen.ts`
- `tests/gasto-anotar.test.ts`

**Approach:**
1. En `problemaDelGasto`, si el gasto tiene `reparto`, comprobar que es un objeto con `modo` válido, que tiene tantos valores como participantes y que el validador del dominio lo acepta.
2. Si no tiene `reparto`, no cambia nada: es el caso de los ficheros antiguos.
3. Los motivos de `ilegible` siguen el estilo de los actuales: "el reparto del gasto N …".

**Patterns to follow:** `problemaDelGasto` y los casos de `describe("escenario 12: fichero del grupo ilegible")` en `tests/gasto-anotar.test.ts`.

**Test scenarios:**
- Covers AE10. Un fichero escrito a mano sin `reparto` en sus gastos se lee, un gasto nuevo se anota y el gasto antiguo conserva su forma en el fichero.
- Un fichero escrito a mano con un gasto que lleva un `reparto` válido se lee sin errores y conserva ese `reparto` al anotar otro gasto.
- Ilegible: `reparto` con `modo` desconocido.
- Ilegible: menos valores que participantes.
- Ilegible: porcentajes que no suman 100.
- Ilegible: una parte 0.
- Ilegible: un valor no entero.
- Ilegible: `reparto` que no es un objeto.
- En los casos ilegibles, el fichero no cambia y el mensaje no contiene la traza de la excepción.

**Verification:** los escenarios pasan y los casos ilegibles actuales del escenario 12 siguen pasando.

### U4. La orden `gasto anotar` y la ayuda

**Goal:** la orden acepta `--porcentajes` y `--partes`, rechaza combinaciones y muestra las partes del reparto real.

**Requirements:** R1, R2, R4, R13, R14. KTD7, KTD8.

**Dependencies:** U2, U3.

**Files:**
- `src/ordenes/gasto-anotar.ts`
- `src/cli.ts`
- `tests/gasto-anotar.test.ts`
- `tests/cli.test.ts`

**Approach:**
1. Añadir `porcentajes` y `partes` a las opciones permitidas de `leerArgumentos`.
2. Antes de leer el grupo, si hay más de una de `participantes`, `porcentajes` y `partes`, devolver `falloDeUso` (KTD7).
3. Separar por comas el valor de la opción y pasarlo a `anotarGasto`.
4. Sustituir la llamada a `repartirIgual` del mensaje por la función de partes de un gasto (KTD8).
5. Actualizar `USO_GASTO_ANOTAR` y la descripción de la fila en `src/cli.ts`.

**Patterns to follow:** la forma actual de `gastoAnotar` y los tests de `tests/gasto-anotar.test.ts`, que usan `ejecutar` con `CUENTAS_DIR` temporal y comparan `{ codigo, salida }` exactos.

**Test scenarios:**
- Covers AE1. Grupo Ana y Bea, `--importe 1,00 --partes Ana=1,Bea=2`: salida exacta con `Partes: Ana 0,33 € y Bea 0,67 €.` y código 0.
- Covers AE2. Salida con `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`
- Covers AE3. Con `--partes Ana=1,Bea=1,Carlos=1`, la salida es igual a la de no indicar reparto.
- Covers AE5. Con `--pagador Carlos --partes Ana=2,Bea=1`, la salida dice "pagado por Carlos" y solo lista a Ana y a Bea.
- Covers AE11. La salida tiene `Ana 6,67 €, Bea 1,67 € y Carlos 1,66 €`.
- Covers AE9. La salida incluye `Bea 0,00 €` y el gasto se guarda.
- Covers AE7. `--participantes` y `--partes` juntos dan código 1, el mensaje de uso y ningún fichero modificado. Lo mismo con `--porcentajes` y `--partes`.
- Covers AE6. Porcentajes que no suman 100 dan código 1 y el fichero no cambia.
- Covers AE8. Una parte 0 da código 1 y el fichero no cambia.
- `--partes=Ana=2,Bea=1` (forma con `=`) funciona igual que `--partes Ana=2,Bea=1`.
- Un gasto anotado con `--partes` se guarda con `reparto` en el fichero y, al anotar otro gasto, el grupo se vuelve a leer sin errores.
- Covers R14. La ayuda contiene el nuevo uso con `--porcentajes` y `--partes`, y la descripción ya no dice solo "a partes iguales". Se actualiza `tests/cli.test.ts:24-28`.

Estos tests a través de `ejecutar` detectan errores de unión entre la orden, el dominio y el almacén. No detectan errores de aritmética que solo aparecen con importes extremos, que cubre U1.

**Verification:** `pnpm test` pasa entero y `pnpm cuentas ayuda` muestra el uso nuevo, probado con `CUENTAS_DIR` en una carpeta temporal.

### U5. Documentación del dominio y de la arquitectura

**Goal:** la documentación refleja las reglas nuevas y el formato de datos.

**Requirements:** R15. KTD4, KTD5.

**Dependencies:** U1 a U4.

**Files:**
- `docs/domain-model.md`
- `ARCHITECTURE.md`

**Approach:**
1. En `docs/domain-model.md`, sustituir la regla 4 por la regla de R5, con los ejemplos de AE1, AE3 y AE11.
2. En el mismo fichero, añadir las reglas de R4 y de R7 a R9, actualizar "Gasto" en Core Concepts y añadir los casos límite de AE5 y AE9.
3. En `ARCHITECTURE.md`, actualizar la sección Datos con el campo `reparto` y su ausencia en los gastos iguales.
4. En el mismo fichero, cambiar la línea de importaciones del almacén (KTD5) y la referencia a `repartirIgual`.

**Patterns to follow:** las reglas numeradas y los escenarios de `docs/domain-model.md`. El tono de `ARCHITECTURE.md`. Los términos de `CONTEXT.md` (Parte, Participantes, Céntimos sobrantes).

**Test expectation:** none — documentación. Cada regla nueva ya tiene su test en U1 a U4.

**Verification:** cada regla nueva de `docs/domain-model.md` corresponde a un escenario de U1 a U4, y `ARCHITECTURE.md` describe el fichero tal como se escribe.

---

## Verification Contract

| Comprobación | Comando | Cuándo |
|---|---|---|
| Tipos estrictos | `pnpm typecheck` | Al terminar cada unidad y antes del PR |
| Tests | `pnpm test` | Al terminar cada unidad y antes del PR |
| Prueba a mano | `CUENTAS_DIR=<carpeta temporal> pnpm cuentas gasto anotar …` con AE1, AE2 y AE7, y `pnpm cuentas ayuda` | Después de U4 |

La `.cuentas/` del repo no se usa nunca, ni en tests ni en pruebas a mano.

---

## Definition of Done

- De R1 a R15 se cumplen, y de AE1 a AE11 tienen su test.
- `pnpm typecheck` y `pnpm test` pasan sin tests desactivados.
- Los tests actuales de `repartirIgual` y de `gasto anotar` siguen pasando sin cambiar lo que comprueban. Solo cambian el texto de uso de la ayuda y la descripción de la orden.
- Un gasto anotado a partes iguales se guarda con la misma forma que antes del cambio.
- No hay dependencias de ejecución nuevas. Todo el código, los mensajes y los documentos están en español.
- `docs/domain-model.md` y `ARCHITECTURE.md` describen el comportamiento y el formato reales.
- No queda código de intentos descartados ni funciones sin usar.
