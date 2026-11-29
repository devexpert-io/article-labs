---
title: Céntimos sobrantes para el pagador - Plan
type: feat
date: 2026-11-29
topic: sobrantes-al-pagador
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Céntimos sobrantes para el pagador - Plan

## Goal Capsule

- **Objetivo:** en un gasto a partes iguales que no se divide exacto, el céntimo de más lo paga quien adelantó el dinero y no el participante que va primero en el alfabeto.
- **Medio:** el reparto a partes iguales conoce al pagador y ordena los céntimos sobrantes empezando por él (KTD1, KTD2).
- **Autoridad:** mandan los requisitos R1–R7 de este plan. Donde contradicen la regla 4 de `docs/domain-model.md`, la regla se reescribe (R7). Las convenciones de `AGENTS.md` y `ARCHITECTURE.md` mandan sobre la forma del código.
- **Perfil de ejecución:** un solo PR con U1–U3, en ese orden.
- **Condiciones de parada:** parar y preguntar si cambia el resultado de algún test de `--porcentajes` o `--partes`, o si hiciera falta cambiar lo que se guarda o se valida en los ficheros de los grupos.
- **Quién termina:** `ce-work` o una persona implementa, verifica con el Verification Contract y entrega el PR.
- **Bloqueos abiertos:** ninguno.
- **Preservación del Product Contract:** sin cambios de alcance. La única pregunta "Deferred to Planning" (qué tests cambian) se resuelve en U1 y U2 y se quita de Outstanding Questions.

---

## Product Contract

### Summary

En el reparto a partes iguales, si el pagador está entre los participantes, se lleva el primer céntimo sobrante. Los que queden van de uno en uno por orden alfabético entre los demás participantes. Si el pagador no participa, los sobrantes se reparten como ahora. La regla vale para todos los gastos, también los ya anotados.

### Problem Frame

Hoy, cuando un gasto a partes iguales no se divide exacto, los céntimos sobrantes van por orden alfabético, porque a partes iguales todos los restos empatan (regla 4). En una cena de 10,00 € que paga Carlos entre Ana, Bea y Carlos, Ana paga 3,34 € y Carlos solo 3,33 €, aunque Carlos es quien adelantó el dinero. Quien adelanta ya pone el total y es el que tiene que cuadrar las cuentas, así que lo natural es que asuma también el céntimo que no se puede repartir.

### Key Decisions

- **El pagador se lleva como mucho un céntimo; el resto sigue el orden alfabético.** Se mantiene que nadie paga más de un céntimo por encima de su parte exacta. Governs R2. (session-settled: user-directed — chosen over darle todos los céntimos sobrantes al pagador: así nadie recibe más de un céntimo de más.)
- **Si el pagador no participa, no se lleva nada.** No tiene parte a la que sumar el céntimo, así que los sobrantes se reparten entre los participantes como hasta ahora. Governs R3. (session-settled: user-approved — chosen over otro destino que propusiera el usuario: el reparto entre los participantes tiene que seguir sumando el importe.)
- **La regla nueva vale también para los gastos ya anotados.** Las partes no se guardan y se recalculan siempre, así que no hace falta guardar en cada gasto qué regla se usó. Governs R5. (session-settled: user-directed — chosen over aplicar la regla nueva solo a los gastos que se anoten a partir de ahora: esa opción obligaba a guardar en cada gasto qué regla se usó, y se aceptó a cambio que algún saldo ya liquidado se mueva un céntimo.)
- **Solo cambia el reparto a partes iguales.** `--porcentajes` y `--partes` siguen repartiendo por mayor resto y orden alfabético, aunque todos los pesos sean iguales. Governs R4.

### Requirements

**Reparto a partes iguales**

- R1. Las partes se siguen calculando como ahora: el importe entre el número de participantes, redondeado hacia abajo a céntimos. Las partes de un gasto suman exactamente su importe (regla 5).
- R2. Si sobran céntimos y el pagador está entre los participantes, el primer céntimo sobrante es para el pagador. Los que queden van de uno en uno a los demás participantes, por orden alfabético según la regla 13.
- R3. Si el pagador no está entre los participantes, los céntimos sobrantes van de uno en uno a los participantes por orden alfabético según la regla 13, como hasta ahora.
- R4. Los gastos anotados con `--porcentajes` o `--partes` se reparten igual que ahora (reglas 4 y 14), aunque los pesos sean todos iguales.

**Gastos ya anotados**

- R5. R2 y R3 se aplican a todos los gastos a partes iguales del grupo, también a los anotados antes del cambio. Los saldos y la liquidación usan la regla nueva, y no cambia nada en los datos guardados.

**Mensajes y documentos**

- R6. La confirmación de `gasto anotar` muestra las partes calculadas según R2 y R3. El formato del mensaje no cambia.
- R7. La regla 4 de `docs/domain-model.md` describe R2 y R3, y su ejemplo dice quién paga. Los escenarios y casos límite de ese documento que dependen del reparto a partes iguales son coherentes con la regla nueva. El caso límite "nadie recibe más de un céntimo de más" sigue siendo cierto.

### Acceptance Examples

- AE1. **Covers R2.** **Given:** cena de 10,00 € que paga Carlos entre Ana, Bea y Carlos. **Then:** Carlos 3,34 €, Ana 3,33 € y Bea 3,33 €. Saldos: Carlos +6,66 €, Ana -3,33 € y Bea -3,33 €.
- AE2. **Covers R2.** **Given:** 10,01 € que paga Carlos entre Ana, Bea y Carlos, así que sobran 2 céntimos. **Then:** Carlos 3,34 €, Ana 3,34 € y Bea 3,33 €. El segundo céntimo va a Ana, que es la primera por orden alfabético después del pagador.
- AE3. **Covers R2.** **Given:** 10,00 € que paga Ana entre Ana, Bea y Carlos. **Then:** Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, igual que con la regla de antes porque el pagador ya iba primero.
- AE4. **Covers R3.** **Given:** 10,01 € que paga Carlos entre Ana y Bea. **Then:** Ana 5,01 € y Bea 5,00 €. Carlos no tiene parte.
- AE5. **Covers R4.** **Given:** 10,00 € que paga Carlos con `--partes Ana=1,Bea=1,Carlos=1`. **Then:** Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, por orden alfabético como hasta ahora.
- AE6. **Covers R5.** **Given:** un grupo que ya tenía guardado el gasto de AE1 de antes del cambio. **When:** se piden los saldos. **Then:** salen Carlos +6,66 €, Ana -3,33 € y Bea -3,33 €, y no Carlos +6,67 € y Ana -3,34 €.

### Scope Boundaries

- No se avisa en la CLI cuando un saldo cambia porque cambia la regla. Un grupo que ya estaba liquidado puede ver saldos de ±0,01 € y una liquidación con pagos de un céntimo.
- No se guarda en cada gasto qué regla de reparto se usó.
- El reparto por porcentajes y por partes no cambia (R4).

### Sources / Research

- `src/dominio/gasto.ts:38`: hoy `repartirIgual` es `repartirPorPesos` con todos los pesos a 1 y no conoce al pagador.
- `src/dominio/gasto.ts:69`: `partesDelGasto` elige el reparto según haya pesos o no. Lo usan `src/dominio/saldo.ts:20` y `src/ordenes/gasto-anotar.ts:65`, así que las partes se recalculan siempre y no se guardan.
- `docs/domain-model.md`: reglas 4, 5, 13 y 14, el escenario "Cena de 10,00 € que paga Ana" y el caso límite de los céntimos sobrantes.
- `docs/plans/2026-11-29-2104-feat-reparto-desigual-plan.md`: plan que introdujo el reparto por pesos y la regla de mayor resto (R10 de ese plan).

---

## Planning Contract

### Key Technical Decisions

- KTD1. **`repartirIgual` recibe el pagador y deja de apoyarse en `repartirPorPesos`.** `partesDelGasto` le pasa `gasto.pagador`, y `repartirPorPesos` no cambia (R4). Con todos los pesos a 1, los restos empatan siempre y el desempate alfabético no dejaría sitio al pagador. Governs R1, R2, R3, R4.
- KTD2. **El pagador se reconoce por igualdad exacta con un participante.** `anotarGasto` resuelve pagador y participantes a los nombres guardados del grupo, y `leerGrupo` rechaza un fichero cuyo pagador o participantes no sean exactamente miembros. Por eso no hace falta comparar con `claveDeNombre`. Governs R2, R3.
- KTD3. **Los céntimos sobrantes se dan siguiendo un orden fijo.** Va primero el pagador, si participa, y después el resto de participantes ordenados con `compararNombres` (regla 13). Cada uno de los primeros tantos como céntimos sobren recibe un céntimo, y la salida sigue ordenada alfabéticamente, como ahora. Como sobran menos céntimos que participantes, nadie recibe dos. Governs R2, R3.
- KTD4. **No se toca lo que se guarda.** Un gasto a partes iguales sigue guardándose sin `pesos` ni marca de regla. `src/almacen.ts` no cambia, y los ficheros que ya existen se leen igual y se reparten con la regla nueva. Governs R5.

### Assumptions

- La confirmación de `gasto anotar` (`src/ordenes/gasto-anotar.ts:65`) ya calcula las partes con `partesDelGasto` y las enumera por orden alfabético, así que R6 se cumple sin tocar la orden.
- `tests/saldo.test.ts`, `tests/saldos.test.ts` y `tests/liquidar.test.ts` no cambian de resultado. Los gastos a partes iguales que tienen con sobrantes los paga Ana, que ya va primera, o salen exactos. La prueba de que los saldos suman cero sigue valiendo.

---

## Implementation Units

### U1. Reparto a partes iguales con el pagador

- **Goal:** el reparto a partes iguales da el primer céntimo sobrante al pagador cuando participa.
- **Requirements:** R1, R2, R3, R4, R5. AE1–AE5.
- **Dependencies:** ninguna.
- **Files:** `src/dominio/gasto.ts`, `tests/gasto.test.ts`.
- **Approach:**
  1. `repartirIgual` pasa a recibir también el pagador y reparte por su cuenta: la parte base es el importe entre el número de participantes, y los sobrantes se dan según KTD3.
  2. `partesDelGasto` pasa `gasto.pagador` a `repartirIgual` (KTD1).
  3. El comentario de cabecera de `gasto.ts` y el de `repartirIgual` describen la regla nueva.
  4. Los tests de `repartirIgual` y `partesDelGasto` pasan el pagador. El test "10,00 € con pesos iguales da lo mismo que el reparto a partes iguales" deja de ser cierto en general y se sustituye por el de AE5.
- **Execution note:** escribir primero los tests de AE1 y AE2 contra el dominio y verlos fallar.
- **Patterns to follow:** las partes en céntimos enteros y ordenadas con `compararNombres`, como ya hace `repartirPorPesos`.
- **Test scenarios:**
  - Covers AE1. 1000 céntimos que paga Carlos entre Carlos, Bea y Ana: Ana 333, Bea 333 y Carlos 334, en ese orden.
  - Covers AE2. 1001 céntimos que paga Carlos entre Ana, Bea y Carlos: Ana 334, Bea 333 y Carlos 334.
  - Covers AE3. 1000 céntimos que paga Ana entre los tres: Ana 334, Bea 333 y Carlos 333.
  - Covers AE4. 1001 céntimos que paga Carlos entre Ana y Bea: Ana 501 y Bea 500.
  - 1002 céntimos que paga Dani entre Bea, carlos, Ángel y Dani: Ángel 251, Bea 250, carlos 250 y Dani 251. El orden alfabético después del pagador no distingue mayúsculas ni tildes.
  - 1 céntimo que paga Carlos entre Bea, Ana y Carlos: Carlos 1, Ana 0 y Bea 0.
  - 999 céntimos con un solo participante que es el pagador: se lleva 999.
  - Propiedad: para importes de 1 a 2000 y de 1 a 6 participantes, con el pagador dentro y con el pagador fuera, las partes suman el importe y la diferencia entre la mayor y la menor no pasa de un céntimo. Si sobran céntimos y el pagador participa, la parte del pagador es la mayor.
  - Covers AE5. `repartirPorPesos(1000, ["Carlos", "Bea", "Ana"], [1, 1, 1])` sigue dando Ana 334, Bea 333 y Carlos 333, y `repartirIgual` con pagador Carlos da otra cosa.
  - `partesDelGasto` de un gasto sin pesos que paga Carlos entre los tres da Carlos 334.
  - Los demás tests de `repartirPorPesos` que ya existen no cambian. La única excepción es el de pesos iguales, que el paso 4 sustituye por el de AE5.
- **Verification:** los tests de `tests/gasto.test.ts` pasan, y los de `repartirPorPesos` lo hacen sin haber cambiado, salvo el de pesos iguales que sustituye el paso 4.

### U2. Escenarios de la CLI con la regla nueva

- **Goal:** las órdenes `gasto anotar` y `saldos` muestran las partes y los saldos con la regla nueva, también para gastos guardados antes del cambio.
- **Requirements:** R5, R6. AE1, AE6.
- **Dependencies:** U1.
- **Files:** `tests/gasto-anotar.test.ts`, `tests/saldos.test.ts`.
- **Approach:**
  1. En `tests/gasto-anotar.test.ts`, el escenario 1 pasa a esperar el céntimo para Carlos, y el título deja de decir "es para Ana aunque pague Carlos".
  2. El escenario 2 pasa a esperar el primer céntimo para Dani, el pagador, y el segundo para Ángel.
  3. En `tests/saldos.test.ts`, un escenario nuevo escribe a mano el fichero del grupo con un gasto a partes iguales sin `pesos`, como lo dejaba la versión anterior, y pide los saldos.
- **Patterns to follow:** las pruebas a través de `ejecutar` con una carpeta temporal en `CUENTAS_DIR`. `tests/saldos.test.ts` ya importa `writeFileSync`.
- **Test scenarios:**
  - Covers AE1. `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Carlos` responde `Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`, y el fichero guarda el gasto igual que ahora, sin `pesos`.
  - `gasto anotar "Viaje a Oporto" "Peaje" --importe 10,02 --pagador Dani` responde `Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`
  - Covers AE6. Un fichero escrito a mano con la cena de 10,00 € que paga Carlos entre los tres, sin `pesos`. `saldos` responde `Carlos +6,66 €`, `Ana -3,33 €` y `Bea -3,33 €`, una línea por miembro, y el fichero no cambia.
- **Verification:** `tests/gasto-anotar.test.ts` y `tests/saldos.test.ts` pasan, y los demás ficheros de tests siguen pasando sin cambios.

### U3. Regla 4 en el modelo del dominio

- **Goal:** `docs/domain-model.md` describe la regla nueva de los céntimos sobrantes.
- **Requirements:** R7.
- **Dependencies:** U1.
- **Files:** `docs/domain-model.md`.
- **Approach:**
  1. La regla 4 separa los dos casos. A partes iguales se aplican R2 y R3. Por porcentajes o por partes se sigue usando el mayor resto con desempate alfabético.
  2. El ejemplo de la regla 4 dice quién paga, con el caso de AE1.
  3. En "Important Scenarios" la cena que paga Ana se queda como está, porque sigue siendo correcta, y se añade la cena de AE1 que paga Carlos.
  4. En "Edge Cases", el caso "Importe que no se divide exacto" sigue siendo cierto. Se añade el pagador que no participa con sobrantes (AE4).
- **Test expectation:** ninguno. Es documentación, y las reglas que describe las prueban U1 y U2.
- **Verification:** la regla 4, los escenarios y los casos límite cuadran con AE1–AE5, y ningún ejemplo del documento contradice la regla nueva.

---

## Verification Contract

| Comprobación | Comando o paso | Prueba |
|---|---|---|
| Tipos | `pnpm typecheck` | La nueva firma de `repartirIgual` compila en todas sus llamadas |
| Tests | `pnpm test` | U1 y U2, y que los tests de `--porcentajes`, `--partes`, saldos y liquidar siguen pasando sin cambios |
| A mano | Con `CUENTAS_DIR` en una carpeta temporal: crear un grupo Ana, Bea y Carlos, anotar 10,00 € pagados por Carlos y pedir `pnpm cuentas saldos` | Carlos +6,66 €, Ana -3,33 € y Bea -3,33 € |

---

## Definition of Done

- R1–R7 se cumplen y AE1–AE6 tienen su test (U1, U2) o su reflejo en el documento (U3).
- `pnpm typecheck` y `pnpm test` pasan.
- No ha cambiado ningún test de `repartirPorPesos` ni de `--porcentajes` o `--partes`. La única excepción es "10,00 € con pesos iguales da lo mismo que el reparto a partes iguales", que U1 (paso 4) sustituye por el de AE5. Su comprobación de `repartirPorPesos` sigue dando el mismo resultado.
- `src/almacen.ts` y el formato de los ficheros de los grupos no han cambiado.
- No queda código de intentos descartados ni comentarios que describan la regla antigua del reparto a partes iguales.
