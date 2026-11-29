# Feature Implementation Spec: Céntimos sobrantes al pagador

## Source Feature

- `id`: sobrantes-al-pagador
- `area`: dominio / reparto de gastos (regla 4 de `docs/domain-model.md`)
- `depends_on`: []
- `status`: not_started (al planificar)
- `source`: `feature_list.json`

## Goal

Cambiar el reparto a partes iguales de un gasto para que el primer **céntimo sobrante** vaya al **pagador**, que es quien ha adelantado el dinero, y no al primer participante por orden alfabético. Si sobra más de un céntimo, el pagador se lleva uno solo y los demás se reparten de uno en uno, por orden alfabético, entre el resto de participantes. Nadie recibe más de un céntimo de más.

Ahora mismo, una cena de 10,00 € que paga Carlos entre Ana, Bea y Carlos da 3,34 € a Ana. Con esta feature da 3,34 € a Carlos (el pagador) y 3,33 € a Ana y a Bea.

## Decisiones de interpretación (confirmadas por el usuario)

La feature solo dice "los céntimos que sobran tienen que ir al pagador". El usuario ha fijado cómo:

1. **El pagador se lleva un céntimo sobrante como mucho.** Si sobra más de uno, el primero es para el pagador y el resto va de uno en uno, por orden alfabético (reglas 4 y 13), a los demás participantes, sin contar al pagador. Nadie recibe más de un céntimo de más. Con 10,02 € entre cuatro participantes (sobran 2 céntimos), el pagador se lleva 2,51 €, el primero por orden alfabético del resto también 2,51 € y los otros dos 2,50 €.
2. **El pagador no participa**: entonces no tiene parte. Los sobrantes se siguen repartiendo como hasta ahora: de uno en uno entre los participantes, por orden alfabético (reglas 4 y 13).
3. **Las partes se recalculan y no se guardan** (`ARCHITECTURE.md`). Los gastos que ya están anotados cambiarán sus partes cuando se recalculen. Lo acepto: todavía no hay saldos ni liquidación que dependan de las partes antiguas, y la regla nueva es la fuente de verdad. No hace falta migrar datos.
4. El orden de las partes en la salida sigue siendo alfabético. Solo cambia quién recibe los céntimos.

## Non-Goals

- Repartos que no sean a partes iguales (por porcentajes o importes fijos).
- Saldos, pagos y liquidación (aún no existen).
- Cambiar el formato del fichero JSON o guardar las partes.
- Cambiar los mensajes de la CLI aparte de los importes que ya muestran las partes.
- Añadir una opción para elegir la regla de sobrantes.

## Job Story

Cuando anoto un gasto que he pagado yo y el importe no se divide exacto,
quiero que el primer céntimo que sobra caiga en mi parte,
para que el redondeo empiece por quien adelantó el dinero y nadie pague más de un céntimo de más.

## Users And Permissions

- Cualquier persona que use la CLI: no hay cuentas ni permisos. Los Miembros son nombres dentro del Grupo.

## Acceptance Scenarios

### Scenario 1: el pagador participa y se lleva el céntimo sobrante

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos
When se ejecuta `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Carlos`
Then la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.` y el código es 0

### Scenario 2: varios sobrantes, uno para el pagador y el resto por orden alfabético

Given el grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani
When se anota "Peaje" de 10,02 € que paga Dani entre todos
Then la salida es `Gasto 1 anotado en "Viaje a Oporto": "Peaje", 10,02 €, pagado por Dani. Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`

Y, como caso unitario con tres sobrantes: `repartirIgual(1003, ["Ana", "Bea", "Carlos", "Dani"], "Carlos")` da Ana 251, Bea 251, Carlos 251 y Dani 250 (Carlos se lleva uno y Ana y Bea, los dos siguientes).

### Scenario 3: el pagador se resuelve sin mayúsculas ni tildes

Given el grupo con Ana, Bea y Carlos
When se llama a `repartirIgual(1000, ["Carlos", "Bea", "Ana"], "Carlos")` con el nombre tal como está guardado (lo resuelve `anotarGasto`), o se anota por CLI con `--pagador carlos`
Then Carlos tiene 334 céntimos y Ana y Bea 333

### Scenario 4: el pagador no participa, se mantiene el orden alfabético

Given el grupo con Ana, Bea y Carlos
When Ana paga 10,00 € entre Bea y Carlos y luego 10,01 € entre Bea y Carlos
Then el primero da 5,00 € a cada uno, y el segundo da `Bea 5,01 €` y `Carlos 5,00 €`

### Scenario 5: un solo participante o importe exacto

Given cualquier grupo
When el gasto tiene un solo participante, o el importe se divide exacto
Then las partes no cambian respecto a la regla anterior (el participante único se lleva todo; las partes exactas son iguales)

### Scenario 6: las partes siguen sumando el importe

Given cualquier importe entre 1 y 2000 céntimos, de 1 a 6 participantes y con un pagador dentro o fuera de ellos
When se reparte
Then las partes suman exactamente el importe (regla 5), ninguna parte supera la base en más de un céntimo y, si el pagador participa y sobra algún céntimo, su parte es base + 1

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `ARCHITECTURE.md`, `README.md`, `package.json`, `feature_list.json`.
- `docs/domain-model.md`: las reglas 4, 5 y 13 y los casos límite "Importe que no se divide exacto" y el escenario de la cena de Ana definen la regla actual.
- `src/dominio/gasto.ts`: `repartirIgual(importeCentimos, participantes)` aplica la regla actual. Ordena con `compararNombres` y da `+1` a los primeros `sobrantes`.
- `src/ordenes/gasto-anotar.ts`: es el único sitio que llama a `repartirIgual` (línea 65), para redactar las "Partes" del mensaje.
- `tests/gasto.test.ts`: tests unitarios de `repartirIgual` que dependen de la regla alfabética.
- `tests/gasto-anotar.test.ts`: los escenarios 1 y 2 comprueban las partes por la CLI.
- `src/cli.ts`: la descripción de la orden ("anota un gasto repartido a partes iguales") sigue siendo válida.
- No existen `PROGRESS.md`, `CONSTRAINTS.md`, `DESIGN.md`, `docs/adr/` ni otras specs.

### Existing Patterns To Follow

- Las reglas de dominio van en funciones puras dentro de `src/dominio/`, con un comentario que cita la regla.
- Se calcula en céntimos enteros (`Math.floor` y `%`), nunca con decimales.
- Los nombres se comparan con `claveDeNombre`. `anotarGasto` ya guarda en `gasto.pagador` el nombre tal como está en el grupo, así que el pagador se puede comparar con los participantes por clave.
- La CLI se prueba con `ejecutar` y una carpeta temporal en `CUENTAS_DIR`.

### Current Gaps

- No hay `PROGRESS.md` donde registrar la evidencia. Va en `feature_list.json`; ver "Evidence To Capture".
- No hay E2E aparte: las pruebas por `ejecutar` en `tests/gasto-anotar.test.ts` son la cobertura de extremo a extremo.

## Technical Approach

Ampliar `repartirIgual` con el pagador como tercer parámetro obligatorio:

```ts
export function repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]
```

1. Ordenar los participantes con `compararNombres`, igual que ahora.
2. `base = Math.floor(importe / n)`, `sobrantes = importe % n`.
3. Si hay un participante con `claveDeNombre(p) === claveDeNombre(pagador)` y `sobrantes > 0`, su parte es `base + 1`, y los `sobrantes - 1` céntimos que quedan van de uno en uno (`+1`) a los primeros participantes por orden alfabético, sin contar al pagador.
4. Si el pagador no participa, se mantiene el comportamiento actual: `+1` a los primeros `sobrantes` por orden alfabético.
5. Las partes se devuelven siempre en orden alfabético, con el pagador en su sitio, no al principio.

El parámetro es obligatorio para que el compilador señale todas las llamadas. `gasto-anotar.ts` pasa `gasto.pagador`. No se toca el almacén ni el formato de los datos.

## Expected File Changes

- `src/dominio/gasto.ts`: modificar `repartirIgual` y su comentario (citar las reglas 4 y 13 nuevas).
- `src/ordenes/gasto-anotar.ts`: modificar la llamada para pasar `gasto.pagador`.
- `tests/gasto.test.ts`: actualizar los tests alfabéticos y añadir casos con el pagador dentro y fuera, y la propiedad de la suma con pagador.
- `tests/gasto-anotar.test.ts`: actualizar los escenarios 1 y 2 (nombres y salidas esperadas) y añadir el caso del pagador que no participa con importe no exacto.
- `docs/domain-model.md`: actualizar la regla 4, la 13 si hace falta, el escenario de la cena y el caso límite "nadie recibe más de un céntimo de más".

## Visual Design Impact

- UI involved: no (solo cambian los importes del mensaje de texto existente).
- Design source: not applicable.
- New design artifact required: no.

## Durable Documentation Impact

- `docs/domain-model.md`: update. Es la fuente de verdad de la regla 4. Texto propuesto para la regla 4: "Un gasto se reparte a partes iguales entre sus participantes. Si sobran céntimos, el primero es para el pagador, que es quien adelantó el dinero, y los demás se reparten de uno en uno entre el resto de participantes por orden alfabético. Si el pagador no participa, todos se reparten así entre los participantes. Ejemplo: 10,02 € que paga Dani entre Ángel, Bea, Carlos y Dani son 2,51 € para Dani y para Ángel, y 2,50 € para Bea y para Carlos." El escenario de la cena ya la paga Ana, así que sus cifras siguen siendo correctas (3,34 € para Ana). Texto propuesto para el caso límite: "Importe que no se divide exacto: siempre sobran menos céntimos que participantes, y cada participante recibe como mucho uno, así que nadie paga más de un céntimo de más. Si el pagador participa, uno de esos céntimos es suyo."
- `CONTEXT.md`: update mínimo y opcional. La definición de "Céntimos sobrantes" sigue siendo válida; se puede añadir "van al pagador".
- `ARCHITECTURE.md`: not needed. No cambian las capas ni los datos; las partes siguen sin guardarse.
- `CONSTRAINTS.md`: not needed. No introduce una regla nueva para agentes.
- `AGENTS.md`: not needed. No cambia el flujo de trabajo.

## Implementation Plan

1. Actualizar la regla 4 y el caso límite en `docs/domain-model.md`.
2. Escribir antes los tests unitarios nuevos y actualizados de `repartirIgual`.
3. Cambiar `repartirIgual` y la llamada en `gasto-anotar.ts`.
4. Actualizar y ampliar los escenarios de CLI en `tests/gasto-anotar.test.ts`.
5. Ejecutar `pnpm typecheck` y `pnpm test`, y hacer una prueba a mano con `CUENTAS_DIR` temporal.

## Implementation Tasks

- [ ] Reescribir la regla 4 y el caso límite de los céntimos en `docs/domain-model.md`.
- [ ] Añadir el parámetro `pagador` a `repartirIgual`: un céntimo para el pagador y el resto por orden alfabético entre los demás. Sin el pagador entre los participantes, todos por orden alfabético.
- [ ] Pasar `gasto.pagador` desde `src/ordenes/gasto-anotar.ts`.
- [ ] `tests/gasto.test.ts`: 10,00 € que paga Carlos (Carlos 334), 10,02 € entre cuatro que paga Dani (Dani 251, Ángel 251), 10,03 € entre cuatro que paga Carlos (Ana, Bea y Carlos 251; Dani 250), el pagador no participa (alfabético), el pagador escrito con otras mayúsculas o tildes, un solo participante. También la propiedad, con el pagador dentro y fuera: las partes suman el importe, la diferencia entre la mayor y la menor es como mucho 1, y el pagador tiene base + 1 cuando sobra algo.
- [ ] `tests/gasto-anotar.test.ts`: renombrar y actualizar los escenarios 1 y 2 con las salidas de esta spec y añadir el de 10,01 € que paga Ana entre Bea y Carlos.
- [ ] Ejecutar las verificaciones y registrar la evidencia.

## Verification Plan

- `pnpm typecheck`: sin errores. Confirma que no queda ninguna llamada a `repartirIgual` sin pagador.
- `pnpm test`: todo en verde, con los escenarios 1 a 6 de esta spec cubiertos.
- Prueba a mano:
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Carlos
  # → Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.
  ```
- E2E: no hay un comando E2E aparte. Los tests a través de `ejecutar` cubren el flujo de la CLI, como manda `AGENTS.md`.

Code quality commands (de `AGENTS.md`): `pnpm typecheck` y `pnpm test`. No hay lint ni comprobación de formato.

## Evidence To Capture

- La salida de `pnpm typecheck` y `pnpm test` (número de tests en verde).
- La salida de la prueba a mano del escenario 1.
- Los nombres de los tests nuevos y actualizados. Como no existe `PROGRESS.md`, la evidencia va en `feature_list.json`, o se crea `PROGRESS.md` solo si el flujo del arnés lo pide.

## Validator Checklist

- [ ] `repartirIgual` da exactamente un céntimo sobrante al pagador cuando participa y sobra algo; el resto va por orden alfabético entre los demás, y si el pagador no participa, todo va por orden alfabético.
- [ ] Nadie recibe más de un céntimo de más (la diferencia entre la mayor y la menor parte es como mucho 1).
- [ ] Las partes siguen sumando el importe; todo en céntimos enteros.
- [ ] `docs/domain-model.md` refleja la regla nueva, sin contradicciones en los casos límite.
- [ ] Los escenarios 1 a 6 tienen un test y pasan.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] No cambia el formato de los datos ni hay cambios fuera del alcance.
- [ ] `feature_list.json` se actualizó con su estado y evidencia.
