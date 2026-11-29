# Feature Implementation Spec: Repartir un gasto por partes o porcentajes

## Source Feature

- `id`: reparto-desigual
- `area`: gastos (dominio + orden `gasto anotar` + almacén)
- `depends_on`: [] (se apoya en `grupo crear` y `gasto anotar`, ya presentes en el código)
- `status`: not_started
- `source`: `feature_list.json`
- `spec`: aprobada el 2026-11-29, incluido el redondeo por mayor resto con empate alfabético (R15)

## Goal

`gasto anotar` permite repartir un gasto de forma desigual con `--porcentajes Ana=50,Bea=30,Carlos=20` o con `--partes Ana=2,Bea=1`. Los participantes son exactamente los miembros de la lista. Las partes en céntimos suman siempre el importe (regla 5) y el mensaje de confirmación tiene el mismo formato que el del reparto a partes iguales.

El gasto guarda cómo se repartió (tipo y pesos), no las partes: las partes se siguen recalculando con una función pura, igual que hoy con `repartirIgual`, para que la futura feature de saldos las obtenga con una sola función.

## Non-Goals

- Repartir por importes fijos (`Ana=12,50`) o porcentajes con decimales.
- Saldos, liquidación, pagos o borrar gastos.
- Cambiar el reparto a partes iguales: su comportamiento, sus mensajes y su formato en disco no cambian.
- Editar gastos ya anotados.

## Job Story

Cuando un gasto del grupo no se reparte a partes iguales (una habitación más grande, alguien que come el doble),
quiero anotarlo indicando el porcentaje o las partes de cada participante,
para que a cada uno le toque lo que le corresponde sin hacer cuentas a mano.

## Users And Permissions

- Cualquiera que ejecute la CLI: no hay cuentas ni permisos. Solo se valida que los nombres sean miembros del grupo.

## Vocabulario (importante)

`Parte` en `CONTEXT.md` ya significa "lo que le toca pagar a cada participante" (un importe). Por eso, en código y documentos, el número de cada miembro en `--porcentajes`/`--partes` se llama **peso** (`pesos`), nunca "parte". La opción de la CLI se llama `--partes` porque así lo fija `feature_list.json`.

## Reglas nuevas (añadir a `docs/domain-model.md`)

- R14. Un gasto se puede repartir por porcentajes o por partes. Cada participante tiene un peso entero mayor que cero. En porcentajes, cada peso va de 1 a 100 y suman exactamente 100. Los participantes son los de la lista, sin repetir.
- R15. La parte de cada participante es `importe × peso / suma de pesos`, redondeada hacia abajo en céntimos. Los céntimos sobrantes van de uno en uno a quien tenga mayor resto en la división; si empatan, por orden alfabético (regla 13). Con pesos iguales el resultado coincide con la regla 4. Todo en enteros (usar `BigInt` en el producto para no salir de `Number.MAX_SAFE_INTEGER`).

## Acceptance Scenarios

Grupo de partida en todos: `grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos`.

### Escenario 1: porcentajes exactos
When `gasto anotar "Piso Lavapiés" "Alquiler" --importe 100 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20`
Then código 0 y salida `Gasto 1 anotado en "Piso Lavapiés": "Alquiler", 100,00 €, pagado por Ana. Partes: Ana 50,00 €, Bea 30,00 € y Carlos 20,00 €.`
And el gasto guardado es `{ id: 1, concepto: "Alquiler", importeCentimos: 10000, pagador: "Ana", participantes: ["Ana","Bea","Carlos"], reparto: { tipo: "porcentajes", pesos: [50,30,20] } }`.

### Escenario 2: partes con céntimo sobrante
When `... "Cena" --importe 10,00 --pagador Bea --partes Ana=2,Bea=1`
Then `Partes: Ana 6,67 € y Bea 3,33 €.` (666,67 → 666 + 1 sobrante por mayor resto). Carlos no participa.
And se guarda `participantes: ["Ana","Bea"]`, `reparto: { tipo: "partes", pesos: [2,1] }`.

### Escenario 3: el sobrante va al mayor resto, no al primero alfabético
When `... "Chicles" --importe 0,10 --pagador Ana --porcentajes Ana=33,Bea=33,Carlos=34`
Then `Partes: Ana 0,03 €, Bea 0,03 € y Carlos 0,04 €.`

### Escenario 4: empate de restos por orden alfabético y nombres resueltos
Given grupo `Viaje` con miembros `Bea,carlos,Ángel`
When `gasto anotar Viaje Peaje --importe 0,02 --pagador bea --partes "carlos=1, angel=1 ,BEA=1"`
Then `Partes: Ángel 0,01 €, Bea 0,01 € y carlos 0,00 €.` (las partes salen en orden alfabético, como hoy; los nombres se resuelven a los del grupo y se toleran espacios alrededor de nombre y número).

### Escenario 5: el pagador no está en la lista
When `... --pagador Carlos --partes Ana=1,Bea=3` con importe 8
Then `Partes: Ana 2,00 € y Bea 6,00 €.` y el pagador guardado es Carlos.

### Escenario 6: errores de uso (código 1, el fichero no cambia)
| Entrada | Mensaje (primera línea; los de uso añaden `\nUso: pnpm cuentas <USO_GASTO_ANOTAR>`) |
|---|---|
| `--porcentajes ... --partes ...` (o cualquiera con `--participantes`) | `Usa solo una de las opciones --participantes, --porcentajes y --partes.` + uso |
| `--partes Ana,Bea=1` | `En --partes, "Ana" no tiene la forma Nombre=número, por ejemplo Ana=2.` + uso |
| `--porcentajes Ana=50,Bea=` / `Ana=50,=50` | mismo mensaje de forma, con el trozo escrito (`"Bea="`, `"=50"`) + uso |
| `--partes Ana=0,Bea=1` / `Ana=1.5,Bea=1` / `Ana=-1,Bea=1` / `Ana=dos,Bea=1` | `En --partes, el peso de Ana tiene que ser un número entero mayor que cero.` |
| `--porcentajes Ana=150,...` | `En --porcentajes, el porcentaje de Ana tiene que ser un número entero entre 1 y 100.` |
| `--porcentajes Ana=50,Bea=40` | `Los porcentajes suman 90 % y tienen que sumar 100 %.` |
| `--partes Ana=1,Dani=1` | `"Dani" no es miembro del grupo "Piso Lavapiés".` (mensaje ya existente) |
| `--partes Ana=1,ana=2` | `Ana aparece más de una vez entre los participantes.` (ya existente) |

Los errores de valores de peso, suma, miembro y repetido vienen del dominio y no añaden la línea de uso, igual que los de `--participantes` hoy. Un solo participante (`--partes Ana=1`, `--porcentajes Ana=100`) es válido: se lleva todo el importe.

### Escenario 7: compatibilidad
Given un fichero con gastos anotados antes de esta feature (sin `reparto`)
When se anota otro gasto, igual o desigual
Then el fichero se lee, los gastos viejos no cambian y los gastos a partes iguales nuevos siguen sin clave `reparto`.

### Escenario 8: fichero con `reparto` imposible
Given un gasto guardado con `reparto` mal formado (tipo desconocido, `pesos` de otra longitud que `participantes`, peso no entero positivo, porcentajes que no suman 100)
When se anota un gasto en ese grupo
Then código 1 y `El grupo "Piso Lavapiés" no se puede leer: el reparto del gasto <id> no es válido.`

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `ARCHITECTURE.md`, `docs/domain-model.md`, `README.md`, `package.json` — convenciones, glosario, capas, reglas 1-13.
- `src/dominio/gasto.ts` — `Gasto`, `DatosDelGasto`, `anotarGasto`, `repartirIgual`, `resolverParticipantes`, `buscarMiembro`, `compararNombres`.
- `src/dominio/dinero.ts` — `parsearImporte`, `formatearImporte`.
- `src/dominio/grupo.ts` — `normalizarNombre`, `claveDeNombre`.
- `src/ordenes/gasto-anotar.ts` — lectura de opciones, `falloDeUso`, mensaje de confirmación.
- `src/almacen.ts` — `validarGrupo` / `problemaDelGasto`.
- `src/argumentos.ts`, `src/cli.ts`, `src/ordenes/texto.ts`, `src/ordenes/orden.ts`.
- `tests/gasto.test.ts`, `tests/gasto-anotar.test.ts` (patrón con `mkdtempSync` + `CUENTAS_DIR`), lista del resto de tests.
- No existen `PROGRESS.md`, `CONSTRAINTS.md`, `docs/specs/` previos ni un comando E2E.

### Existing Patterns To Follow

- Dominio puro que devuelve `{ ok: true, ... } | { ok: false, error }`; la orden traduce a `fallo(...)` (código 1).
- Los errores de forma de la línea de órdenes usan `falloDeUso` (añaden el uso); los de reglas, `fallo`.
- `leerArgumentos` ya rechaza opciones repetidas o sin valor: solo hay que añadir `porcentajes` y `partes` a las permitidas.
- Nombres: `normalizarNombre` + `buscarMiembro`; repetidos con el mensaje de `resolverParticipantes`.
- Partes devueltas en orden alfabético (`compararNombres`) y mostradas con `enumerar`.
- Tests de CLI con `toEqual` sobre `{ codigo, salida }` y sobre el JSON guardado.

### Current Gaps

- `Gasto` no tiene forma de guardar pesos; `almacen.ts` no valida `reparto`.
- El mensaje usa `repartirIgual` directamente; no hay una función que dé las partes de cualquier gasto.

## Technical Approach

1. **Dominio (`src/dominio/gasto.ts`)**
   - `type TipoDeReparto = "porcentajes" | "partes"`; `interface Reparto { tipo: TipoDeReparto; pesos: number[] }` con `pesos[i]` para `participantes[i]`. `Gasto` gana `reparto?: Reparto` (ausente = a partes iguales).
   - `repartirPorPesos(importeCentimos, participantes, pesos): Parte[]` según R15, en orden alfabético. Reescribir `repartirIgual` como `repartirPorPesos` con pesos 1 (mismos resultados; sus tests deben pasar sin cambios).
   - `partesDelGasto(gasto: Gasto): Parte[]` — elige según `gasto.reparto`.
   - `DatosDelGasto` gana `reparto?: { tipo: TipoDeReparto; pesos: readonly { nombre: string; valor: string }[] }`. Si vienen `participantes` y `reparto`, error con el mensaje de exclusión (defensa; la orden ya lo comprueba).
   - En `anotarGasto`: resolver los nombres con la misma lógica que `resolverParticipantes` (extraer una función común); validar cada valor con `/^\d+$/` tras `trim()`, `> 0`, `Number.isSafeInteger`, y en porcentajes `<= 100` y suma 100. Validar en el orden de la lista: primero nombre, luego valor de cada elemento; la suma al final. Guardar `participantes` en el orden escrito y `reparto: { tipo, pesos }`. Sin reparto desigual, no añadir la clave `reparto`.
   - Exportar también `problemaDelReparto(reparto: unknown, numeroDeParticipantes): boolean` o similar para que el almacén reutilice R14 sin duplicarla (el almacén ya importa tipos de `gasto.ts`; ARCHITECTURE dice que del dominio solo usa `claveDeNombre`: si se reutiliza la validación, actualizar esa frase en `ARCHITECTURE.md`).
2. **Orden (`src/ordenes/gasto-anotar.ts`)**
   - Permitir `porcentajes` y `partes`. Si hay más de una de `participantes`/`porcentajes`/`partes`, `falloDeUso` con el mensaje de exclusión (antes de leer el grupo).
   - Partir el valor por `,`; cada trozo por el **último** `=`; nombre o valor vacíos tras `trim()` → `falloDeUso` con el mensaje de forma. Pasar `{ tipo, pesos }` al dominio.
   - Mensaje: sustituir `repartirIgual(...)` por `partesDelGasto(gasto)`.
   - `USO_GASTO_ANOTAR`: `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`.
3. **CLI (`src/cli.ts`)**: descripción de la fila `gasto anotar` → `anota un gasto, a partes iguales, por porcentajes o por partes`.
4. **Almacén (`src/almacen.ts`)**: en `problemaDelGasto`, si `reparto` está presente, validar tipo, longitud de `pesos` igual a `participantes`, enteros seguros > 0 y, en porcentajes, 1..100 con suma 100; si no, `el reparto del gasto <id> no es válido`. Ausente sigue siendo válido.

## Expected File Changes

- `src/dominio/gasto.ts` — modify; tipos, `repartirPorPesos`, `partesDelGasto`, validación de R14.
- `src/ordenes/gasto-anotar.ts` — modify; opciones nuevas, exclusión, troceado `Nombre=número`, mensaje.
- `src/almacen.ts` — modify; validar `reparto`.
- `src/cli.ts` — modify; descripción en la ayuda.
- `tests/gasto.test.ts` — modify; tests de `repartirPorPesos`, `partesDelGasto` y `anotarGasto` con reparto.
- `tests/gasto-anotar.test.ts` — modify; escenarios 1-8 por `ejecutar`.
- `tests/cli.test.ts` — modify solo si comprueba el texto de la ayuda.
- `docs/domain-model.md`, `CONTEXT.md`, `ARCHITECTURE.md` — modify (ver abajo).

## Visual Design Impact

- UI involved: no (solo texto de la CLI, cuyo formato se reutiliza). `DESIGN.md` no aplica.

## Durable Documentation Impact

- `docs/domain-model.md`: update — añadir R14 y R15; en la regla 4 decir "salvo que se reparta por porcentajes o partes (reglas 14 y 15)"; en "Gasto" mencionar el reparto; añadir el escenario 2 y el 3 a Important Scenarios / Edge Cases.
- `CONTEXT.md`: update — añadir `Reparto` (a partes iguales, por porcentajes o por partes) y `Peso`, con nota de que no se confunde con `Parte`.
- `ARCHITECTURE.md`: update — en Datos, el gasto puede llevar `reparto` (`tipo`, `pesos`) y las partes se recalculan con `partesDelGasto`; ajustar la frase sobre qué usa el almacén del dominio si cambia.
- `AGENTS.md`: not needed — no cambia el flujo de trabajo.
- `CONSTRAINTS.md`: not needed — las reglas nuevas viven en `docs/domain-model.md`.
- `README.md`: not needed.

## Implementation Plan

1. Dominio: `repartirPorPesos` + tests (R15), luego `repartirIgual` sobre ella con los tests actuales en verde.
2. Dominio: `Reparto`, `partesDelGasto`, validación R14 en `anotarGasto` + tests.
3. Almacén: validación de `reparto` + test de fichero roto por `ejecutar`.
4. Orden y CLI: opciones, exclusión, troceado, mensaje, uso y ayuda + escenarios de CLI.
5. Documentos duraderos.
6. `pnpm typecheck` y `pnpm test`; prueba a mano con `CUENTAS_DIR` temporal.

## Implementation Tasks

- [ ] Añadir `repartirPorPesos` (BigInt en el producto, mayor resto, empate alfabético) y tests: ejemplos de los escenarios 2-4, suma = importe en un barrido de importes y pesos, pesos iguales ≡ `repartirIgual`, importe grande (p. ej. `Number.MAX_SAFE_INTEGER` céntimos con pesos 3 y 7) sin pérdida.
- [ ] Reimplementar `repartirIgual` con `repartirPorPesos`.
- [ ] Añadir `Reparto`, `Gasto.reparto?`, `partesDelGasto` y `DatosDelGasto.reparto`.
- [ ] Extraer la resolución de nombres común y validar pesos/porcentajes con los mensajes del escenario 6.
- [ ] Validar `reparto` en `src/almacen.ts`.
- [ ] Opciones `--porcentajes`/`--partes`, exclusión y troceado por último `=` en `gasto-anotar.ts`; mensaje con `partesDelGasto`; nuevo `USO_GASTO_ANOTAR`.
- [ ] Descripción de la ayuda en `src/cli.ts`.
- [ ] Tests de CLI de los escenarios 1-8, comprobando también que el fichero no cambia en los errores.
- [ ] Actualizar `docs/domain-model.md`, `CONTEXT.md`, `ARCHITECTURE.md`.

## Verification Plan

- `pnpm typecheck` — sin errores.
- `pnpm test` — todos en verde, incluidos los tests existentes de reparto igual sin modificar sus expectativas.
- Manual (con `CUENTAS_DIR=$(mktemp -d)`): `pnpm cuentas ayuda` muestra el uso nuevo; reproducir escenarios 1, 2 y 6 (fila de exclusión) y revisar el JSON.
- E2E: no hay comando persistente de E2E; la CLI se prueba por `ejecutar`, que es la convención del repo (`AGENTS.md`), así que basta con los tests de `tests/gasto-anotar.test.ts`.
- Code quality (de `AGENTS.md`): `pnpm typecheck` y `pnpm test`. No hay lint ni formato definidos.

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test` (número de tests).
- Nombres de los tests nuevos por escenario.
- Salida de la prueba manual del escenario 1 y el JSON guardado.

## Validator Checklist

- [ ] Escenarios 1-8 cubiertos por tests a través de `ejecutar` y en verde.
- [ ] Las partes suman el importe y se calculan sin decimales (BigInt/enteros), con mayor resto y empate alfabético.
- [ ] Los gastos a partes iguales y los ficheros antiguos no cambian de formato ni de mensaje.
- [ ] Ninguna regla de dominio en `src/ordenes/` aparte del troceado `Nombre=número`; el dominio no importa Node.
- [ ] El código y los docs usan "peso" para el número de cada miembro y "parte" solo para importes.
- [ ] `docs/domain-model.md`, `CONTEXT.md` y `ARCHITECTURE.md` actualizados.
- [ ] Sin saldos, liquidación ni otras features añadidas.
- [ ] `pnpm typecheck` y `pnpm test` pasan; `feature_list.json` actualizado según el flujo del repo (no hay `PROGRESS.md`).
