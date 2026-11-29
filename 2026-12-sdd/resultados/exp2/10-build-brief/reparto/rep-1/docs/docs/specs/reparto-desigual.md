# Feature Implementation Spec: Repartir un gasto por partes o porcentajes

## Source Feature

- `id`: reparto-desigual
- `area`: dominio de gastos + orden `gasto anotar` + almacén
- `depends_on`: [] (la orden `gasto anotar` ya existe en el código)
- `status`: not_started
- `source`: `feature_list.json`

## Goal

`gasto anotar` permite repartir un gasto de forma desigual. Con `--porcentajes Ana=50,Bea=30,Carlos=20` el reparto va por porcentajes, y con `--partes Ana=2,Bea=1` va por pesos. Los participantes son exactamente los de la lista. Las partes se calculan en céntimos enteros con la regla de mayores restos y suman siempre el importe. El gasto guarda su forma de reparto, y los ficheros anteriores se siguen leyendo como gastos a partes iguales. La confirmación es la misma que hoy.

Fuente de verdad: reglas 14–17 de `docs/domain-model.md`, términos `Forma de reparto`, `Porcentaje` y `Peso` de `CONTEXT.md`, y `docs/build-brief.md`.

## Non-Goals

- Porcentajes o pesos con decimales, o iguales a 0.
- Repartir por importes fijos (`Ana=5,00`).
- Combinar `--participantes` con `--porcentajes`/`--partes`, o los dos entre sí.
- Editar gastos, listar gastos o mostrar la forma de reparto en la confirmación.
- Cambiar saldos o liquidación: esas órdenes todavía no existen.

## Job Story

Cuando un miembro anota un gasto en el que no a todos les toca lo mismo,
quiero indicar porcentajes o pesos por participante,
para que cada parte quede bien calculada sin hacer la cuenta a mano.

## Users And Permissions

- Cualquier persona que use la CLI: puede anotar gastos en cualquier grupo de la carpeta de datos. No hay cuentas ni permisos (sin cambios).

## Acceptance Scenarios

Grupo de partida: `grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos`. Las órdenes que siguen omiten el prefijo `gasto anotar "Piso Lavapiés"`.

### Scenario 1: porcentajes exactos
When `"Cena" --importe 100,00 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20`
Then código 0 y salida `Gasto 1 anotado en "Piso Lavapiés": "Cena", 100,00 €, pagado por Ana. Partes: Ana 50,00 €, Bea 30,00 € y Carlos 20,00 €.`
And en el fichero, el gasto tiene `participantes: ["Ana","Bea","Carlos"]` y `reparto: { "forma": "porcentajes", "pesos": [50,30,20] }`.

### Scenario 2: pesos con céntimo sobrante por mayor resto
When `"Pan" --importe 1,00 --pagador Ana --partes Ana=1,Bea=2`
Then salida `... "Pan", 1,00 €, pagado por Ana. Partes: Ana 0,33 € y Bea 0,67 €.`
And el gasto guarda `participantes: ["Ana","Bea"]` y `reparto: { "forma": "pesos", "pesos": [1,2] }`. Carlos no participa.

### Scenario 3: empate de restos, desempate alfabético
When `"Café" --importe 0,10 --pagador Bea --partes Carlos=1,Bea=1,Ana=1`
Then `Partes: Ana 0,04 €, Bea 0,03 € y Carlos 0,03 €.` (igual que el reparto a partes iguales, regla 17)
And se guarda el orden escrito: `participantes: ["Carlos","Bea","Ana"]`, `pesos: [1,1,1]`.

### Scenario 4: nombres resueltos como los del grupo y pagador fuera de la lista
When `"Taxi" --importe 9,00 --pagador ana --partes " bea =2, CARLOS=1"`
Then `pagado por Ana. Partes: Bea 6,00 € y Carlos 3,00 €.` Se guardan `["Bea","Carlos"]`. Se admiten espacios alrededor del nombre y del número.

### Scenario 5: un solo participante
`--porcentajes Bea=100` o `--partes Bea=7` → toda la parte es de Bea.

### Scenario 6: porcentajes que no suman 100
When `--porcentajes Ana=50,Bea=40`
Then código 1 y salida exacta `Los porcentajes suman 90 % y tienen que sumar 100 %.` No se escribe nada.

### Scenario 7: entradas mal formadas
When la lista contiene `Ana`, `Ana=`, `=2`, `Ana=dos`, `Ana=0`, `Ana=-1`, `Ana=2.5` o un número que no es entero seguro (`Ana=99999999999999999999`)
Then código 1 y `"<entrada recortada>" no es válido: escribe Nombre=número entero mayor que 0.`
And `--porcentajes Ana=33,5,Bea=66` falla en la entrada `5`: `"5" no es válido: …`. Es la consecuencia aceptada de separar por comas.
And una lista con una entrada vacía (`Ana=50,,Bea=50`) falla con `"" no es válido: …`.

### Scenario 8: nombres que no valen
- No es miembro: `"Dani" no es miembro del grupo "Piso Lavapiés".`
- Repetido (aunque cambien las mayúsculas o las tildes): `Ana aparece más de una vez entre los participantes.`

### Scenario 9: dos formas de reparto
When se usan dos (o tres) de `--participantes`, `--porcentajes` y `--partes`
Then código 1 y `Usa solo una de --participantes, --porcentajes o --partes.` seguido de `\nUso: pnpm cuentas <USO_GASTO_ANOTAR>`. No se lee ni se escribe el grupo.

### Scenario 10: compatibilidad de ficheros
- Un gasto guardado sin `reparto` se lee como gasto a partes iguales.
- Anotar a partes iguales sigue sin escribir `reparto` (los tests actuales siguen pasando sin cambios).
- `leerGrupo` devuelve `ilegible` con `el reparto del gasto <id> no es válido` cuando `reparto` no es un objeto, `forma` no es `"porcentajes"` ni `"pesos"`, `pesos` no tiene la misma longitud que `participantes`, algún peso no es entero seguro > 0 o los porcentajes no suman 100.

### Orden de validación
Concepto → importe → pagador → reparto. En la lista se comprueban, entrada a entrada y en orden, el formato, que el nombre sea miembro y que no esté repetido. La suma de porcentajes se comprueba al final. La exclusión del Scenario 9 se comprueba en la orden, antes de leer el grupo, junto con los demás errores de uso.

## Repository Research

### Files Inspected

- `AGENTS.md`, `ARCHITECTURE.md`, `CONTEXT.md`, `docs/domain-model.md`, `docs/build-brief.md`, `docs/risks-and-open-questions.md` — reglas, capas y decisiones.
- `src/dominio/gasto.ts` — `Gasto`, `Parte`, `DatosDelGasto`, `repartirIgual`, `compararNombres`, `anotarGasto`, `resolverParticipantes`, `buscarMiembro`.
- `src/ordenes/gasto-anotar.ts` — `USO_GASTO_ANOTAR`, `leerArgumentos`, `falloDeUso`, mensaje de confirmación.
- `src/almacen.ts` — `leerGrupo`, `validarGrupo`, `problemaDelGasto`, `guardarGrupo`.
- `src/cli.ts` — tabla `ORDENES` (descripción de la ayuda).
- `src/argumentos.ts`, `src/ordenes/texto.ts` (`enumerar`), `src/dominio/dinero.ts` (`formatearImporte`).
- `tests/gasto.test.ts`, `tests/gasto-anotar.test.ts` — estilo: escenarios numerados, `ejecutar` con `CUENTAS_DIR` temporal, `toEqual` sobre salida y fichero.
- No existen `PROGRESS.md` ni `docs/specs/` antes de esta spec. `pnpm test`: 114 tests en verde al planificar.

### Existing Patterns To Follow

- El dominio devuelve `{ ok: true, ... } | { ok: false; error }` con el mensaje en español, sin excepciones.
- Los nombres se resuelven con `buscarMiembro` y se guardan como están en el grupo.
- Los errores de uso en la orden van con `falloDeUso` (añade la línea `Uso:`). Los de dominio, con `fallo` a secas.
- Los comentarios de cabecera citan las reglas que implementa cada módulo.

### Current Gaps

- `Gasto` no tiene forma de reparto, y las partes solo se pueden calcular a partes iguales.

## Technical Approach

**Dominio (`src/dominio/gasto.ts`)**

- Tipos nuevos:
  `type FormaDesigual = "porcentajes" | "pesos";`
  `interface Reparto { forma: FormaDesigual; pesos: number[] }` (paralelo a `participantes`, mismo orden).
  `Gasto` gana `reparto?: Reparto`; si falta, el gasto es a partes iguales.
- `repartirPorPesos(importeCentimos, participantes, pesos): Parte[]` (regla 15):
  1. Se ordenan los pares (miembro, peso) con `compararNombres`.
  2. `exacto_i = importe × peso_i / suma`, calculado con `BigInt` para no perder precisión (el importe puede llegar a `MAX_SAFE_INTEGER`). Base = cociente entero, resto = `importe × peso_i mod suma`.
  3. Los sobrantes (`importe − Σ base`) se dan de uno en uno por resto descendente. Si hay empate, gana el orden alfabético (ordenación estable sobre la lista ya ordenada).
  4. Devuelve las partes en orden alfabético, con `centimos` de tipo `number`.
- `repartirIgual(importe, participantes)` pasa a ser `repartirPorPesos(importe, participantes, participantes.map(() => 1))`. Mantiene su firma.
- `partesDelGasto(gasto): Parte[]` usa `repartirPorPesos` si hay `reparto` y `repartirIgual` si no. Es la única forma de obtener las partes de un gasto.
- `DatosDelGasto` gana `reparto?: { forma: FormaDesigual; entradas: readonly string[] }` (las entradas sin parsear, como `"Ana=50"`). En la orden, `participantes` y `reparto` nunca llegan juntos. Si llegan juntos al dominio, `anotarGasto` devuelve el mensaje del Scenario 9 sin la línea `Uso:` (regla 16).
- `resolverReparto(grupo, forma, entradas)` es privada. Parsea cada entrada con `/^([^=]*)=([^=]*)$/`, recorta el nombre y el número, exige `/^\d+$/`, un entero seguro y > 0, y nombre no vacío. Después resuelve el miembro y comprueba los repetidos, con los mensajes existentes, y por último la suma de porcentajes. Devuelve `{ participantes, reparto }`.

**Orden (`src/ordenes/gasto-anotar.ts`)**

- Admite las opciones `porcentajes` y `partes`. Si hay más de una de las tres, `falloDeUso("Usa solo una de --participantes, --porcentajes o --partes.")`.
- `--partes` → `forma: "pesos"`. Las entradas salen de `split(",")`, sin más tratamiento.
- La confirmación usa `partesDelGasto(gasto)`, con el mismo formato que hoy.
- `USO_GASTO_ANOTAR = 'gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]'`.
- En la cabecera, cambiar "repartido a partes iguales" por "a partes iguales, por porcentajes o por partes".

**CLI (`src/cli.ts`)**: la descripción pasa a `anota un gasto a partes iguales, por porcentajes o por partes`.

**Almacén (`src/almacen.ts`)**: `problemaDelGasto` valida `reparto` si está presente (Scenario 10). `guardarGrupo` no cambia: `JSON.stringify` escribe `reparto` solo si existe. Al construir el gasto en el dominio, no poner `reparto: undefined` en los gastos a partes iguales.

## Expected File Changes

- `src/dominio/gasto.ts` — modificar; tipos, `repartirPorPesos`, `partesDelGasto`, `resolverReparto`, `anotarGasto`.
- `src/ordenes/gasto-anotar.ts` — modificar; opciones, exclusión, uso y confirmación.
- `src/cli.ts` — modificar; descripción en la ayuda.
- `src/almacen.ts` — modificar; validación de `reparto`.
- `tests/gasto.test.ts` — modificar; tests de `repartirPorPesos`, `partesDelGasto` y `anotarGasto` con reparto.
- `tests/gasto-anotar.test.ts` — modificar; Scenarios 1–10 a través de `ejecutar`.
- `tests/gasto-anotar.test.ts` — además, casos de `reparto` inválido o ausente en el fichero, a través de `ejecutar` (ahí ya se prueban los ficheros ilegibles; no hay `tests/almacen.test.ts`).

## Visual Design Impact

- UI involved: no (CLI de texto). Design source: not applicable. New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: update — en "Datos", añadir el campo opcional `reparto` (`forma` y `pesos` paralelos a `participantes`) y decir que las partes se recalculan con `partesDelGasto`, no con `repartirIgual`.
- `CONSTRAINTS.md`: not needed — no existe y no surge ninguna regla nueva fuera del dominio.
- `AGENTS.md`: not needed — no cambia el flujo de trabajo.
- `docs/build-brief.md`: update — el punto 4 de "MVP Slice" ponía como ejemplo `pesos` como objeto por nombre. Esta spec lo sustituye por una lista paralela a `participantes`: evita claves como `__proto__` y no repite nombres.
- `docs/risks-and-open-questions.md`: update — ya están resueltos `Ana=33,5` (Scenario 7), el desbordamiento (`BigInt`) y el orden guardado (Scenario 3). Quitarlos de la lista.
- `README.md`: not needed — no documenta `gasto anotar`; la ayuda sale de `src/cli.ts`.

## Implementation Plan

1. Dominio: `repartirPorPesos` y `repartirIgual` en función de ella, con tests de la regla 15 y de equivalencia (regla 17).
2. Dominio: tipos `Reparto`, `partesDelGasto` y `resolverReparto` dentro de `anotarGasto`, con tests de las reglas 14 y 16.
3. Almacén: validación de `reparto` y compatibilidad sin ese campo.
4. Orden y CLI: opciones, exclusión, uso, descripción y confirmación con `partesDelGasto`.
5. Tests de CLI para los Scenarios 1–10. Actualizar los documentos.

## Implementation Tasks

- [ ] Añadir `FormaDesigual`, `Reparto` y `reparto?` en `Gasto`.
- [ ] Implementar `repartirPorPesos` con `BigInt` y mayores restos; reescribir `repartirIgual` sobre ella.
- [ ] Implementar `partesDelGasto`.
- [ ] Implementar `resolverReparto` y conectarlo en `anotarGasto` (más la defensa de la regla 16).
- [ ] Validar `reparto` en `problemaDelGasto`.
- [ ] Opciones `porcentajes`/`partes`, exclusión con `falloDeUso`, `USO_GASTO_ANOTAR` y confirmación.
- [ ] Descripción en `src/cli.ts`.
- [ ] Tests de dominio, almacén y CLI según los escenarios.
- [ ] Actualizar `ARCHITECTURE.md`, `docs/build-brief.md`, y `docs/risks-and-open-questions.md`.

## Verification Plan

- `pnpm typecheck` — sin errores.
- `pnpm test` — todo en verde, incluidos los 114 tests previos sin modificar sus expectativas.
- Prueba a mano con una carpeta temporal:
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso" "Pan" --importe 1,00 --pagador Ana --partes Ana=1,Bea=2
  pnpm cuentas gasto anotar "Piso" "Cena" --importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=40
  pnpm cuentas ayuda
  ```
  Resultado esperado: `Partes: Ana 0,33 € y Bea 0,67 €.`, después el error de suma con código 1, y la ayuda con la descripción nueva.
- E2E: el repo no tiene una orden E2E aparte. Los tests de `ejecutar` son la cobertura de extremo a extremo que fija `AGENTS.md`.

Code quality: `pnpm typecheck` y `pnpm test`. Lint y formato: none for now (no configurados, según `docs/build-brief.md`).

## Evidence To Capture

- Salida final de `pnpm typecheck` y `pnpm test` (número de tests).
- Salida de la prueba a mano anterior.
- Nombres de los tests que cubren cada escenario.

## Validator Checklist

- [ ] Implementation stays within this feature's scope (sin listados, edición ni importes fijos).
- [ ] Los Scenarios 1–10 pasan con los mensajes exactos.
- [ ] Las partes suman el importe en todos los tests (regla 5). Con pesos iguales coinciden con `repartirIgual` (regla 17).
- [ ] El dominio sigue sin importar módulos de Node. La orden no contiene reglas de reparto.
- [ ] Los ficheros sin `reparto` se leen. Los gastos a partes iguales no escriben `reparto`.
- [ ] `ARCHITECTURE.md` y los documentos de la sección Durable Documentation Impact están actualizados.
- [ ] Verification evidence is present. `feature_list.json` actualizado. `PROGRESS.md` no existe en el repo; no crearlo salvo que se pida.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] No unrelated product behavior or extra feature work was added.
