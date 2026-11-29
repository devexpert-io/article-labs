# Feature Implementation Spec: Repartir un gasto por partes o porcentajes

## Source Feature

- `id`: reparto-desigual
- `area`: dominio del gasto, CLI `gasto anotar`, almacén
- `depends_on`: []
- `status`: not_started
- `source`: `feature_list.json`

## Goal

`gasto anotar` permite repartir un gasto de forma desigual: `--porcentajes Ana=50,Bea=30,Carlos=20` o `--partes Ana=2,Bea=1`. Los participantes son exactamente los nombres de la lista. Las partes se calculan con las reglas 14 a 17 de `docs/domain-model.md` (resto mayor y desempate alfabético). El reparto se guarda en el gasto y la confirmación muestra las partes con el mismo formato que el reparto a partes iguales.

## Non-Goals

- Repartir por importes fijos (`Ana=12,50`).
- Pesos con decimales, peso 0 o pesos negativos.
- Combinar `--participantes`, `--porcentajes` y `--partes`.
- Editar o borrar gastos, saldos o liquidación (no existen todavía).
- Mostrar pesos o porcentajes en la confirmación.
- Cambiar el comportamiento ni el formato guardado de los gastos a partes iguales.

## Job Story

Cuando un gasto del grupo no se reparte a partes iguales,
quiero anotarlo indicando el porcentaje o las partes de cada participante,
para que a cada uno le toque lo justo sin hacer cuentas fuera de la CLI.

## Users And Permissions

- Miembro que usa la CLI en local: puede anotar gastos en cualquier grupo de su carpeta de datos. No hay cuentas ni permisos.

## Acceptance Scenarios

Grupo de partida: `grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos`. Todo a través de `ejecutar` con `CUENTAS_DIR` temporal.

### Escenario 1: porcentajes exactos

When `gasto anotar "Piso Lavapiés" "Compra" --importe 100 --pagador Carlos --porcentajes Ana=50,Bea=30,Carlos=20`
Then `codigo: 0`, salida `Gasto 1 anotado en "Piso Lavapiés": "Compra", 100,00 €, pagado por Carlos. Partes: Ana 50,00 €, Bea 30,00 € y Carlos 20,00 €.`
And el gasto guardado es `{ id: 1, concepto: "Compra", importeCentimos: 10000, pagador: "Carlos", participantes: ["Ana","Bea","Carlos"], reparto: { tipo: "porcentajes", pesos: [50,30,20] } }`.

### Escenario 2: partes con céntimo sobrante para el mayor resto

When `... "Cena" --importe 10 --pagador Ana --partes Ana=2,Bea=1`
Then `Partes: Ana 6,67 € y Bea 3,33 €.`. Carlos no participa. Se guarda `participantes: ["Ana","Bea"]` y `reparto: { tipo: "partes", pesos: [2,1] }`.

### Escenario 3: el mayor resto no es el primero alfabéticamente

When `... "Cena" --importe 10 --pagador Ana --partes Ana=1,Bea=2`
Then `Partes: Ana 3,33 € y Bea 6,67 €.`

### Escenario 4: empate de restos, desempate alfabético y parte de 0,00 €

When `... "Chicle" --importe 0,01 --pagador Carlos --porcentajes Bea=50,Ana=50`
Then `Partes: Ana 0,01 € y Bea 0,00 €.` (partes en orden alfabético). Se guarda `participantes: ["Bea","Ana"]` y `pesos: [50,50]`, en el orden escrito.

### Escenario 5: pesos iguales equivalen a partes iguales

When `... --importe 10 --pagador Ana --partes Ana=1,Bea=1,Carlos=1`
Then `Partes: Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €.`, igual que sin opciones.

### Escenario 6: nombres resueltos como los del grupo y pagador fuera de la lista

When `... --pagador ana --partes " béa =3, carlos=1"`
Then `codigo: 0`, `participantes: ["Bea","Carlos"]`, `pesos: [3,1]`, pagador `Ana`.

### Escenario 7: opciones combinadas

When se usan dos de `--participantes`, `--porcentajes` y `--partes` (en cualquier combinación)
Then `codigo: 1`, salida `Usa solo una de --participantes, --porcentajes o --partes.\nUso: pnpm cuentas <USO_GASTO_ANOTAR>`. No se guarda nada.

### Escenario 8: errores de la lista (codigo 1, el fichero no cambia)

| Valor | Mensaje |
| --- | --- |
| `--porcentajes Ana=50,Bea=40` | `Los porcentajes suman 90 % y tienen que sumar 100 %.` |
| `--porcentajes Ana=60,Bea=60` | `Los porcentajes suman 120 % y tienen que sumar 100 %.` |
| `--partes Ana,Bea=1` | `"Ana" no tiene peso. Escribe cada participante como Nombre=número, por ejemplo Ana=2.` |
| `--partes Ana=0,Bea=1` | `El peso de Ana tiene que ser un número entero mayor que cero, no "0".` |
| `--partes Ana=1,5,Bea=1` | `"5" no tiene peso. Escribe cada participante como Nombre=número, por ejemplo Ana=2.` |
| `--partes Ana=-1,Bea=1` / `Ana=1.5` / `Ana=dos` | `El peso de Ana tiene que ser un número entero mayor que cero, no "<valor>".` |
| `--partes =2,Bea=1` / `Ana=1,,Bea=1` | `Hay un nombre vacío en la lista de participantes.` |
| `--partes Ana=1,ana=2` | `Ana aparece más de una vez entre los participantes.` |
| `--partes Ana=1,Dani=1` | `"Dani" no es miembro del grupo "Piso Lavapiés".` |

El peso se lee después de quitar espacios. Solo vale `^\d+$`, tiene que ser un entero seguro y mayor que cero. Si un elemento tiene más de un `=`, todo lo que va tras el primero es el peso y falla como peso no válido. La suma de porcentajes se comprueba después de validar nombres y pesos.

### Escenario 9: ficheros anteriores y repartos corruptos

Given un fichero con gastos sin `reparto`
When se anota otro gasto
Then los gastos antiguos se conservan tal cual, sin campo `reparto`, y se leen como partes iguales.

Given un gasto guardado con un `reparto` no válido (tipo desconocido, número de pesos distinto del de participantes, peso no entero o ≤ 0, porcentajes que no suman 100)
When se ejecuta `gasto anotar` sobre ese grupo
Then `codigo: 1`, salida `El grupo "Piso Lavapiés" no se puede leer: el reparto del gasto <id> no es válido.`

### Escenario 10: ayuda

`pnpm cuentas ayuda` muestra el uso `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]` y la descripción `anota un gasto repartido a partes iguales, por porcentajes o por partes`.

## Repository Research

### Files Inspected

- `AGENTS.md`, `ARCHITECTURE.md`, `CONTEXT.md`, `docs/domain-model.md`, `docs/build-brief.md`, `docs/risks-and-open-questions.md`: reglas, capas y decisiones de esta feature.
- `feature_list.json`: entrada de la feature. `PROGRESS.md` no existe.
- `src/dominio/gasto.ts`: `Gasto`, `Parte`, `repartirIgual`, `anotarGasto`, `resolverParticipantes`, `buscarMiembro`, `compararNombres`.
- `src/dominio/dinero.ts`: `parsearImporte` y `formatearImporte`.
- `src/ordenes/gasto-anotar.ts`: lectura de opciones, `falloDeUso`, mensaje de confirmación.
- `src/almacen.ts`: `validarGrupo` y `problemaDelGasto`.
- `src/argumentos.ts`: `leerArgumentos` con la lista de opciones permitidas.
- `src/cli.ts`: tabla `ORDENES` (uso y descripción de la ayuda).
- `tests/gasto-anotar.test.ts`, `tests/gasto.test.ts`, `tests/cli.test.ts`: estilo de los tests y comprobaciones exactas de salida.

### Existing Patterns To Follow

- El dominio devuelve `{ ok: true, ... } | { ok: false, error }` con el mensaje en español. Nunca lanza.
- La orden separa la lista con `split(",")` y el dominio normaliza los nombres (`normalizarNombre`, `buscarMiembro`).
- Las partes se devuelven en orden alfabético con `compararNombres`.
- Los errores de uso llevan `\nUso: pnpm cuentas ...` (`falloDeUso`). Los errores de datos no lo llevan.
- Los tests de la CLI comparan la salida exacta con `toEqual` y releen el JSON guardado.

### Current Gaps

- No hay tests directos de `almacen.ts`. El escenario 9 se prueba a través de `ejecutar`, escribiendo el fichero a mano como en el escenario 10 actual de `tests/gasto-anotar.test.ts`.
- `tests/cli.test.ts` comprueba el uso literal de `gasto anotar`, así que hay que actualizarlo.

## Technical Approach

**Dominio (`src/dominio/gasto.ts`)**
- Tipos: `TipoDeReparto = "porcentajes" | "partes"` y `Reparto = { tipo: TipoDeReparto; pesos: number[] }`. `Gasto` gana `reparto?: Reparto`, con `pesos[i]` como peso de `participantes[i]`. Los gastos a partes iguales no llevan el campo.
- `repartirConPesos(importeCentimos, participantes, pesos): Parte[]` (regla 16). Calcula con `BigInt` cada `importe × peso`, la división entera entre la suma de pesos y el resto, para que no haya desbordamiento con importes o pesos grandes. Los céntimos sobrantes van, de uno en uno, al orden "resto descendente y luego `compararNombres`". Devuelve las partes en orden alfabético y en `number`.
- `partesDelGasto(gasto: Gasto): Parte[]`: usa `repartirIgual` sin `reparto` y `repartirConPesos` con él. Es el único punto que usan la confirmación y, más adelante, los saldos.
- `DatosDelGasto` gana `reparto?: { tipo: TipoDeReparto; elementos: readonly string[] }`, con los elementos `Nombre=peso` sin separar. Si vienen `participantes` y `reparto` a la vez es un error de programación: la orden lo impide antes.
- `anotarGasto` con `reparto`: separa cada elemento por el primer `=`, normaliza y resuelve los nombres con la misma lógica que `resolverParticipantes` (extraer un helper común para no duplicar los mensajes de nombre vacío, no miembro y repetido), valida los pesos y, si es por porcentajes, la suma. Para los mensajes, ver el escenario 8. El orden de validación es: elemento sin `=`, nombre vacío o no miembro o repetido, y peso no válido, por elemento y en orden; después la suma.
- Se exporta un validador puro `repartoValido(reparto: unknown, numeroDeParticipantes): boolean`, que usa el almacén.

**Orden (`src/ordenes/gasto-anotar.ts`)**
- Opciones permitidas: `importe`, `pagador`, `participantes`, `porcentajes` y `partes`. Si hay más de una de las tres de reparto, se devuelve `falloDeUso("Usa solo una de --participantes, --porcentajes o --partes.")` antes de leer el grupo.
- Pasa `reparto: { tipo, elementos: valor.split(",") }` al dominio.
- La confirmación usa `partesDelGasto(gasto)` en lugar de `repartirIgual`. El texto no cambia.
- Se actualiza `USO_GASTO_ANOTAR` como en el escenario 10.

**Almacén (`src/almacen.ts`)**
- En `problemaDelGasto`: si `reparto !== undefined` y `!repartoValido(reparto, participantes.length)`, devuelve `el reparto del gasto ${id} no es válido`. Del dominio solo importa la función pura de validación.

**CLI (`src/cli.ts`)**: descripción nueva en la fila de `gasto anotar`.

## Expected File Changes

- `src/dominio/gasto.ts`: modificar (tipos, `repartirConPesos`, `partesDelGasto`, lectura de pesos, `repartoValido`).
- `src/ordenes/gasto-anotar.ts`: modificar (opciones, exclusividad, confirmación y uso).
- `src/almacen.ts`: modificar (validar `reparto`).
- `src/cli.ts`: modificar (descripción).
- `tests/gasto.test.ts`: modificar (`repartirConPesos`, `partesDelGasto`, `anotarGasto` con reparto).
- `tests/gasto-anotar.test.ts`: modificar (escenarios 1 a 9).
- `tests/cli.test.ts`: modificar (uso nuevo, escenario 10).
- `ARCHITECTURE.md`: modificar (sección Datos).

## Visual Design Impact

- UI involved: no. Es una CLI de texto. `DESIGN.md` no aplica.

## Durable Documentation Impact

- `ARCHITECTURE.md`: update. En Datos, cada gasto puede tener `reparto` (`tipo` y `pesos` en el orden de `participantes`), y las partes se recalculan con `partesDelGasto`, no con `repartirIgual`. En Capas, `gasto.ts` también hace el reparto con pesos. El almacén importa del dominio `claveDeNombre` y `repartoValido`.
- `CONSTRAINTS.md`: not needed. No existe, y las reglas duraderas ya están en `docs/domain-model.md`.
- `AGENTS.md`: not needed. No cambia el flujo de trabajo.
- `CONTEXT.md` y `docs/domain-model.md`: not needed. Ya se actualizaron en el build-brief (reglas 14 a 17, Peso y Reparto).
- `docs/risks-and-open-questions.md`: update. Hay que quitar las dos preguntas de implementación, que esta spec resuelve (mensajes y `BigInt`).

## Implementation Plan

1. Dominio: tipos, `repartirConPesos`, `partesDelGasto` y tests puros (reglas 5, 16 y 17 y casos límite).
2. Dominio: lectura y validación de pesos en `anotarGasto` y `repartoValido`, con tests.
3. Almacén: validación de `reparto`.
4. Orden y CLI: opciones, exclusividad, confirmación, uso y descripción, con tests a través de `ejecutar`.
5. Documentación: `ARCHITECTURE.md` y `docs/risks-and-open-questions.md`.

## Implementation Tasks

- [ ] Añadir `TipoDeReparto`, `Reparto` y `Gasto.reparto?` en `src/dominio/gasto.ts`.
- [ ] Implementar `repartirConPesos` con `BigInt`. Tests: 10,00 € con 2/1 y con 1/2, 0,01 € con 50/50, pesos iguales igual que `repartirIgual`, suma exacta en varios importes y nadie con más de un céntimo sobre su parte redondeada hacia abajo.
- [ ] Implementar `partesDelGasto` y testear los dos caminos.
- [ ] Extraer de `resolverParticipantes` la resolución de un nombre (vacío, no miembro o repetido) y reutilizarla.
- [ ] Ampliar `DatosDelGasto` y `anotarGasto` con `reparto`. Tests de cada fila del escenario 8 y de que el grupo recibido no cambia.
- [ ] Añadir `repartoValido` y usarlo en `problemaDelGasto`.
- [ ] Ampliar `gasto-anotar.ts`: opciones, exclusividad, `partesDelGasto` y `USO_GASTO_ANOTAR`.
- [ ] Actualizar la descripción en `src/cli.ts` y el test de ayuda.
- [ ] Tests CLI de los escenarios 1 a 10, comprobando en los errores que el fichero no cambia (comparar `texto()` antes y después).
- [ ] Actualizar `ARCHITECTURE.md` y `docs/risks-and-open-questions.md`.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todos los tests pasan, también los anteriores sin cambios, salvo el uso literal de `tests/cli.test.ts`.
- Prueba a mano con `CUENTAS_DIR` temporal (nunca `.cuentas/` del repo):
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso" "Cena" --importe 10 --pagador Ana --partes Ana=2,Bea=1
  pnpm cuentas gasto anotar "Piso" "Compra" --importe 100 --pagador Carlos --porcentajes Ana=50,Bea=30,Carlos=20
  pnpm cuentas gasto anotar "Piso" "X" --importe 1 --pagador Ana --partes Ana=1 --participantes Ana
  pnpm cuentas ayuda
  ```
  Se espera: los escenarios 2 y 1 y el error del escenario 7 (código 1).
- No hay E2E persistente en el repo. Los tests a través de `ejecutar` son la cobertura de extremo a extremo que pide `AGENTS.md`.

Code quality commands (`AGENTS.md`, Verificación): `pnpm typecheck` y `pnpm test`. Lint y formato: none for now (`docs/build-brief.md`).

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test` (número de tests).
- Salida de la prueba a mano anterior.
- Nombres de los tests nuevos por escenario.

## Validator Checklist

- [ ] Implementation stays within this feature's scope (ver Non-Goals).
- [ ] Los escenarios 1 a 10 pasan con las salidas exactas indicadas.
- [ ] Los gastos a partes iguales se guardan sin `reparto` y los tests anteriores siguen pasando.
- [ ] Las partes se calculan solo con funciones puras del dominio y con céntimos enteros; `src/dominio/` no importa Node.
- [ ] Verification evidence is present.
- [ ] E2E: no hay arnés persistente y los tests a través de `ejecutar` cubren el flujo.
- [ ] `feature_list.json` actualizado (`PROGRESS.md` no existe en el repo).
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] `ARCHITECTURE.md` refleja el campo `reparto`.
- [ ] No unrelated product behavior or extra feature work was added.
