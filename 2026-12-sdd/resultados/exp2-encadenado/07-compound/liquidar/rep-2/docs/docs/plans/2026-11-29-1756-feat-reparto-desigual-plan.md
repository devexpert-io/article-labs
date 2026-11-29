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

- **Objective:** un grupo puede anotar un gasto que no se reparte a partes iguales, por porcentajes o por partes, y los saldos de sus miembros reflejan ese reparto.
- **Means:** `gasto anotar` gana las opciones `--porcentajes` y `--partes`. Los tres repartos (iguales, porcentajes y partes) usan la misma regla de reparto por pesos, calculada en un solo punto del dominio (KTD1, KTD2).
- **Authority:** Product Contract (R-IDs) sobre Planning Contract. `docs/domain-model.md`, `ARCHITECTURE.md` y `AGENTS.md` mandan sobre este plan cuando choquen, salvo en la regla 4, que este plan reescribe (R13).
- **Execution profile:** un solo PR, Standard. Cinco unidades en orden U1 → U2 → U3 → U4, con U5 en cualquier momento.
- **Stop conditions:** parar y preguntar si cumplir un requisito obliga a cambiar cómo se guardan los gastos a partes iguales, a añadir dependencias de ejecución o a cambiar el resultado de algún reparto a partes iguales que ya existe.
- **Who finishes:** `ce-work` implementa y verifica. El commit y el PR los decide el usuario.
- **Open blockers:** ninguno.

---

## Product Contract

Product Contract preservation: sin cambios de alcance. R4 y el Summary se precisan: solo guardan pesos los gastos repartidos por porcentajes o por partes, como aprobó el usuario en KTD3. Las tres preguntas que estaban en `Deferred to Planning` se resolvieron en KTD3, KTD5 y KTD6, y se han quitado de Outstanding Questions.

### Summary

`gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20` y `--partes Ana=2,Bea=1` además del reparto a partes iguales. Cada gasto repartido por porcentajes o por partes recuerda sus pesos, así que `saldos` usa el reparto anotado. Los céntimos sobrantes se reparten por el resto mayor, que con pesos iguales da lo mismo que hoy.

### Problem Frame

Hoy un gasto solo se reparte a partes iguales entre sus participantes (regla 4 de `docs/domain-model.md`). Cuando un miembro consume el doble o el grupo acordó porcentajes, no hay forma de anotarlo: hay que partir el gasto en varios o compensar a mano con otros gastos. Los saldos dejan entonces de reflejar lo acordado, y la CLI existe precisamente para no hacer esas cuentas a mano.

Las partes no se guardan en el fichero del grupo: se recalculan cada vez a partir de los participantes (`ARCHITECTURE.md`, sección Datos). Por eso no basta con calcular bien la confirmación: el reparto tiene que quedar anotado en el gasto para que los saldos salgan bien siempre.

### Key Decisions

- **Un solo reparto por pesos para todo.** Porcentajes y partes son pesos; el reparto a partes iguales es el caso de pesos todos iguales. Una sola regla evita que el reparto igual y el desigual den resultados distintos para el mismo caso. Governs R1, R2, R3. (session-settled: user-approved — chosen over guardar las partes ya calculadas o el modo tal como se escribió: con pesos, la regla 4 actual sale como caso particular y no hay dos cálculos que mantener)
- **Céntimos sobrantes por el resto mayor, con empate por orden alfabético.** Es lo más cercano al reparto exacto y coincide con la regla 4 cuando todos pesan igual. Governs R2. (session-settled: user-directed — chosen over de uno en uno por orden alfabético, como la regla 4, y todo el sobrante al primero: los dos se alejan más del reparto exacto)
- **Porcentajes y partes enteros, sin ceros, y opciones excluyentes.** Mantiene la entrada simple y los errores claros. Governs R6, R7, R8, R9. (session-settled: user-approved — chosen over admitir porcentajes con decimales como `33,5`: complica la lectura de la lista sin una necesidad concreta)
- **Se guardan los pesos, no la forma en que se escribieron.** Ninguna orden muestra hoy un gasto ya anotado, así que distinguir porcentajes de partes no se vería en ningún sitio. Governs R4.

### Requirements

**Regla de reparto**

- R1. Cada participante de un gasto tiene un peso entero mayor que cero. Su parte exacta es el importe por su peso dividido entre la suma de los pesos.
- R2. Cada participante recibe primero su parte exacta redondeada hacia abajo, en céntimos. Los céntimos que sobran van de uno en uno a los participantes con mayor resto al redondear; si empatan, por el orden alfabético de la regla 13.
- R3. Un gasto sin pesos indicados (sin opción, o con `--participantes`) reparte con todos los pesos iguales, y el resultado es el mismo que da hoy la regla 4.
- R4. Cada gasto anotado con `--porcentajes` o `--partes` guarda los pesos de sus participantes; un gasto sin pesos cuenta con todos los pesos iguales (R3). Los saldos se calculan siempre con esos pesos (regla 8) y las partes de un gasto siguen sumando exactamente su importe (regla 5).
- R5. Los ficheros de grupo creados antes, con gastos sin pesos, se siguen leyendo; esos gastos cuentan como reparto a partes iguales.

**Opciones de `gasto anotar`**

- R6. `--porcentajes` recibe una lista `Nombre=valor` separada por comas. Los valores son enteros mayores que cero que suman exactamente 100. Si no suman 100, el error dice cuánto suman.
- R7. `--partes` recibe una lista `Nombre=valor` separada por comas. Los valores son enteros mayores que cero.
- R8. Con `--porcentajes` o `--partes`, los participantes son exactamente los que aparecen en la lista. Cada nombre se resuelve como hoy en `--participantes`: tiene que ser miembro del grupo, no se puede repetir y no distingue mayúsculas ni tildes. El pagador puede no estar en la lista.
- R9. `--porcentajes`, `--partes` y `--participantes` son excluyentes: si aparecen dos, la orden falla sin anotar nada.
- R10. Una entrada sin `=`, con un nombre vacío, o con un valor que no es un entero mayor que cero (incluido el cero) hace fallar la orden sin anotar nada, con un mensaje que dice qué entrada está mal.

**Mensajes, ayuda y documentos**

- R11. El mensaje de confirmación muestra las partes con el mismo formato y en el mismo orden alfabético que el reparto a partes iguales.
- R12. La ayuda y el uso de `gasto anotar` muestran las dos opciones nuevas y dejan de describir la orden como "a partes iguales".
- R13. `docs/domain-model.md` sustituye la regla 4 por la regla de reparto por pesos (R1–R3), con un ejemplo de porcentajes y otro de partes. `CONTEXT.md` y `ARCHITECTURE.md` se ajustan a que los gastos guardan pesos.

### Acceptance Examples

- AE1. **Covers R2, R7, R11.** **Given** el grupo Ana, Bea. **When** se anota 1,00 € con `--partes Ana=1,Bea=2`. **Then** las partes son Ana 0,33 € y Bea 0,67 €: el céntimo sobrante va a Bea, que tiene el mayor resto (0,67 frente a 0,33).
- AE2. **Covers R1, R6, R8.** **Given** el grupo Ana, Bea, Carlos, Dani. **When** se anota 10,00 € con `--porcentajes Ana=50,Bea=30,Carlos=20`. **Then** las partes son Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €, y Dani no participa.
- AE3. **Covers R2, R6.** **Given** el grupo Ana, Bea, Carlos. **When** se anota 10,01 € con `--porcentajes Ana=50,Bea=30,Carlos=20`. **Then** las partes son Ana 5,01 €, Bea 3,00 € y Carlos 2,00 €: el céntimo sobrante va a Ana, con resto 0,5.
- AE4. **Covers R3.** **Given** el grupo Ana, Bea, Carlos. **When** se anota 10,00 € sin opción de reparto, o con `--partes Ana=1,Bea=1,Carlos=1`. **Then** las partes son Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, como hoy.
- AE5. **Covers R4.** **Given** el gasto de AE1 pagado por Ana. **When** se consultan los saldos. **Then** Ana tiene +0,67 € y Bea -0,67 €.
- AE6. **Covers R5.** **Given** un fichero de grupo anterior con un gasto de 10,00 € entre Ana, Bea y Carlos sin pesos. **When** se consultan los saldos o se anota un gasto nuevo. **Then** el fichero se lee bien y ese gasto se reparte a partes iguales.
- AE7. **Covers R6.** **When** se anota con `--porcentajes Ana=50,Bea=40`. **Then** la orden falla, dice que los porcentajes suman 90 y no anota nada.
- AE8. **Covers R9, R10.** **When** se anota con `--partes Ana=2,Bea=0`, con `--partes Ana=2` y `--participantes Ana,Bea` a la vez, o con `--partes Ana=2,Bea`. **Then** cada caso falla con un mensaje sobre lo que está mal y no anota nada.
- AE9. **Covers R8.** **When** se anota con `--partes Ana=1,ana=2` o con un nombre que no es miembro del grupo. **Then** la orden falla igual que hoy con `--participantes` en esos casos.

### Scope Boundaries

- Porcentajes con decimales (`33,5`).
- Importes fijos por participante (`Ana=5,00`).
- Mostrar o recordar si un gasto se anotó por porcentajes o por partes.
- Editar el reparto de un gasto ya anotado (en el MVP un gasto no se edita).
- Una orden para listar gastos.
- Considerado y no construido: comprobar al leer el fichero que los pesos de un gasto sumen 100. El modo no se guarda (KTD3), así que el fichero no sabe si eran porcentajes. Cambiaría si una feature futura guardara el modo.

### Sources / Research

- `src/dominio/gasto.ts`: `repartirIgual`, hoy la única regla de reparto, y `resolverParticipantes`, que resuelve los nombres para R8.
- `src/dominio/saldo.ts`: `calcularSaldos` calcula las partes con `repartirIgual`. Es lo que R4 tiene que cambiar.
- `src/ordenes/gasto-anotar.ts`: opciones aceptadas y mensaje de confirmación (R11).
- `src/almacen.ts`: `validarGrupo` y `problemaDelGasto` validan cada gasto leído. Cubren R4 y R5.
- `ARCHITECTURE.md`, sección Datos: las partes no se guardan, y las features nuevas tienen que aceptar los ficheros anteriores.
- `docs/plans/2026-11-29-1745-feat-orden-saldos-plan.md`: la orden `saldos`, que consume este reparto.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **El reparto por pesos vive en `src/dominio/gasto.ts`, junto a `repartirIgual`, como función pura.** Recibe el importe y los participantes con sus pesos y devuelve las partes en orden alfabético (`compararNombres`), como hoy. `repartirIgual` se conserva como el caso de pesos iguales y delega en ella, así que sus tests actuales siguen probando la regla 4. No se crea un módulo nuevo: el reparto necesita `compararNombres`, que vive en `gasto.ts`, y separarlo crearía una importación circular. Covers R1, R2, R3.
- KTD2. **Un único punto calcula las partes de un gasto guardado.** Una función del dominio toma un `Gasto` y usa sus pesos o, si no tiene, pesos iguales. La usan `calcularSaldos` y la confirmación de `gasto anotar`, así que los saldos y lo que se muestra no pueden divergir. Covers R3, R4, R5, R11.
- KTD3. **Los pesos se guardan como una lista opcional en el gasto, alineada con `participantes` y solo cuando se usa `--porcentajes` o `--partes`.** Un gasto a partes iguales se guarda exactamente como hoy, sin el campo. Así los ficheros anteriores son válidos sin migración y los tests que comparan el fichero no cambian. Los valores se guardan tal como se escribieron: 50/30/20 queda como 50/30/20, sin simplificar. Covers R4, R5. (session-settled: user-approved — chosen over guardar pesos también en los gastos a partes iguales: cambiaría el formato de todos los gastos sin aportar nada)
- KTD4. **La aritmética del reparto se hace en enteros, con `BigInt` para los productos intermedios.** `importe × peso` y la suma de pesos pueden pasar de `Number.MAX_SAFE_INTEGER` con importes o pesos grandes. Los restos se comparan como enteros con el mismo denominador, así que el desempate es exacto y nunca se usan decimales (regla 1). Las partes resultantes caben en `number` porque no superan el importe. `tsconfig.json` ya apunta a ES2022, que incluye `BigInt`. Covers R1, R2.
- KTD5. **Leer las entradas `Nombre=valor` y validar los pesos es dominio; la exclusión entre opciones es de la orden.** La orden separa la lista por comas y pasa las entradas y la forma del reparto (porcentajes o partes) a `anotarGasto`. El dominio recorta los espacios alrededor del nombre y del valor, como `--participantes`. Acepta solo dígitos en el valor y rechaza un valor que no sea un entero seguro mayor que cero. Comprueba que los porcentajes sumen 100 y resuelve los nombres con `resolverParticipantes`, así que un nombre repetido o ajeno da el mismo mensaje que hoy (R8). Covers R6, R7, R8, R10. (session-settled: user-approved — chosen over no admitir espacios: `--participantes` ya los admite)
- KTD6. **Textos de los errores nuevos.** Siguen el estilo de los de `gasto anotar` y no nombran opciones de la CLI desde el dominio:
  - Porcentajes que no suman 100: `Los porcentajes tienen que sumar 100 y suman 90.`
  - Entrada no válida: `"Bea=0" no es válido en el reparto por partes. Escribe Nombre=número, con un número entero mayor que cero.` La forma dice "por porcentajes" o "por partes". El mismo texto vale para `"Bea"` y `"=2"`.
  - Entrada vacía (`Ana=2,`): `Hay una entrada vacía en el reparto por partes.`
  - Dos opciones de reparto, desde la orden: `Usa solo una de estas opciones: --participantes, --porcentajes o --partes.`, seguido de la línea `Uso:` como los demás errores de opciones.
  Covers R6, R9, R10.

### High-Level Technical Design

Un solo cálculo alimenta las dos salidas. El diagrama muestra de dónde salen los pesos y quién los consume.

```mermaid
flowchart TB
  O[gasto anotar: --participantes / --porcentajes / --partes] --> A[anotarGasto: valida entradas y resuelve nombres]
  A --> G[Gasto con participantes y, si hay, pesos]
  G --> F[(fichero del grupo)]
  F --> L[leerGrupo: valida pesos opcionales]
  G --> P[partes del gasto: pesos o pesos iguales]
  L --> P
  P --> R[reparto por pesos: resto mayor y empate alfabético]
  R --> C[confirmación de gasto anotar]
  R --> S[calcularSaldos]
```

---

## Implementation Units

### U1. Reparto por pesos en el dominio

- **Goal:** la regla de reparto por pesos, el caso de pesos iguales que delega en ella y el punto único que calcula las partes de un gasto guardado, usado ya por `calcularSaldos`.
- **Requirements:** R1, R2, R3, R4, R5. KTD1, KTD2, KTD4. La regla del resto mayor y el reparto por pesos son session-settled en Key Decisions (Governs R1, R2, R3).
- **Dependencies:** ninguna.
- **Files:**
  - modificar `src/dominio/gasto.ts` (campo opcional de pesos en `Gasto`, reparto por pesos, `repartirIgual` delegando, partes de un gasto)
  - modificar `src/dominio/saldo.ts`
  - modificar `tests/gasto.test.ts`
  - modificar `tests/saldo.test.ts`
- **Approach:**
  1. Para cada participante: `base = floor(importe × peso / suma)` y `resto = (importe × peso) mod suma`, en `BigInt` (KTD4).
  2. Repartir `importe − Σ base` céntimos de uno en uno, por resto descendente y, en empate, por `compararNombres`.
  3. Devolver las partes en orden alfabético, como `repartirIgual` hoy.
  4. `repartirIgual` llama al reparto por pesos con todos los pesos a 1.
  5. `calcularSaldos` deja de llamar a `repartirIgual` y usa las partes del gasto (KTD2).
  6. Actualizar el comentario de cabecera de `gasto.ts` con las reglas que implementa.
- **Patterns to follow:** `repartirIgual` y sus tests en `tests/gasto.test.ts`, incluido el test que recorre muchos importes.
- **Test scenarios:** en `tests/gasto.test.ts` y `tests/saldo.test.ts`. Prueban la regla sin CLI ni ficheros. No prueban cómo llegan los pesos desde la CLI.
  - Covers AE1. 100 céntimos con Ana=1, Bea=2: Ana 33, Bea 67.
  - Covers AE3. 1001 céntimos con Ana=50, Bea=30, Carlos=20: Ana 501, Bea 300, Carlos 200.
  - 1000 céntimos con Ana=50, Bea=30, Carlos=20: 500, 300, 200 exactos.
  - Empate de restos con pesos distintos: 2 céntimos con Bea=1, Ana=1, Carlos=2 da una base de 0, 0 y 1 y sobra 1 céntimo. Ana y Bea empatan con resto 2/4 frente a 0 de Carlos, y el céntimo va a Ana por orden alfabético: Ana 1, Bea 0, Carlos 1.
  - El resto mayor gana al orden alfabético: 5 céntimos con Bea=1, Ana=1, Carlos=2 da una base de 1, 1 y 2. El céntimo sobrante va a Carlos, con resto 2/4 frente a 1/4: Ana 1, Bea 1, Carlos 3.
  - Covers AE4. Pesos todos iguales dan exactamente lo mismo que los casos actuales de `repartirIgual` (10,00 € entre tres, 10,02 € entre Ángel, Bea, carlos y Dani).
  - Recorrido de muchos importes y combinaciones de pesos: las partes suman el importe y cada parte está a menos de un céntimo de su parte exacta.
  - Importe y pesos grandes (por ejemplo `Number.MAX_SAFE_INTEGER` céntimos con pesos 3 y 7): las partes suman exactamente el importe.
  - Partes de un gasto sin pesos son las de `repartirIgual`. Con pesos, las del reparto por pesos.
  - Covers AE5. `calcularSaldos` con un gasto de 100 céntimos que paga Ana con pesos Ana=1, Bea=2: Ana +67, Bea -67, y suman cero.
  - Los tests actuales de `tests/saldo.test.ts` siguen pasando sin cambios.
- **Verification:** los tests de dominio pasan, los de `repartirIgual` sin tocarlos, y `src/dominio/` no importa nada de fuera.

### U2. Porcentajes y partes en `anotarGasto`

- **Goal:** `anotarGasto` acepta un reparto por porcentajes o por partes, lo valida y devuelve el gasto con sus participantes y pesos.
- **Requirements:** R6, R7, R8, R10. KTD5, KTD6. Las reglas de validación son session-settled en Key Decisions (Governs R6, R7, R8, R9).
- **Dependencies:** U1.
- **Files:**
  - modificar `src/dominio/gasto.ts`
  - modificar `tests/gasto.test.ts`
- **Approach:**
  1. `DatosDelGasto` gana un reparto opcional con su forma (porcentajes o partes) y sus entradas sin separar. Cómo excluir `participantes` en el tipo lo decide el implementador. La orden garantiza R9.
  2. Para cada entrada: si está vacía, error de entrada vacía. Si no, partir por el primer `=`, recortar los espacios y validar el nombre y el valor (KTD5, KTD6).
  3. Resolver los nombres con `resolverParticipantes`, que conserva el orden escrito y da los mensajes de hoy para repetidos y ajenos.
  4. Con porcentajes, comprobar que suman 100.
  5. El gasto guarda los participantes en el orden de la lista y los pesos alineados (KTD3). Sin reparto, el gasto sale igual que hoy, sin pesos.
- **Patterns to follow:** `resolverParticipantes` y el `it.each` de errores de `anotarGasto` en `tests/gasto.test.ts`.
- **Test scenarios:**
  - Covers AE2. Porcentajes Ana=50, Bea=30, Carlos=20 en un grupo de cuatro: participantes Ana, Bea y Carlos, pesos 50, 30 y 20.
  - Partes ` ana = 2 , Béa=1`: participantes `Ana` y `Bea` con pesos 2 y 1.
  - Un solo participante (`Ana=100` en porcentajes, `Ana=1` en partes) es válido.
  - El pagador puede no estar en la lista.
  - Sin reparto, el gasto no tiene pesos, igual que hoy.
  - Covers AE7. Porcentajes Ana=50, Bea=40: error `Los porcentajes tienen que sumar 100 y suman 90.`
  - Covers AE8. Errores de entrada con su texto exacto según KTD6, con `Bea=0`, `Bea`, `=2`, `Bea=1,5` (deja una entrada `5`), `Bea=-1`, `Bea=dos`, una entrada vacía y un valor mayor que `Number.MAX_SAFE_INTEGER`.
  - Covers AE9. `Ana=1,ana=2` da `Ana aparece más de una vez entre los participantes.`, y `Dani=1` da `"Dani" no es miembro del grupo "Piso Lavapiés".`
  - El grupo que recibe no cambia.
- **Verification:** los tests de `anotarGasto` pasan, los actuales sin cambios.

### U3. Pesos en el fichero del grupo

- **Goal:** el almacén guarda y lee los pesos de los gastos que los tienen, y sigue leyendo los gastos sin pesos.
- **Requirements:** R4, R5. KTD3.
- **Dependencies:** U1.
- **Files:**
  - modificar `src/almacen.ts`
  - modificar `tests/gasto-anotar.test.ts` (escenarios de fichero ilegible)
- **Approach:**
  1. Guardar no cambia: el gasto se serializa tal cual y un gasto sin pesos no lleva el campo.
  2. `problemaDelGasto` acepta un gasto sin pesos. Si los tiene, exige una lista de la misma longitud que `participantes`, con enteros seguros mayores que cero. Si no, devuelve un motivo como `los pesos del gasto 3 no son enteros mayores que cero, uno por participante`.
  3. Actualizar el comentario de `leerGrupo` sobre ficheros anteriores.
- **Patterns to follow:** las comprobaciones de `participantes` en `problemaDelGasto`, y los escenarios de fichero ilegible de `tests/gasto-anotar.test.ts`.
- **Test scenarios:** a través de `ejecutar`, con un fichero escrito a mano en la carpeta temporal. Prueban la lectura real del fichero, no el reparto.
  - Covers AE6. Un fichero con un gasto sin pesos se lee, y un gasto nuevo se anota sin perder el anterior.
  - Un fichero con pesos válidos se lee y `saldos` los usa.
  - Pesos con otra longitud que `participantes`, con un cero, con un decimal o que no son una lista: `ilegible` con el mismo mensaje de "no se puede leer" que los demás, y el fichero no cambia.
- **Verification:** los escenarios de lectura pasan y los tests actuales de fichero siguen pasando sin cambios.

### U4. Opciones nuevas en `gasto anotar`, confirmación y ayuda

- **Goal:** la orden acepta `--porcentajes` y `--partes`, rechaza combinarlas, confirma con las partes reales y lo explica en la ayuda.
- **Requirements:** R9, R11, R12, y de punta a punta R1–R8 y R10. KTD2, KTD6.
- **Dependencies:** U2, U3.
- **Files:**
  - modificar `src/ordenes/gasto-anotar.ts`
  - modificar `src/cli.ts` (descripción de la orden)
  - modificar `tests/gasto-anotar.test.ts`
  - modificar `tests/saldos.test.ts`
  - modificar `tests/cli.test.ts`
- **Approach:**
  1. Añadir `porcentajes` y `partes` a las opciones permitidas.
  2. Si hay más de una de `participantes`, `porcentajes` y `partes`, `falloDeUso` con el texto de KTD6.
  3. Separar el valor por comas y pasarlo a `anotarGasto` con su forma.
  4. La confirmación usa las partes del gasto (KTD2) en lugar de `repartirIgual`.
  5. El uso pasa a ser `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`.
  6. La descripción pasa a "anota un gasto y lo reparte entre sus participantes".
  7. Actualizar el comentario de cabecera de `gasto-anotar.ts`.
- **Patterns to follow:** `tests/gasto-anotar.test.ts` (helper `cuentas`, `crearPiso`, salida exacta, comprobar que el fichero no cambia tras un error).
- **Test scenarios:** a través de `ejecutar` con carpeta temporal. Prueban la orden de punta a punta salvo `src/main.ts`.
  - Covers AE1. Grupo Ana, Bea. `--importe 1,00 --pagador Ana --partes Ana=1,Bea=2` da `codigo: 0` y una salida que termina en `Partes: Ana 0,33 € y Bea 0,67 €.`. El fichero guarda participantes `["Ana", "Bea"]` y pesos `[1, 2]`.
  - Covers AE2. `--porcentajes Ana=50,Bea=30,Carlos=20` en un grupo de cuatro: `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`
  - Covers AE3. 10,01 € con los mismos porcentajes: `Partes: Ana 5,01 €, Bea 3,00 € y Carlos 2,00 €.`
  - Lista escrita fuera de orden (`--partes Carlos=1,Ana=1`): la confirmación sale en orden alfabético.
  - Forma `--partes=Ana=2,Bea=1` (con `=`) funciona igual.
  - Covers AE4. Sin opción de reparto, los escenarios actuales dan la misma salida y el mismo fichero, sin pesos.
  - Covers AE5. Tras el gasto de AE1, `saldos` muestra Ana `+0,67 €` y Bea `-0,67 €`.
  - Covers AE7. `--porcentajes Ana=50,Bea=40`: `codigo: 1`, el mensaje de la suma, y el fichero no cambia.
  - Covers AE8. `--partes Ana=2 --participantes Ana,Bea`, y `--porcentajes` con `--partes`: `codigo: 1`, el texto de KTD6 y la línea `Uso:`. El fichero no cambia.
  - Covers AE8. `--partes Ana=2,Bea=0` y `--partes Ana=2,Bea`: `codigo: 1` con el mensaje de entrada, y el fichero no cambia.
  - Covers AE9. Nombre repetido o ajeno en `--partes`: el mismo mensaje que con `--participantes`.
  - En `tests/cli.test.ts`, la ayuda muestra el uso nuevo y la descripción nueva.
- **Verification:** los tests pasan, y `pnpm cuentas gasto anotar` con `CUENTAS_DIR` en una carpeta temporal da las salidas de AE1 y AE2.

### U5. Documentos de dominio y arquitectura

- **Goal:** los documentos describen el reparto por pesos y el campo nuevo del fichero.
- **Requirements:** R13.
- **Dependencies:** ninguna. Conviene cerrarla después de U1–U4 para que describa lo construido.
- **Files:**
  - modificar `docs/domain-model.md`
  - modificar `CONTEXT.md`
  - modificar `ARCHITECTURE.md`
- **Approach:**
  1. `docs/domain-model.md`: reescribir la regla 4 como reparto por pesos, con el resto mayor y el empate de la regla 13, y con los ejemplos de AE1 y AE2. El ejemplo actual de 10,00 € entre tres sigue siendo válido como caso de pesos iguales.
  2. `docs/domain-model.md`: ampliar el concepto Gasto con los pesos y añadir a Edge Cases el empate de restos.
  3. `CONTEXT.md`: añadir el término `Peso` y ajustar `Parte` y `Céntimos sobrantes`.
  4. `ARCHITECTURE.md`: el fichero tiene `pesos` opcional en cada gasto, las partes se recalculan con el reparto por pesos, y la lista de `src/dominio/` sigue igual.
- **Test expectation:** none -- solo documentación. Las reglas que describe ya las prueban U1 y U2.
- **Verification:** ningún documento habla ya de reparto "solo a partes iguales". La regla 4 y sus ejemplos coinciden con los tests de U1.

---

## Verification Contract

| Comprobación | Qué prueba |
|---|---|
| `pnpm typecheck` | TypeScript estricto sin errores, incluido el uso de `BigInt` |
| `pnpm test` | Regla de reparto y saldos (U1), validación de entradas (U2), lectura del fichero (U3) y orden de punta a punta (U4) |
| `CUENTAS_DIR=$(mktemp -d) pnpm cuentas ...` | Prueba a mano: crear un grupo, anotar AE1 y AE2, ver los `saldos`. Nunca contra la `.cuentas/` del repo |
| `pnpm cuentas ayuda` | El uso y la descripción nuevos aparecen en la ayuda |

## Definition of Done

- R1–R13 se cumplen y cada AE tiene al menos un test que lo prueba.
- `pnpm typecheck` y `pnpm test` pasan. Los tests actuales siguen sin cambios salvo el del texto de uso en `tests/cli.test.ts`.
- Un gasto anotado sin `--porcentajes` ni `--partes` se guarda byte a byte como antes.
- No hay dependencias de ejecución nuevas.
- Identificadores, mensajes y comentarios en español, con los términos de `CONTEXT.md` (`Miembro`, `Parte`, `Peso`).
- No queda código de intentos abandonados ni ficheros sueltos en el diff.
