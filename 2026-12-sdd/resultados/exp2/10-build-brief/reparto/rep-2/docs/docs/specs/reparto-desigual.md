# Feature Implementation Spec: Repartir un gasto por partes o porcentajes

## Source Feature

- `id`: reparto-desigual
- `area`: dominio de gastos + orden `gasto anotar` + almacén
- `depends_on`: [] (se apoya en `gasto anotar`, que ya está en el código)
- `status`: not_started
- `source`: `feature_list.json`

## Goal

`gasto anotar` reparte un gasto de forma desigual: `--porcentajes Ana=50,Bea=30,Carlos=20` o `--partes Ana=2,Bea=1` (pesos). Los participantes son exactamente los de la lista. Las partes se calculan en céntimos enteros con la regla 16 de `docs/domain-model.md`. El mensaje de confirmación tiene el mismo formato que con partes iguales. La forma de reparto se guarda en el gasto, y los ficheros de antes se siguen leyendo como a partes iguales.

## Non-Goals

- Porcentajes o pesos con decimales, y repartos por importes fijos.
- Combinar `--participantes` con `--porcentajes` o `--partes`.
- Mostrar porcentajes o pesos en la confirmación.
- Órdenes nuevas (saldos, liquidación, borrar o listar gastos) y editar gastos.
- Cambiar el reparto a partes iguales, ni su salida ni su JSON.

## Job Story

Cuando un gasto del grupo no se reparte a partes iguales,
quiero anotarlo de una vez indicando porcentajes o pesos,
para que cada participante tenga su parte exacta sin hacer cuentas fuera de la CLI.

## Users And Permissions

- Quien usa la CLI: no hay roles ni permisos. Cualquiera con acceso a la carpeta de datos puede anotar.

## Domain Rules (fuente: `docs/domain-model.md`, reglas 4, 5, 13–16)

- Solo una de `--participantes`, `--porcentajes` y `--partes`. Sin ninguna, se reparte a partes iguales entre todos (regla 6).
- Entradas `Nombre=entero`, separadas por comas, con espacios permitidos alrededor (`Ana = 2, Bea=1`). Los nombres se resuelven con `buscarMiembro`.
- Los valores son enteros mayores que cero (`/^\d+$/` tras `trim`). Los porcentajes suman exactamente 100.
- Partes: `base_i = floor(importe × v_i / S)` y `resto_i = (importe × v_i) mod S`, con `S` la suma de los valores. Los sobrantes (`importe − Σ base`) van de uno en uno a los restos mayores y, si empatan, por orden alfabético (`compararNombres`). Se devuelven en orden alfabético. Con valores iguales sale lo mismo que con `repartirIgual`.
- Todo con enteros: si `importe × S` no es `Number.isSafeInteger`, es un error y no se calcula.

## Acceptance Scenarios

Grupo "Piso Lavapiés" con Ana, Bea y Carlos, y `CUENTAS_DIR` temporal.

### Scenario 1: por pesos, con sobrante para quien más perdió

Given el grupo sin gastos
When `gasto anotar "Piso Lavapiés" "Cena" --importe 1,00 --pagador Ana --partes Ana=1,Bea=2`
Then código 0 y la salida es exactamente `Gasto 1 anotado en "Piso Lavapiés": "Cena", 1,00 €, pagado por Ana. Partes: Ana 0,33 € y Bea 0,67 €.`
And el gasto guardado es `{ id: 1, concepto: "Cena", importeCentimos: 100, pagador: "Ana", participantes: ["Ana", "Bea"], reparto: { tipo: "partes", pesos: [1, 2] } }`

### Scenario 2: por porcentajes

When `... "Luz" --importe 1,01 --pagador Bea --porcentajes Ana=50,Bea=30,Carlos=20`
Then `Partes: Ana 0,51 €, Bea 0,30 € y Carlos 0,20 €.` y `reparto: { tipo: "porcentajes", pesos: [50, 30, 20] }`

### Scenario 3: participantes según la lista, orden alfabético en la salida y pagador que no participa

When `... "Taxi" --importe 9 --pagador Ana --partes "carlos=2, bea=1"`
Then `participantes: ["Carlos", "Bea"]` (nombres del grupo, en el orden de la lista) con `pesos: [2, 1]`
And la salida termina en `Partes: Bea 3,00 € y Carlos 6,00 €.`

### Scenario 4: empate en el resto

When `... --importe 0,01 --pagador Ana --partes Bea=1,Ana=1`
Then `Partes: Ana 0,01 € y Bea 0,00 €.`

### Scenario 5: reparto a partes iguales sin cambios

When se anota sin `--porcentajes` ni `--partes`
Then la salida y el JSON son los de hoy y el gasto **no** tiene campo `reparto`. Los tests de `tests/gasto-anotar.test.ts` siguen pasando sin tocarlos.

### Scenario 6: errores con código 1, sin cambiar el fichero

| Opciones | Salida (`toContain`; la línea `Uso:` solo donde se indica) |
| --- | --- |
| `--participantes Ana,Bea --partes Ana=1,Bea=1` (también porcentajes+partes, o las tres) | `Usa solo una de --participantes, --porcentajes o --partes.` + `Uso:` |
| `--porcentajes Ana=50,Bea=40` | exacta: `Los porcentajes suman 90 % y tienen que sumar 100 %.` |
| `--porcentajes Ana=0,Bea=100` | `El porcentaje de Ana tiene que ser un número entero mayor que cero.` |
| `--partes Ana=1.5,Bea=1` / `Ana=-1` / `Ana=dos` | `El peso de Ana tiene que ser un número entero mayor que cero.` |
| `--porcentajes Ana=33,5,Bea=66,5` | `"5" no tiene la forma Nombre=número.` (la coma separa entradas) |
| `--partes Ana` / `Ana=` / `=2` | `"Ana" no tiene la forma Nombre=número.` (con el texto de la entrada) |
| `--partes Ana=1,,Bea=1` | `Hay un nombre vacío en la lista de participantes.` |
| `--partes Ana=1,Dani=1` | `"Dani" no es miembro del grupo "Piso Lavapiés".` |
| `--partes Ana=1,ana=2` | `Ana aparece más de una vez entre los participantes.` |
| `--importe 90000000000000 --partes Ana=1000000,Bea=1` | `El importe es demasiado grande para repartirlo así.` |

Comprobaciones por orden: forma de cada entrada → miembro → repetido → valor → suma de porcentajes → desbordamiento.

### Scenario 7: ficheros de antes y ficheros con `reparto` dañado

Given un fichero cuyos gastos no tienen `reparto`
Then se lee y los gastos cuentan como a partes iguales (la confirmación de un gasto nuevo y el JSON los conservan tal cual).
Given un gasto guardado con un `reparto` no válido (tipo desconocido, `pesos` que no es una lista de enteros > 0 con la misma longitud que `participantes`, o porcentajes que no suman 100)
Then `gasto anotar` responde con código 1 y `El grupo "Piso Lavapiés" no se puede leer: el reparto del gasto 1 no es válido.`, sin tocar el fichero.

## Repository Research

### Files Inspected

- `AGENTS.md`, `ARCHITECTURE.md`, `CONTEXT.md`, `docs/domain-model.md`, `docs/build-brief.md`, `docs/risks-and-open-questions.md`: convenciones, capas y reglas 14–16. `PROGRESS.md` no existe.
- `src/dominio/gasto.ts`: `repartirIgual`, `compararNombres`, `anotarGasto`, `resolverParticipantes`, `buscarMiembro`.
- `src/ordenes/gasto-anotar.ts`: lectura de opciones, `falloDeUso`, mensaje de confirmación con `repartirIgual` + `enumerar`.
- `src/argumentos.ts`: `leerArgumentos` ya admite `--opcion valor` y `--opcion=valor`, y rechaza opciones repetidas.
- `src/almacen.ts`: `validarGrupo` / `problemaDelGasto`. Los mensajes de ilegible van en minúscula y sin punto.
- `src/cli.ts`: tabla `ORDENES`, de la que sale la ayuda. `tests/cli.test.ts:26` fija el texto de `USO_GASTO_ANOTAR`.
- `tests/gasto.test.ts`, `tests/gasto-anotar.test.ts`: estilo de los tests (`it.each`, `ejecutar` con `CUENTAS_DIR` temporal, comprobar que el fichero no cambia).

### Existing Patterns To Follow

- El dominio devuelve `{ ok: false, error }` con el mensaje en español, y la orden lo convierte en `fallo` (código 1, sin `Uso:`). Los errores de uso llevan `Uso:` con `falloDeUso`.
- Los nombres se guardan como están en el grupo, nunca como se escribieron.
- `anotarGasto` no cambia el grupo que recibe.

### Current Gaps

- No hay E2E aparte: la CLI se prueba entera a través de `ejecutar`, y eso es la cobertura de extremo a extremo.

## Technical Approach

1. **Dominio (`src/dominio/gasto.ts`)**
   - `export interface Reparto { tipo: "porcentajes" | "partes"; pesos: number[] }` y `Gasto.reparto?: Reparto`.
   - `repartirPorPesos(importeCentimos, participantes, pesos): Parte[]` implementa la regla 16. `repartirIgual` pasa a ser `repartirPorPesos(importe, participantes, participantes.map(() => 1))` o se mantiene, pero tiene que dar lo mismo.
   - `partesDelGasto(gasto): Parte[]` usa `reparto.pesos` si existe y, si no, pesos 1. Es la función que usarán la confirmación y, más adelante, los saldos.
   - `DatosDelGasto` gana `reparto?: { tipo: "porcentajes" | "partes"; entradas: readonly string[] }`, con el texto crudo de cada `Nombre=valor`. `anotarGasto` valida en el orden del escenario 6, resuelve los nombres y comprueba la suma y el desbordamiento. Después guarda `participantes` y `reparto: { tipo, pesos }`. Si `reparto` está, `participantes` se ignora (la exclusión la garantiza la CLI). Sin `reparto`, el gasto se construye sin la clave `reparto`.
2. **CLI (`src/ordenes/gasto-anotar.ts`)**
   - Opciones permitidas: `porcentajes` y `partes`. Si hay más de una de las tres, `falloDeUso("Usa solo una de --participantes, --porcentajes o --partes.")`, antes de leer el grupo.
   - `split(",")` y se pasa al dominio.
   - La confirmación usa `partesDelGasto(gasto)`.
   - `USO_GASTO_ANOTAR` termina en `[--participantes Ana,Bea | --porcentajes Ana=50,Bea=50 | --partes Ana=2,Bea=1]`.
3. **Ayuda (`src/cli.ts`)**: descripción `anota un gasto a partes iguales, por porcentajes o por partes`.
4. **Almacén (`src/almacen.ts`)**: `problemaDelGasto` acepta que falte `reparto`. Si está, lo valida como en el escenario 7. Un `reparto` válido se conserva al reescribir.

## Expected File Changes

- `src/dominio/gasto.ts`: modificar. Tipos, `repartirPorPesos`, `partesDelGasto`, validación en `anotarGasto`.
- `src/ordenes/gasto-anotar.ts`: modificar. Opciones, exclusión, uso y confirmación.
- `src/cli.ts`: modificar. Descripción en la ayuda.
- `src/almacen.ts`: modificar. Validación de `reparto`.
- `tests/gasto.test.ts`: modificar. Regla 16 y equivalencia con `repartirIgual`.
- `tests/gasto-anotar.test.ts`: modificar. Escenarios 1–7.
- `tests/cli.test.ts`: modificar. El texto de uso nuevo.

## Visual Design Impact

- UI involved: no (CLI de texto). Design source: no aplica. New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: actualizar. En "Datos", mencionar el campo opcional `reparto` (`tipo`, `pesos` en el orden de `participantes`) y que las partes se recalculan con `partesDelGasto`, no con `repartirIgual`. En "Capas", nombrar la nueva función del dominio.
- `CONSTRAINTS.md`: no hace falta. No existe y la regla de los céntimos enteros ya está en `AGENTS.md`.
- `AGENTS.md`: no hace falta. No cambia el flujo de trabajo.
- `docs/domain-model.md`, `CONTEXT.md`: no hace falta. Ya tienen las reglas 14–16 y los términos `Peso` y `Porcentaje`.
- `README.md`: no hace falta. No documenta órdenes concretas; la ayuda sale de `src/cli.ts`.

## Implementation Plan

1. Dominio: `repartirPorPesos` y `partesDelGasto`, con tests puros.
2. Dominio: validación del reparto en `anotarGasto`, con tests de los mensajes.
3. Almacén: validación de `reparto` al leer, con tests de ilegible.
4. CLI: opciones, exclusión, uso, ayuda y confirmación, con tests a través de `ejecutar`.
5. Actualizar `ARCHITECTURE.md` y pasar la verificación.

## Implementation Tasks

- [ ] Añadir `Reparto`, `Gasto.reparto?` y `repartirPorPesos` con enteros. Test: escenarios 1, 2 y 4, y que con pesos iguales sale lo mismo que `repartirIgual` para importes de 1 a 1000 y de 1 a 5 participantes.
- [ ] Test de propiedad: para pesos aleatorios pequeños, las partes suman el importe y `|parte_i − importe·v_i/S| < 1 céntimo`.
- [ ] Añadir `partesDelGasto` y usarla en la confirmación.
- [ ] Ampliar `DatosDelGasto` y `anotarGasto` con todas las comprobaciones y mensajes del escenario 6.
- [ ] Validar `reparto` en `problemaDelGasto` (escenario 7).
- [ ] Añadir `porcentajes` y `partes` a `leerArgumentos`, con la exclusión, el uso y la ayuda. Actualizar `tests/cli.test.ts`.
- [ ] Tests CLI de los escenarios 1–7, comprobando que el fichero no cambia en los errores.
- [ ] Actualizar `ARCHITECTURE.md`.

## Verification Plan

- `pnpm typecheck` pasa.
- `pnpm test` pasa, con los tests nuevos y sin modificar las expectativas que ya había en `tests/gasto-anotar.test.ts` (solo se cambia el texto de uso en `tests/cli.test.ts`).
- Prueba a mano en una carpeta temporal:
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso" "Cena" --importe 1,00 --pagador Ana --partes Ana=1,Bea=2
  pnpm cuentas gasto anotar "Piso" "Luz" --importe 10 --pagador Bea --porcentajes Ana=50,Bea=40
  pnpm cuentas ayuda
  ```
  Resultado esperado: el escenario 1 da código 0, la segunda orden da el mensaje de la suma 90 % con código 1, y la ayuda muestra la línea de uso nueva.
- E2E: no hay un comando aparte. Los tests a través de `ejecutar` cubren el flujo completo de la CLI (convención de `AGENTS.md`).

Code quality commands: `pnpm typecheck`, `pnpm test`. No hay lint ni comprobación de formato (decisión registrada en `docs/build-brief.md`).

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test`, con el número de tests.
- Salida de la prueba a mano y el JSON del grupo después del escenario 1.

## Validator Checklist

- [ ] Los escenarios 1–7 tienen un test y pasan. Los mensajes coinciden con la tabla y el de la suma es exacto.
- [ ] Los gastos a partes iguales no tienen `reparto` y los tests que ya había no cambian sus expectativas.
- [ ] No hay aritmética con decimales: cocientes y restos enteros, y el desbordamiento controlado.
- [ ] El dominio sigue sin importar Node. Las reglas están en `src/dominio/` y no en la orden.
- [ ] `ARCHITECTURE.md` está actualizado.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] Ni órdenes nuevas ni cambios fuera del alcance de esta feature.
- [ ] `feature_list.json` se actualizó correctamente (`PROGRESS.md` no existe en el repo).
