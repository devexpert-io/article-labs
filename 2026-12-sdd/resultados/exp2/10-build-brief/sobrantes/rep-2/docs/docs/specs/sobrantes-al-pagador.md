# Feature Implementation Spec: Céntimos sobrantes al pagador

## Source Feature

- `id`: sobrantes-al-pagador
- `area`: dominio (reparto de gastos)
- `depends_on`: ninguna
- `status`: not_started
- `source`: `feature_list.json`

## Goal

Cambiar el reparto a partes iguales para que, si el pagador participa en el gasto, el primer céntimo sobrante sea para él, porque es quien ha adelantado el dinero. El resto de sobrantes va de uno en uno, por orden alfabético, al resto de participantes. Nadie recibe más de un céntimo de más, tampoco el pagador. Si el pagador no participa, el reparto es el de hoy.

La fuente de verdad es la regla 4 de `docs/domain-model.md`, junto con las reglas 13 y 14 y los casos límite que la acompañan. Como las partes no se guardan, la regla nueva vale para todos los gastos, también para los ya anotados.

## Non-Goals

- Cambiar el formato del fichero del grupo, guardar las partes o migrar datos.
- Mantener la regla antigua para los gastos anotados antes del cambio.
- Avisar en la CLI de que las partes de los gastos antiguos han cambiado.
- Repartos que no sean a partes iguales.
- Cambiar el orden en que se enumeran las partes en la salida, que sigue siendo alfabético.
- Añadir órdenes nuevas, como saldos o liquidación.

## Job Story

Cuando anoto un gasto que no se divide exacto entre los participantes,
quiero que el céntimo que sobra lo absorba quien ha pagado,
para que quien no ha adelantado dinero no acabe debiendo un céntimo de más.

## Users And Permissions

- Miembro que usa la CLI: anota gastos con `gasto anotar`. No hay roles ni permisos.

## Acceptance Scenarios

Las partes se muestran siempre en orden alfabético de participante (`compararNombres`).

### Scenario 1: pagador que participa, sobra un céntimo

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos
When se anota "Cena", 10,00 €, pagada por Carlos, entre todos
Then la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`

### Scenario 2: sobra más de un céntimo

Given el grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani
When se anota "Peaje", 10,02 €, pagado por Dani, entre todos
Then las partes son Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €
And en la salida aparecen en ese orden: `Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`

### Scenario 3: el pagador ya es el primero por orden alfabético

Given Ana, Bea, Carlos y Dani
When Carlos paga 10,02 € entre los cuatro
Then Carlos tiene 2,51 €, Ana 2,51 €, Bea 2,50 € y Dani 2,50 €
When Ana paga 10,02 € entre los cuatro
Then Ana tiene 2,51 €, Bea 2,51 €, Carlos 2,50 € y Dani 2,50 €

### Scenario 4: el pagador no participa

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos
When Ana paga 20,01 € con `--participantes Bea,Carlos`
Then las partes son Bea 10,01 € y Carlos 10,00 €, y Ana no tiene parte

### Scenario 5: importe exacto

Given Ana, Bea y Carlos
When Bea paga 9,00 € entre los tres
Then cada uno tiene 3,00 € y el pagador no recibe nada de más

### Scenario 6: un solo céntimo

Given Ana, Bea y Carlos
When Carlos paga 0,01 € entre los tres
Then Carlos tiene 0,01 €, y Ana y Bea 0,00 €

### Scenario 7: propiedades del reparto

Given cualquier importe entre 1 y 2000 céntimos, entre 1 y 6 participantes, y un pagador que participa o no
Then las partes suman el importe (regla 5)
And ninguna parte supera a otra en más de un céntimo
And, si el pagador participa y el importe no es exacto, su parte es la mayor

### Scenario 8: gasto ya anotado

Given un fichero de grupo guardado antes del cambio, con un gasto de 10,00 € que pagó Carlos entre Ana, Bea y Carlos
When se recalculan sus partes con `repartirIgual`
Then salen con la regla nueva (Carlos 3,34 €), sin cambiar el fichero

## Repository Research

### Files Inspected

- `AGENTS.md`: convenciones (céntimos enteros, funciones puras, CLI probada con `ejecutar`, `CUENTAS_DIR` temporal, todo en español).
- `ARCHITECTURE.md`: capas. `src/dominio/gasto.ts` contiene el reparto y las partes se recalculan con `repartirIgual`.
- `CONTEXT.md`, `docs/domain-model.md`, `docs/build-brief.md`, `docs/risks-and-open-questions.md`: la regla nueva, ya documentada.
- `feature_list.json`: la feature y su verificación (`pnpm typecheck`, `pnpm test`).
- `src/dominio/gasto.ts`: `repartirIgual(importeCentimos, participantes)` ordena con `compararNombres` y da el sobrante a los primeros. No sabe quién es el pagador.
- `src/ordenes/gasto-anotar.ts:65`: es el único sitio que llama a `repartirIgual`, para redactar la salida.
- `tests/gasto.test.ts`: tests de `repartirIgual` que fijan la regla antigua, incluido el de la propiedad.
- `tests/gasto-anotar.test.ts`: los escenarios 1 y 2 fijan la salida con la regla antigua. El resto no depende de los sobrantes.
- `package.json`: `pnpm typecheck` (tsc) y `pnpm test` (vitest).
- `PROGRESS.md` no existe y no hay más specs en `docs/specs/`.

### Existing Patterns To Follow

- Funciones de dominio puras, sin imports de Node.
- Los nombres se comparan con `claveDeNombre` y se ordenan con `compararNombres`.
- El pagador y los participantes de un `Gasto` ya vienen resueltos a los nombres del grupo (`buscarMiembro`).
- Los tests de la CLI comparan la salida exacta con `toEqual`.

### Current Gaps

- Todavía no hay órdenes de saldos ni liquidación. La regla nueva para los gastos antiguos solo se puede comprobar en el dominio (escenario 8).

## Technical Approach

Hay que cambiar la firma a `repartirIgual(importeCentimos, participantes, pagador)` en `src/dominio/gasto.ts`:

1. Ordenar los participantes con `compararNombres`, como hoy.
2. Calcular `base = floor(importe / n)` y `sobrantes = importe % n`.
3. Saber si el pagador participa comparando con `claveDeNombre(p) === claveDeNombre(pagador)`.
4. Si participa y `sobrantes > 0`, el pagador recibe `base + 1`, y los `sobrantes - 1` restantes van a los primeros participantes en orden alfabético sin contar al pagador.
5. Si no participa o `sobrantes === 0`, el reparto es el de hoy.
6. Devolver las partes en orden alfabético.

El parámetro `pagador` es obligatorio, para que el compilador obligue a revisar todas las llamadas. Hay que actualizar el comentario de la función y la cabecera del fichero, que cita las reglas. En `src/ordenes/gasto-anotar.ts`, la llamada pasa `gasto.pagador`.

## Expected File Changes

- `src/dominio/gasto.ts` (modificar): la nueva firma y la lógica de `repartirIgual`.
- `src/ordenes/gasto-anotar.ts` (modificar): pasar `gasto.pagador`.
- `tests/gasto.test.ts` (modificar): reescribir los tests de `repartirIgual` con los escenarios 1 a 8.
- `tests/gasto-anotar.test.ts` (modificar): reescribir los escenarios 1 y 2 con la salida nueva y añadir un caso de pagador que no participa con sobrante (escenario 4).

## Visual Design Impact

- UI involved: no. Es una CLI y el formato de la salida no cambia, solo los importes.
- Design source: no aplica.
- New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: no hace falta. Las capas y el formato de datos no cambian.
- `CONSTRAINTS.md`: no hace falta. No hay restricciones nuevas.
- `AGENTS.md`: no hace falta.
- Otros documentos: `docs/domain-model.md` y `CONTEXT.md` ya están actualizados en la fase de brief. Si la implementación se aparta de ellos, se corrige el código, no los documentos.

## Implementation Plan

1. Reescribir los tests de dominio con la regla nueva (fallarán).
2. Cambiar `repartirIgual` y su comentario.
3. Actualizar la llamada en `gasto-anotar.ts`.
4. Reescribir y ampliar los tests de la CLI.
5. Pasar `pnpm typecheck` y `pnpm test`, y hacer una prueba a mano con `CUENTAS_DIR` temporal.
6. Marcar la feature como `passing` en `feature_list.json` con la evidencia.

## Implementation Tasks

- [ ] `tests/gasto.test.ts`: escenarios 1, 2, 3, 5 y 6 con `repartirIgual(..., pagador)`, incluido un pagador escrito con otras mayúsculas o tildes.
- [ ] `tests/gasto.test.ts`: escenario 4 (pagador que no participa con sobrante) y la propiedad del escenario 7.
- [ ] `tests/gasto.test.ts`: escenario 8, con un `Gasto` como el que se lee de un fichero antiguo.
- [ ] `src/dominio/gasto.ts`: la nueva `repartirIgual` y la cabecera y el comentario al día.
- [ ] `src/ordenes/gasto-anotar.ts`: pasar `gasto.pagador`.
- [ ] `tests/gasto-anotar.test.ts`: reescribir los escenarios 1 y 2 (sus títulos incluidos) y añadir el caso de 20,01 € pagado por Ana entre Bea y Carlos.
- [ ] Verificación y actualización de `feature_list.json`.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todo en verde.
- Prueba a mano:
  ```sh
  export CUENTAS_DIR="$(mktemp -d)"
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Carlos
  ```
  Tiene que salir `Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`
- No hay comando de E2E aparte. Los tests de CLI a través de `ejecutar` son la cobertura de extremo a extremo que pide `AGENTS.md`.

Code quality commands (de `AGENTS.md` y `docs/build-brief.md`):

- Lint y formato: ninguno por ahora. El proyecto no los tiene.
- Type check: `pnpm typecheck`.
- Tests: `pnpm test`.

## Evidence To Capture

- La salida de `pnpm typecheck` y `pnpm test` (número de tests que pasan).
- La salida de la prueba a mano.
- Los nombres de los tests nuevos o reescritos.

## Validator Checklist

- [ ] El reparto cumple la regla 4 de `docs/domain-model.md` en los escenarios 1 a 8.
- [ ] Nadie recibe más de un céntimo de más y las partes suman el importe.
- [ ] Un pagador que no participa no tiene parte y los sobrantes van por orden alfabético.
- [ ] Las partes salen en orden alfabético y el texto de la salida no cambia salvo los importes.
- [ ] El formato del fichero no cambia y los gastos ya guardados se leen igual.
- [ ] `src/dominio/` sigue siendo puro, sin dependencias nuevas.
- [ ] No quedan tests con la regla antigua.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] `feature_list.json` está actualizado. `PROGRESS.md` no existe, así que no aplica.
- [ ] No se ha añadido trabajo fuera de esta feature.
