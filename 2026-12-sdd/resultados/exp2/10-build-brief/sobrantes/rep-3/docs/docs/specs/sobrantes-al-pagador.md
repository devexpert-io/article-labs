# Feature Implementation Spec: Céntimos sobrantes al pagador

## Source Feature

- `id`: sobrantes-al-pagador
- `area`: dominio (reparto de gastos)
- `depends_on`: []
- `status`: not_started
- `source`: `feature_list.json`

## Goal

Cambiar el reparto a partes iguales para que los céntimos sobrantes los asuma el pagador, que es quien ha adelantado el dinero. Si el pagador es participante, el primer céntimo sobrante se suma a su parte y los demás van de uno en uno, por orden alfabético, al resto de participantes. Si el pagador no es participante, el reparto sigue como hasta ahora. Nadie recibe nunca más de un céntimo de más.

La fuente de verdad es `docs/domain-model.md`, reglas 4, 5, 13 y 14. El contexto de producto está en `docs/build-brief.md`.

## Non-Goals

- Guardar las partes, o la versión de la regla, en el fichero del grupo. El formato JSON y `src/almacen.ts` no cambian.
- Migrar o avisar de los gastos ya anotados. Se recalculan con la regla nueva (regla 14).
- Repartos que no sean a partes iguales.
- Órdenes nuevas (saldo, liquidación, pagos) o cambios en la redacción del mensaje de `gasto anotar`.
- Cambiar el orden en que se listan las partes: sigue siendo el alfabético.

## Job Story

Cuando anoto un gasto que he pagado yo y el importe no se divide exacto,
quiero que el céntimo que sobra vaya a mi parte,
para que nadie tenga que pagarme un céntimo de más solo por cómo se ordena su nombre.

## Users And Permissions

- Miembro que usa la CLI: anota gastos como ahora. No hay roles ni permisos afectados.

## Acceptance Scenarios

### Scenario 1: el pagador participa y sobra un céntimo

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos
When se ejecuta `gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Carlos`
Then la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`

### Scenario 2: sobran varios céntimos, uno al pagador y el resto por orden alfabético

Given el grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani
When se ejecuta `gasto anotar "Viaje a Oporto" Peaje --importe 10,02 --pagador Dani`
Then la salida es `... pagado por Dani. Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`

### Scenario 3: el pagador no participa

Given un gasto de 10,01 € que paga Ana entre Bea y Carlos
When se reparte, `repartirIgual(1001, ["Carlos", "Bea"], "Ana")`
Then Bea 501 y Carlos 500: los sobrantes van por orden alfabético entre los participantes, como antes. Ana no tiene parte.

### Scenario 4: importe exacto

Given 9,00 € que paga Bea entre Ana, Bea y Carlos
When se reparte
Then cada parte es de 300 céntimos.

### Scenario 5: el pagador es el primero por orden alfabético

Given 10,02 € que paga Ana entre Ana, Bea, Carlos y Dani
When se reparte
Then Ana 251 y Bea 251, Carlos 250 y Dani 250. El segundo céntimo va al primero de los demás, no otra vez a Ana.

### Scenario 6: invariantes

Given cualquier importe entre 1 y 2000 céntimos, de 1 a 6 participantes y un pagador que puede estar o no entre ellos
When se reparte
Then las partes suman el importe (regla 5) y la diferencia entre la mayor y la menor es como mucho 1 céntimo. Si el pagador participa y hay sobrantes, su parte es la base más 1.

### Scenario 7: gasto anotado antes del cambio

Given un fichero de grupo creado antes de esta feature, con un gasto de 1000 que paga Carlos entre Ana, Bea y Carlos
When se calculan sus partes
Then Carlos tiene 334 y Ana y Bea 333 cada una. No hay migración y el fichero se lee igual.

## Repository Research

### Files Inspected

- `AGENTS.md`: céntimos enteros, funciones puras, tests a través de `ejecutar` y `CUENTAS_DIR` temporal, todo en español.
- `feature_list.json`: la feature, sin dependencias. Verificación con `pnpm typecheck` y `pnpm test`.
- `docs/domain-model.md`: reglas 4, 13 y 14 ya reescritas para esta feature.
- `docs/build-brief.md` y `docs/risks-and-open-questions.md`: decisiones y riesgos.
- `ARCHITECTURE.md`: capas. El dominio es puro y las partes no se guardan, se recalculan con `repartirIgual`.
- `src/dominio/gasto.ts`: `repartirIgual(importeCentimos, participantes)` y `compararNombres`.
- `src/ordenes/gasto-anotar.ts`: único llamador de `repartirIgual` en `src/` (línea 65).
- `tests/gasto.test.ts`: tests de `repartirIgual` con la regla anterior.
- `tests/gasto-anotar.test.ts`: escenarios 1 y 2, que fijan la regla anterior. El escenario 3 tiene un pagador que no participa e importe exacto.
- `package.json`: `typecheck` es `tsc --noEmit` y `test` es `vitest run`.
- No existen `PROGRESS.md` ni `docs/specs/` previos, ni un comando E2E aparte.

### Existing Patterns To Follow

- Reglas en funciones puras de `src/dominio/`, sin módulos de Node.
- Comparación de nombres con `claveDeNombre`, y orden alfabético con `compararNombres`.
- Comentarios que citan las reglas numeradas de `docs/domain-model.md`.
- Tests de CLI con `cuentas(...)` sobre `ejecutar` y comparación exacta de `{ codigo, salida }`.

### Current Gaps

- `repartirIgual` no conoce al pagador.

## Technical Approach

Cambiar la firma a `repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]`. El pagador es un parámetro obligatorio, para que el compilador señale todos los llamadores y ninguno siga con la regla antigua sin darse cuenta.

Algoritmo, todo en céntimos enteros:

1. `ordenados` = participantes ordenados con `compararNombres`, igual que ahora.
2. `base = Math.floor(importe / n)` y `sobrantes = importe % n`.
3. Si `sobrantes > 0` y algún participante tiene la misma `claveDeNombre` que `pagador`, ese participante recibe +1 y quedan `sobrantes - 1`.
4. Los sobrantes que quedan van de uno en uno a los demás participantes en el orden de `ordenados`, sin contar al pagador.
5. Devolver las partes en el orden de `ordenados`.

Comparar con `claveDeNombre` y no con `===` es más robusto, aunque `anotarGasto` y `leerGrupo` ya dan nombres resueltos. Actualizar el comentario de la función para citar las reglas 4 y 13.

En `gasto-anotar.ts`, pasar `gasto.pagador`. No hace falta nada más para la regla 14: las partes no se guardan.

## Expected File Changes

- `src/dominio/gasto.ts`: modificar `repartirIgual` y su comentario.
- `src/ordenes/gasto-anotar.ts`: modificar la llamada para pasar `gasto.pagador`.
- `tests/gasto.test.ts`: modificar los tests de `repartirIgual` con la regla nueva y añadir los escenarios 3 a 6.
- `tests/gasto-anotar.test.ts`: modificar las salidas y los títulos de los escenarios 1 y 2 según los escenarios 1 y 2 de esta spec.
- `ARCHITECTURE.md`: revisar; solo cambia si se renombra `repartirIgual`.
- `feature_list.json`: cambiar `status` al terminar la implementación.

## Visual Design Impact

- UI involved: no, es una CLI.
- Design source: not applicable.
- Screens or states affected: solo los importes de la salida de `gasto anotar`.
- New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: not needed si se mantiene el nombre `repartirIgual`, porque la descripción sigue siendo correcta. Update si se renombra.
- `CONSTRAINTS.md`: not needed, no hay reglas MUST nuevas fuera del modelo de dominio.
- `AGENTS.md`: not needed, el flujo de trabajo no cambia.
- `docs/domain-model.md`: ya actualizado en el brief, reglas 4 y 14. El implementador no lo cambia, salvo que encuentre una contradicción, y en ese caso la señala.
- `CONTEXT.md`: not needed, la definición de "Céntimos sobrantes" sigue valiendo.

## Implementation Plan

1. Actualizar los tests de dominio con la regla nueva, primero en rojo.
2. Cambiar `repartirIgual` y su llamador en `gasto-anotar.ts`.
3. Actualizar los escenarios de CLI y pasar `pnpm typecheck` y `pnpm test`.
4. Comprobar a mano con una `CUENTAS_DIR` temporal y actualizar `feature_list.json`.

## Implementation Tasks

- [ ] En `tests/gasto.test.ts`, reescribir "10,00 € entre Ana, Bea y Carlos" con pagador Carlos: Ana 333, Bea 333 y Carlos 334.
- [ ] Reescribir el caso 1002 con pagador Dani: Ángel 251, Bea 250, carlos 250 y Dani 251.
- [ ] Añadir pagador Ana primero alfabéticamente (escenario 5), pagador que no participa (escenario 3) e importe exacto (escenario 4).
- [ ] Reescribir "un céntimo entre tres" con pagador Carlos: `[0, 0, 1]` en el orden Ana, Bea, Carlos.
- [ ] Ampliar el test de invariantes para que pruebe cada pagador posible, participante o no: suma exacta, diferencia ≤ 1 y pagador con base + 1 cuando hay sobrantes.
- [ ] Actualizar "con un solo participante" para pasar el pagador.
- [ ] Implementar la nueva `repartirIgual` en `src/dominio/gasto.ts`.
- [ ] Pasar `gasto.pagador` en `src/ordenes/gasto-anotar.ts`.
- [ ] Actualizar los escenarios 1 y 2 de `tests/gasto-anotar.test.ts`, salidas y títulos.
- [ ] Buscar con `grep -rn "alfab\|sobra" src tests` comentarios o títulos que sigan describiendo la regla anterior.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todos en verde, con los tests nuevos de los escenarios 1 a 6.
- Prueba a mano, con `CUENTAS_DIR` apuntando a una carpeta temporal (nunca `.cuentas/`):
  - `pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos`
  - `pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Carlos`: Carlos 3,34 €.
- Escenario 7: lo cubre el diseño, porque las partes no se guardan. Basta un test de dominio con un `Gasto` ya existente, sin hacer nada más.
- E2E: no hay un comando E2E aparte. Los tests de CLI a través de `ejecutar` son la cobertura de extremo a extremo que define `AGENTS.md`.

Code quality commands to run (los de `AGENTS.md`, sección Verificación):

- Type check: `pnpm typecheck`
- Tests: `pnpm test`
- Lint y format: none for now, el proyecto no los tiene (`docs/build-brief.md`).

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test`, con el número de tests.
- Salida de la prueba a mano del escenario 1.
- `status` actualizado en `feature_list.json`. No hay `PROGRESS.md`.

## Validator Checklist

- [ ] `repartirIgual` recibe el pagador y cumple las reglas 4, 5 y 13 de `docs/domain-model.md`.
- [ ] Los escenarios 1 a 6 tienen test y pasan. Hay al menos un test con un pagador que no es el primero por orden alfabético.
- [ ] El formato del fichero y `src/almacen.ts` no cambian.
- [ ] El texto del mensaje de `gasto anotar` solo cambia en los importes y las partes siguen en orden alfabético.
- [ ] Ningún comentario ni título de test describe la regla anterior.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] `feature_list.json` está actualizado. No se ha añadido trabajo fuera de esta feature.
