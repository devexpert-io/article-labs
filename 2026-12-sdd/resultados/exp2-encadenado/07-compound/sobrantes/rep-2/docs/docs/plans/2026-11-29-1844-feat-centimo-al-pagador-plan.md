---
title: Céntimo sobrante para el pagador - Plan
type: feat
date: 2026-11-29
topic: centimo-al-pagador
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Céntimo sobrante para el pagador - Plan

## Goal Capsule

- **Objective:** en un gasto a partes iguales, el céntimo que sobra al repartir lo paga quien adelantó el dinero, no quien va primero por orden alfabético.
- **Means:** el reparto a partes iguales recibe el pagador y lo pone el primero en la cola de los sobrantes. El reparto por pesos no se toca (KTD1, KTD2).
- **Authority:** Product Contract (R-IDs) sobre Planning Contract. `docs/domain-model.md`, `ARCHITECTURE.md` y `AGENTS.md` mandan sobre este plan cuando choquen, salvo en la regla 4 y sus casos límite, que este plan reescribe (R8).
- **Execution profile:** un solo PR, Lightweight. Tres unidades en orden U1 → U2, con U3 en cualquier momento.
- **Stop conditions:** parar y preguntar si cumplir un requisito obliga a cambiar el formato del fichero del grupo o el resultado de algún gasto repartido por porcentajes o por partes.
- **Who finishes:** `ce-work` implementa y verifica. El commit y el PR los decide el usuario.
- **Open blockers:** ninguno.

---

## Product Contract

Product Contract preservation: sin cambios.

### Summary

En el reparto a partes iguales, el pagador pasa a ser el primero en recibir un céntimo sobrante cuando participa en el gasto. Los demás sobrantes siguen yendo de uno en uno por orden alfabético, y nadie recibe más de un céntimo de más. Porcentajes y partes no cambian. La regla vale también para los gastos ya anotados.

### Problem Frame

Hoy los céntimos que sobran de un gasto a partes iguales van por orden alfabético (regla 4 de `docs/domain-model.md`). Con 10,00 € entre Ana, Bea y Carlos que paga Carlos, Ana paga 3,34 € y Carlos 3,33 €: Ana pone un céntimo de más por cómo se escribe su nombre, sin haber adelantado nada. El orden alfabético es un desempate arbitrario y el grupo no tiene forma de cambiarlo.

En porcentajes y partes el sobrante va a quien más perdió al redondear, un criterio con sentido propio que se eligió a propósito en `docs/plans/2026-11-29-1756-feat-reparto-desigual-plan.md`. Ahí el alfabético solo decide empates de restos.

Las partes no se guardan en el fichero del grupo: se recalculan cada vez a partir del gasto (`ARCHITECTURE.md`, sección Datos). Cualquier cambio en la regla cambia también el reparto de los gastos ya anotados.

### Key Decisions

- **Solo el reparto a partes iguales.** Es lo que se pidió y es donde el desempate alfabético es arbitrario de verdad; porcentajes y partes conservan el resto mayor. Governs R1, R4. (session-settled: user-approved — chosen over aplicarlo a todos los repartos o solo al desempate de restos en todos: el resto mayor de los repartos por pesos es una decisión anterior con motivo propio)
- **El pagador se lleva un solo céntimo.** Mantiene que nadie reciba más de un céntimo de más que su parte exacta. Governs R1, R2. (session-settled: user-directed — chosen over darle al pagador todos los céntimos sobrantes: rompería el límite de un céntimo de más por participante)
- **Pagador que no participa: como hasta ahora.** No tiene parte, así que no puede llevarse nada. Governs R3. (session-settled: user-directed — chosen over dar todos los sobrantes al primer participante por orden alfabético o prohibir el gasto: lo primero carga a alguien que no adelantó nada y lo segundo rompe la invitación, un caso que ya existe)
- **"A partes iguales" es un gasto anotado sin pesos.** Un gasto anotado con `--partes` o `--porcentajes` sigue la regla de los pesos aunque todos sean iguales. Governs R4. (session-settled: user-approved — chosen over tratar como partes iguales cualquier gasto con todos los pesos iguales: el glosario define el reparto a partes iguales como el que no indica pesos)
- **La regla vale para todos los gastos, también los ya anotados.** No se guarda con qué regla se repartió cada gasto; la diferencia es de céntimos y se resuelve con una liquidación nueva. Governs R6. (session-settled: user-directed — chosen over aplicarla solo a los gastos nuevos: obligaría a guardar en cada gasto qué regla usó, un dato que se arrastra para siempre)

### Requirements

**Regla de reparto a partes iguales**

- R1. En un gasto anotado sin pesos, si el pagador está entre los participantes y sobran céntimos, el pagador recibe uno.
- R2. Los céntimos sobrantes que quedan después de R1 van de uno en uno a los demás participantes por el orden alfabético de la regla 13. Nadie recibe más de un céntimo de más que su parte exacta.
- R3. Si el pagador no está entre los participantes, los céntimos sobrantes van de uno en uno a los participantes por el orden alfabético de la regla 13, como hoy.
- R4. Los gastos anotados con `--porcentajes` o `--partes` siguen repartiendo los sobrantes por el resto mayor, con empate por orden alfabético, aunque todos los pesos sean iguales.
- R5. Las partes de un gasto siguen sumando exactamente su importe (regla 5), y un importe que se divide exacto se reparte igual que hoy.

**Gastos ya anotados**

- R6. La regla nueva se aplica a todos los gastos sin pesos, también a los anotados antes del cambio. El fichero del grupo no cambia de formato y los ficheros existentes se siguen leyendo.
- R7. `saldos`, `liquidar` y la confirmación de `gasto anotar` reflejan las partes con la regla nueva. No hay aviso ni migración por los saldos que cambian en gastos ya anotados.

**Documentos y tests**

- R8. `docs/domain-model.md` reescribe la regla 4 para el reparto a partes iguales, con un ejemplo en el que el pagador no es el primero por orden alfabético, y ajusta los casos límite: el pagador que no participa y el límite de un céntimo de más. La entrada "Céntimos sobrantes" de `CONTEXT.md` dice a quién van en cada reparto.
- R9. Cada requisito de R1 a R5 tiene un test. Los tests que hoy esperan el reparto alfabético con otro pagador pasan a esperar la regla nueva.

### Acceptance Examples

- AE1. **Covers R1, R2.** **Given** el grupo Ana, Bea, Carlos. **When** Carlos paga 10,00 € a partes iguales entre los tres. **Then** las partes son Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.
- AE2. **Covers R1, R2.** **Given** el grupo Ángel, Bea, carlos, Dani. **When** Dani paga 10,02 € a partes iguales entre los cuatro. **Then** las partes son Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €: Dani se lleva el primer céntimo sobrante y Ángel el segundo.
- AE3. **Covers R2.** **Given** el grupo Ana, Bea, Carlos, Dani. **When** Dani paga 0,07 € a partes iguales entre los cuatro. **Then** las partes son Ana 0,02 €, Bea 0,02 €, Carlos 0,01 € y Dani 0,02 €: nadie recibe más de un céntimo de más.
- AE4. **Covers R3.** **Given** el grupo Ana, Bea, Carlos, Dani. **When** Dani paga 10,00 € a partes iguales entre Ana, Bea y Carlos. **Then** las partes son Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, como hoy.
- AE5. **Covers R4.** **Given** el grupo Ana, Bea, Carlos. **When** Carlos paga 10,00 € con `--partes Ana=1,Bea=1,Carlos=1`. **Then** las partes son Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €, como hoy.
- AE6. **Covers R1, R5.** **Given** el grupo Ana, Bea, Carlos. **When** Ana paga 10,00 € a partes iguales entre los tres, o Carlos paga 9,00 €. **Then** el reparto no cambia respecto a hoy: Ana 3,34 € en el primero, y 3,00 € cada uno en el segundo.
- AE7. **Covers R6, R7.** **Given** un fichero de grupo anterior al cambio con un gasto de 10,00 € sin pesos que pagó Carlos entre Ana, Bea y Carlos. **When** se consultan los saldos. **Then** el fichero se lee bien y los saldos son Ana -3,33 €, Bea -3,33 € y Carlos +6,66 €, frente a los -3,34 €, -3,33 € y +6,67 € de antes.

### Scope Boundaries

- Los repartos por porcentajes o por partes no cambian (R4).
- No hay opción para elegir la regla de los sobrantes, ni por grupo ni por gasto.
- No se avisa de los saldos que cambian en gastos ya anotados ni se corrigen los pagos registrados: una liquidación nueva propone los pagos de céntimos que falten.

### Sources / Research

- `src/dominio/gasto.ts`: `repartirIgual` delega en `repartirPorPesos` con peso 1, y ninguna de las dos recibe hoy el pagador. `partesDelGasto` elige entre las dos según el gasto tenga pesos o no.
- `src/dominio/saldo.ts` y `src/ordenes/gasto-anotar.ts` son los únicos sitios que llaman a `partesDelGasto`. `liquidar` parte de los saldos.
- Tests que fijan el reparto alfabético con otro pagador: `tests/gasto-anotar.test.ts` ("escenario 1 … aunque pague Carlos" y "escenario 2"), y `tests/saldo.test.ts` ("los saldos suman cero aunque sobren céntimos al repartir"). Los tests con Ana como pagadora y los de pesos no cambian.
- `docs/plans/2026-11-29-1756-feat-reparto-desigual-plan.md`: origen del reparto por el resto mayor y de su desempate alfabético.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **`repartirIgual` recibe el pagador como parámetro obligatorio y `partesDelGasto` le pasa el del gasto.** La cola de los sobrantes es el pagador, si está entre los participantes, y después los demás por `compararNombres`. Las partes se devuelven en orden alfabético, como hoy. Obligatorio y no opcional: si una llamada se olvida del pagador, falla `pnpm typecheck` en vez de repartir en silencio con la regla vieja. Covers R1, R2, R3, R6, R7.
- KTD2. **`repartirIgual` deja de delegar en `repartirPorPesos`, que no cambia.** Con pesos iguales todos los restos empatan, así que el resto mayor no aporta nada y el reparto se reduce a la cola de KTD1. Al no tocar `repartirPorPesos`, R4 se cumple por construcción. Se calcula en enteros: `sobrantes = importe mod n` y `base = (importe − sobrantes) / n`, exactos con enteros seguros. No se usa `Math.floor(importe / n)`, que pasa por una división con decimales (regla 1). Covers R2, R4, R5.
- KTD3. **El pagador se reconoce entre los participantes por igualdad exacta de nombre.** `anotarGasto` guarda pagador y participantes resueltos con `buscarMiembro`, y `leerGrupo` solo acepta nombres que estén tal cual en `miembros`. Los dos llegan escritos igual, así que no hace falta comparar con `claveDeNombre`. Covers R1, R3.

### Assumptions

- Ninguna orden ni texto de ayuda describe hoy a quién van los céntimos sobrantes. Comprobado con una búsqueda en `src/`, así que U2 no cambia mensajes de la CLI.

---

## Implementation Units

### U1. Reparto a partes iguales con el pagador

- **Goal:** el reparto a partes iguales da el primer céntimo sobrante al pagador que participa, y las partes de cualquier gasto sin pesos salen ya con esa regla.
- **Requirements:** R1, R2, R3, R4, R5, R9. KTD1, KTD2, KTD3. Las reglas son session-settled en Key Decisions (Governs R1, R2, R3, R4).
- **Dependencies:** ninguna.
- **Files:**
  - modificar `src/dominio/gasto.ts`
  - modificar `tests/gasto.test.ts`
  - modificar `tests/saldo.test.ts`
- **Approach:**
  1. `repartirIgual` gana el pagador (KTD1) y calcula base y sobrantes en enteros (KTD2).
  2. Ordenar a los participantes con `compararNombres`, sacar al pagador si está y ponerlo delante. Los `sobrantes` primeros de esa cola reciben un céntimo más.
  3. Devolver las partes en orden alfabético.
  4. `partesDelGasto` pasa `gasto.pagador` a `repartirIgual`. La rama con pesos no cambia.
  5. Actualizar el comentario de `repartirIgual` con la regla nueva y dejar el de `repartirPorPesos` como está.
- **Patterns to follow:** los tests actuales de `repartirIgual`, incluido el que recorre muchos importes, y `compararNombres` para el orden.
- **Test scenarios:** en `tests/gasto.test.ts` prueban la regla sin CLI ni ficheros, y no prueban cómo llega el pagador desde la orden.
  - Covers AE1. 1000 céntimos entre Carlos, Bea y Ana con pagador Carlos: Ana 333, Bea 333, Carlos 334.
  - Covers AE2. 1002 céntimos entre Bea, carlos, Ángel y Dani con pagador Dani: Ángel 251, Bea 250, carlos 250, Dani 251.
  - Covers AE3. 7 céntimos entre Ana, Bea, Carlos y Dani con pagador Dani: Ana 2, Bea 2, Carlos 1, Dani 2.
  - Covers AE4. 1000 céntimos entre Ana, Bea y Carlos con pagador Dani, que no participa: Ana 334, Bea 333, Carlos 333.
  - Covers AE6. 1000 céntimos con pagador Ana: Ana 334, Bea 333, Carlos 333. 900 céntimos con pagador Carlos: 300 cada uno.
  - 1 céntimo entre tres con pagador Carlos: Carlos 1, los demás 0.
  - Un solo participante se lleva todo el importe, sea o no el pagador.
  - Recorrido de muchos importes, de 1 a 6 participantes y con cada participante como pagador, más un pagador de fuera. Las partes suman el importe y nadie recibe más de un céntimo de más. Si sobran céntimos y el pagador participa, el pagador tiene la parte mayor.
  - `Number.MAX_SAFE_INTEGER` céntimos entre Ana y Bea con pagador Bea: Bea se lleva el céntimo sobrante, las partes suman exactamente el importe y las dos son enteros seguros.
  - Covers AE5. `partesDelGasto` de un gasto de 1000 céntimos que paga Carlos entre Ana, Bea y Carlos con pesos 1, 1 y 1: Ana 334, Bea 333, Carlos 333. El mismo gasto sin pesos: Carlos 334.
  - El test "con pesos iguales da lo mismo que repartirIgual" pasa a comparar con un pagador que no participa, que es el caso en que siguen coincidiendo.
  - En `tests/saldo.test.ts`, "los saldos suman cero aunque sobren céntimos al repartir" pasa a esperar Bea 1000 − 250 − 334, carlos −250 − 333 − 4, Ángel 7 − 251 − 333 y Dani 1002 − 251 − 3. Siguen sumando cero.
- **Verification:** los tests de dominio pasan, los de `repartirPorPesos` sin cambios salvo la comparación con `repartirIgual`, y `src/dominio/` no importa nada de fuera.

### U2. La regla nueva de punta a punta en la CLI

- **Goal:** `gasto anotar` y `saldos` muestran las partes con la regla nueva, también para gastos que ya estaban en el fichero.
- **Requirements:** R6, R7, R9, y de punta a punta R1, R3 y R4.
- **Dependencies:** U1.
- **Files:**
  - modificar `tests/gasto-anotar.test.ts`
  - modificar `tests/saldos.test.ts`
- **Approach:**
  1. No hay cambios en `src/ordenes/` ni en `src/almacen.ts`: la confirmación y los saldos ya pasan por `partesDelGasto`, y el fichero no cambia de formato.
  2. Actualizar los dos escenarios que esperaban el reparto alfabético y añadir los que faltan, a través de `ejecutar` y con `CUENTAS_DIR` en una carpeta temporal.
- **Patterns to follow:** los escenarios actuales de `tests/gasto-anotar.test.ts` y el fichero escrito a mano en sus casos de fichero ilegible.
- **Test scenarios:** prueban la orden real con su fichero, no la aritmética del reparto, que es de U1.
  - Covers AE1. El "escenario 1" pasa a llamarse "el céntimo que sobra es para Carlos, que paga" y espera `Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`.
  - Covers AE2. El "escenario 2" espera `Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`.
  - Covers AE4. Ana paga 10,01 € con `--participantes Bea,Carlos`: `Partes: Bea 5,01 € y Carlos 5,00 €.`.
  - Covers AE5. Carlos paga 10,00 € con `--partes Ana=1,Bea=1,Carlos=1`: `Partes: Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €.`.
  - Covers AE7. En `tests/saldos.test.ts`, un fichero escrito a mano con un gasto sin pesos de 1000 céntimos que pagó Carlos entre Ana, Bea y Carlos. `saldos` da `Carlos  +6,66 €`, `Ana     -3,33 €` y `Bea     -3,33 €`.
- **Verification:** los escenarios de la CLI pasan, y los demás tests de `tests/gasto-anotar.test.ts`, `tests/saldos.test.ts` y `tests/liquidar.test.ts` siguen pasando sin cambios.

### U3. Modelo de dominio y glosario

- **Goal:** los documentos del dominio describen la regla nueva.
- **Requirements:** R8.
- **Dependencies:** ninguna.
- **Files:**
  - modificar `docs/domain-model.md`
  - modificar `CONTEXT.md`
- **Approach:**
  1. Regla 4: separar a quién van los sobrantes. En el reparto a partes iguales van de uno en uno, el primero al pagador si participa y los demás por orden alfabético. Con pesos van a quien más perdió al redondear, con empate alfabético.
  2. Sustituir el ejemplo "a partes iguales" de la regla 4 por el de AE1, y añadir que sin el pagador entre los participantes el orden es alfabético.
  3. Casos límite: añadir el pagador que no participa en un gasto a partes iguales, y que los gastos ya anotados se recalculan con la regla vigente. Mantener el límite de un céntimo de más y aclarar que el ejemplo de empate es de un reparto por partes.
  4. El escenario de la cena que paga Ana no cambia.
  5. `CONTEXT.md`, entrada "Céntimos sobrantes": decir a quién van en cada reparto.
- **Patterns to follow:** el tono y el formato de las reglas numeradas y del glosario actuales.
- **Test expectation:** none -- solo documentación. Las reglas que describe las prueban U1 y U2.
- **Verification:** la regla 4, los casos límite y el glosario dicen lo mismo que R1 a R4, y los ejemplos coinciden con los tests de U1.

---

## Verification Contract

| Comprobación | Cuándo | Qué demuestra |
|---|---|---|
| `pnpm typecheck` | después de U1 y al final | ninguna llamada a `repartirIgual` se olvida del pagador (KTD1) |
| `pnpm test` | después de cada unidad | R1 a R7, y los tests existentes que no debían cambiar siguen pasando |
| `pnpm cuentas` con `CUENTAS_DIR` en una carpeta temporal | al final, a mano | `gasto anotar` de 10,00 € que paga Carlos entre Ana, Bea y Carlos confirma Carlos 3,34 €, y `saldos` da Carlos +6,66 € |

---

## Definition of Done

- U1, U2 y U3 cumplen su Verification.
- `pnpm typecheck` y `pnpm test` pasan sin errores.
- Los gastos con porcentajes o con partes dan los mismos resultados que antes. Solo cambia el test de `repartirPorPesos` que lo comparaba con `repartirIgual`.
- No se ha creado `.cuentas/` en el repo y el formato del fichero del grupo no ha cambiado.
- No queda código de intentos descartados en el diff.
