# Feature Implementation Spec: Repartir un gasto por partes o porcentajes

## Source Feature

- `id`: reparto-desigual
- `area`: dominio de gastos + orden `gasto anotar`
- `depends_on`: [] (se apoya en `gasto anotar`, que ya existe en `src/`)
- `status`: not_started
- `source`: `feature_list.json`

## Goal

`gasto anotar` puede repartir un gasto de forma desigual, además de a partes iguales:

- `--porcentajes Ana=50,Bea=30,Carlos=20`: cada participante paga su porcentaje del importe.
- `--partes Ana=2,Bea=1`: cada participante paga en proporción a su número de partes (Ana paga el doble que Bea).

Los participantes son exactamente los de la lista. Las partes se calculan en céntimos enteros, suman exactamente el importe y el mensaje de confirmación tiene el mismo formato que el reparto a partes iguales. El gasto guarda cómo se repartió, para que las partes se puedan recalcular siempre igual.

## Non-Goals

- Repartir por importes fijos (`Ana=12,50`) o mezclar formas de reparto en un gasto.
- Porcentajes o partes con decimales (`33,3`): solo enteros. Ver "Decisiones".
- Saldos, liquidación, pagos, listar o borrar gastos (features futuras; solo deben poder usar `partesDelGasto`).
- Cambiar el reparto a partes iguales: con `--participantes` o sin opción de reparto, todo sigue igual, también el JSON guardado.
- Editar gastos ya anotados.

## Job Story

Cuando un gasto del grupo no se reparte a partes iguales (una habitación más grande, alguien que come el doble),
quiero anotarlo indicando porcentajes o partes por miembro,
para que a cada uno le toque lo justo sin hacer cuentas a mano.

## Users And Permissions

- Cualquiera que use la CLI: no hay cuentas ni permisos. Un `Miembro` es solo un nombre del grupo.

## Decisiones (contrato, no reabrir al implementar)

1. **Pesos enteros**: cada porcentaje o número de partes es un entero mayor que cero (`/^\d+$/` tras quitar espacios). Los porcentajes suman exactamente 100. Las partes pueden sumar cualquier cosa.
2. **Mismo algoritmo para los dos**: un porcentaje es un peso cuyo total es 100. Para cada participante, `base = floor(importe * peso / total)` y `resto = (importe * peso) % total`. Los céntimos sobrantes (`importe - Σ base`, siempre menos que el número de participantes) se dan de uno en uno a los de **mayor resto**; si empatan, por orden alfabético (regla 13, `compararNombres`). Con todos los pesos iguales da exactamente lo mismo que `repartirIgual`.
3. **Orden de las partes** en la respuesta y en el mensaje: alfabético (`compararNombres`), como `repartirIgual`.
4. **Exclusivas**: `--participantes`, `--porcentajes` y `--partes` no se combinan entre sí. El pagador puede no estar en la lista (regla de "el pagador no participa").
5. **Formato guardado**: un gasto desigual añade `reparto: { tipo: "porcentajes" | "partes", pesos: number[] }`, con `pesos[i]` de `participantes[i]`, y `participantes` en el orden en que se escribieron, ya resueltos a los nombres del grupo. Un gasto a partes iguales **no** lleva `reparto` (ficheros antiguos y tests actuales siguen valiendo).
6. **Desbordamiento**: si `importe * total` no es un entero seguro (`Number.isSafeInteger`), error.
7. Vocabulario: en código, los números de la lista se llaman `pesos`; `Parte` sigue siendo el dinero que le toca a cada participante (`CONTEXT.md`).

## Acceptance Scenarios

Grupo de partida: `grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos`, con `CUENTAS_DIR` temporal.

### Scenario 1: porcentajes exactos
When `gasto anotar "Piso Lavapiés" "Luz" --importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20`
Then código 0 y salida `Gasto 1 anotado en "Piso Lavapiés": "Luz", 10,00 €, pagado por Ana. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`
And el gasto guardado es `{ id: 1, concepto: "Luz", importeCentimos: 1000, pagador: "Ana", participantes: ["Ana","Bea","Carlos"], reparto: { tipo: "porcentajes", pesos: [50,30,20] } }`.

### Scenario 2: partes con céntimo sobrante al mayor resto
When `... "Cena" --importe 10,00 --pagador Carlos --partes Bea=2,Ana=1`
Then `Partes: Ana 3,33 € y Bea 6,67 €.` (Bea tiene resto 2/3, Ana 1/3; el orden alfabético solo desempata)
And se guarda `participantes: ["Bea","Ana"]`, `reparto: { tipo: "partes", pesos: [2,1] }`. Carlos no participa.

### Scenario 3: empate de restos por orden alfabético
When `... --importe 1,02 --pagador Ana --partes Carlos=1,Ana=2,Bea=1`
Then `Partes: Ana 0,51 €, Bea 0,26 € y Carlos 0,25 €.`

### Scenario 4: pesos iguales equivalen a partes iguales
When `... --importe 10,00 --pagador Ana --partes Ana=1,Bea=1,Carlos=1`
Then `Partes: Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €.` (igual que sin opción).

### Scenario 5: nombres y espacios se resuelven como los del grupo
When `... --porcentajes "ana = 60, BEA=40"` (o `--porcentajes=ana=60,BEA=40`)
Then partes de `Ana` y `Bea` con sus nombres guardados; se guarda `participantes: ["Ana","Bea"]`.

### Scenario 6: errores, código 1 y el fichero no cambia
| Entrada | Salida exacta |
|---|---|
| `--porcentajes Ana=50,Bea=40` | `Los porcentajes suman 90 % y tienen que sumar 100 %.` |
| `--porcentajes Ana=50,Bea` | `Falta el porcentaje de "Bea". Escríbelo así: Bea=50.` |
| `--partes Ana=2,Bea` | `Falta la parte de "Bea". Escríbelo así: Bea=1.` |
| `--porcentajes Ana=50,,Bea=50` / `=50,Bea=50` | `Hay un nombre vacío en la lista de porcentajes.` |
| `--partes Ana=2,=1` | `Hay un nombre vacío en la lista de partes.` |
| `--porcentajes Ana=50,Dani=50` | `"Dani" no es miembro del grupo "Piso Lavapiés".` |
| `--partes Ana=1,ana=2` | `Ana aparece más de una vez en la lista de partes.` |
| `--porcentajes Ana=50.5,Bea=49.5` | `El porcentaje de Ana tiene que ser un número entero mayor que cero: "50.5".` |
| `--partes Ana=0,Bea=1` | `La parte de Ana tiene que ser un número entero mayor que cero: "0".` |
| `--partes Ana=-1,Bea=1` | `La parte de Ana tiene que ser un número entero mayor que cero: "-1".` |
| importe `90071992547409,91` con `--partes Ana=1000,Bea=1` | `El importe es demasiado grande para repartirlo así.` |
| `--porcentajes Ana=100 --partes Ana=1` | `Usa solo una forma de reparto: --participantes, --porcentajes o --partes.` + `\nUso: ...` |
| `--participantes Ana,Bea --partes Ana=1` | igual que la anterior, con `Uso:` |

Orden de validación: argumentos de uso (exclusividad incluida) → concepto → importe → pagador → cada entrada de la lista en orden (falta `=` → nombre vacío → miembro → repetido → peso) → suma de porcentajes → desbordamiento. Se separa por la **última** `=` de cada entrada; nombre y peso se recortan.

### Scenario 7: ficheros antiguos y gastos iguales
Given un fichero con gastos sin `reparto`
When se anota un gasto con `--porcentajes`
Then los gastos anteriores se conservan sin `reparto` y el nuevo lo lleva.

### Scenario 8: fichero con `reparto` imposible
Given un gasto guardado con `reparto` mal formado (tipo desconocido, `pesos` de otra longitud que `participantes`, peso no entero positivo, porcentajes que no suman 100)
When `gasto anotar` lee el grupo
Then código 1 con `El grupo "Piso Lavapiés" no se puede leer: el reparto del gasto <id> no es válido.`

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `ARCHITECTURE.md`, `docs/domain-model.md`, `README.md`, `package.json`.
- `src/dominio/gasto.ts` — `Gasto`, `Parte`, `repartirIgual`, `compararNombres`, `anotarGasto`, `buscarMiembro`.
- `src/dominio/dinero.ts` — `parsearImporte`, `formatearImporte`; patrón de lectura `{ ok, error }`.
- `src/dominio/grupo.ts` — `normalizarNombre`, `claveDeNombre`.
- `src/ordenes/gasto-anotar.ts` — orden actual, `USO_GASTO_ANOTAR`, `falloDeUso`, mensaje de confirmación.
- `src/argumentos.ts` — `leerArgumentos` (admite `--x=a=b`: corta en la primera `=`).
- `src/almacen.ts` — `validarGrupo`, `problemaDelGasto`.
- `src/cli.ts` — tabla `ORDENES` (uso y descripción en la ayuda).
- `tests/gasto.test.ts`, `tests/gasto-anotar.test.ts`, `tests/cli.test.ts` (línea 26 comprueba el uso en la ayuda).

### Existing Patterns To Follow

- Dominio puro que devuelve `{ ok: true, ... } | { ok: false, error }` con mensajes en español; las órdenes no tienen reglas.
- Errores de uso con `falloDeUso` (añade `Uso:`); errores de datos con `fallo` sin `Uso:`.
- Tests de CLI con `ejecutar` y carpeta temporal en `CUENTAS_DIR`; `it.each` para tablas de errores comprobando que el fichero no cambia.

### Current Gaps

- No existen `PROGRESS.md` ni `docs/specs/` previos (esta es la primera spec). No hay E2E aparte de los tests de `ejecutar`.

## Technical Approach

- **`src/dominio/gasto.ts`**:
  - `type TipoDeReparto = "porcentajes" | "partes"`; `Gasto` gana `reparto?: { tipo: TipoDeReparto; pesos: number[] }`.
  - `repartirPorPesos(importeCentimos, participantes, pesos): Parte[]` según la decisión 2, aritmética entera.
  - `partesDelGasto(gasto): Parte[]` → `repartirIgual` o `repartirPorPesos` según `reparto`. Es la única función que deben usar la orden y las features futuras.
  - `DatosDelGasto` gana `reparto?: { tipo: TipoDeReparto; texto: string }` (el valor tal cual de la opción). `anotarGasto` lo trocea con una función interna `resolverReparto(grupo, tipo, texto)` que aplica el orden de validación y los mensajes del escenario 6, y comprueba la suma y el desbordamiento.
  - Si el diseño interno de los tipos cambia, se mantienen los mensajes y el JSON guardado: eso es el contrato.
- **`src/ordenes/gasto-anotar.ts`**: acepta `porcentajes` y `partes`; si hay más de una de `participantes|porcentajes|partes`, `falloDeUso("Usa solo una forma de reparto: --participantes, --porcentajes o --partes.")` antes de leer el grupo. El mensaje usa `partesDelGasto(gasto)`. `USO_GASTO_ANOTAR` pasa a `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`.
- **`src/cli.ts`**: descripción `anota un gasto repartido a partes iguales, por porcentajes o por partes`.
- **`src/almacen.ts`**: `problemaDelGasto` valida `reparto` si está (decisión 5 y escenario 8) y lo conserva en el gasto leído.

## Expected File Changes

- `src/dominio/gasto.ts` — modify; tipos, `repartirPorPesos`, `partesDelGasto`, lectura del reparto.
- `src/ordenes/gasto-anotar.ts` — modify; opciones nuevas, exclusividad, uso, mensaje.
- `src/cli.ts` — modify; descripción de la orden.
- `src/almacen.ts` — modify; validar y conservar `reparto`.
- `tests/gasto.test.ts` — modify; `repartirPorPesos`, `partesDelGasto`, `anotarGasto` con reparto.
- `tests/gasto-anotar.test.ts` — modify; escenarios 1-8.
- `tests/cli.test.ts` — modify; uso nuevo en la ayuda.
- `docs/domain-model.md`, `CONTEXT.md`, `ARCHITECTURE.md` — modify (ver abajo).

## Visual Design Impact

- UI involved: no (solo texto de CLI). `DESIGN.md` no aplica.

## Durable Documentation Impact

- `ARCHITECTURE.md`: update — el gasto guarda `reparto` opcional; las partes se recalculan con `partesDelGasto` (no `repartirIgual`); `gasto.ts` incluye reparto por pesos.
- `CONSTRAINTS.md`: not needed — no existe y no hay regla nueva de agente; las reglas van al modelo de dominio.
- `AGENTS.md`: not needed — el flujo de trabajo no cambia.
- `docs/domain-model.md`: update — "Gasto" y la relación ganan forma de reparto; regla 4 pasa a "por defecto, a partes iguales"; regla nueva 14 (porcentajes enteros > 0 que suman 100, partes enteras > 0, participantes = los de la lista, céntimos sobrantes al mayor resto y empate alfabético, pesos iguales = regla 4); escenario de ejemplo (10,00 € con Bea=2, Ana=1).
- `CONTEXT.md`: update — entrada **Reparto** (a partes iguales, por porcentajes o por partes) y aclarar que en "por partes" el número de partes no es la `Parte` (el dinero).

## Implementation Plan

1. Dominio: `repartirPorPesos` y `partesDelGasto` con tests unitarios.
2. Dominio: lectura y validación del reparto en `anotarGasto` con sus mensajes.
3. Almacén: validar y conservar `reparto`.
4. Orden y CLI: opciones, exclusividad, uso, mensaje con `partesDelGasto`.
5. Tests de CLI de los escenarios; documentos durables.

## Implementation Tasks

- [ ] Añadir tipos y `repartirPorPesos`; tests: escenarios 2-4 en puro, suma exacta y nadie con más de un céntimo de más en un barrido de importes/pesos, pesos iguales = `repartirIgual`.
- [ ] Añadir `partesDelGasto` y test con y sin `reparto`.
- [ ] Extender `DatosDelGasto`/`anotarGasto` con el reparto; tests de cada mensaje del escenario 6 (salvo exclusividad) y de que no cambia el grupo recibido.
- [ ] Ampliar `problemaDelGasto`; test del escenario 8 y de lectura de un gasto con `reparto` válido.
- [ ] Ampliar `gasto-anotar.ts` y `cli.ts`; actualizar `tests/cli.test.ts`.
- [ ] Tests de CLI de los escenarios 1-8 en `tests/gasto-anotar.test.ts`.
- [ ] Actualizar `docs/domain-model.md`, `CONTEXT.md`, `ARCHITECTURE.md`.
- [ ] `pnpm typecheck` y `pnpm test` en verde.

## Verification Plan

- `pnpm typecheck` — sin errores.
- `pnpm test` — todos en verde, también los tests existentes de reparto igual sin cambios en su JSON esperado.
- A mano, con `CUENTAS_DIR=$(mktemp -d)`: `pnpm cuentas ayuda` muestra el uso nuevo; escenarios 1 y 2 dan la salida exacta.
- E2E: no hay comando E2E persistente; los tests a través de `ejecutar` cubren el flujo completo de la CLI (regla de `AGENTS.md`).

Code quality commands: `pnpm typecheck`, `pnpm test` (no hay lint ni formateador definidos).

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test` (número de tests).
- Salida de los escenarios 1 y 2 a mano y del JSON guardado.

## Validator Checklist

- [ ] Alcance: solo `--porcentajes`/`--partes` en `gasto anotar`; nada de saldos, pagos ni importes fijos.
- [ ] Escenarios 1-8 pasan con las salidas exactas.
- [ ] Todo el cálculo es en céntimos enteros; ningún `/` sin `Math.floor` ni decimales en importes.
- [ ] Los gastos a partes iguales se guardan sin `reparto`; los ficheros antiguos se leen.
- [ ] `src/dominio/` sigue sin importar Node ni otras capas; la orden no contiene reglas.
- [ ] Documentos durables actualizados como se indica.
- [ ] `pnpm typecheck` y `pnpm test` pasan; `feature_list.json` actualizado con la evidencia (no existe `PROGRESS.md`; crearlo solo si el flujo del harness lo pide).
