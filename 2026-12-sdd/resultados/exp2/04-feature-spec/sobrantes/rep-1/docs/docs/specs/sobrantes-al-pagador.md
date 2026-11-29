# Feature Implementation Spec: Céntimos sobrantes al pagador

## Source Feature

- `id`: sobrantes-al-pagador
- `area`: dominio / reparto de gastos
- `depends_on`: [] (ninguna)
- `status`: not_started (al planificar)
- `source`: `feature_list.json`
- `user_visible_behavior`: "Cambia el reparto a partes iguales: los céntimos que sobran tienen que ir al pagador, que es quien ha adelantado el dinero."

## Goal

Cambiar la regla de los céntimos sobrantes (regla 4 de `docs/domain-model.md`). Hoy, si un importe no se divide exacto, los sobrantes van de uno en uno a los participantes por orden alfabético. Con esta feature, cuando el pagador es uno de los participantes, **el primer céntimo sobrante va a su parte** y los demás sobrantes, si los hay, van de uno en uno al resto de participantes por orden alfabético. Nadie recibe más de un céntimo de más. Las partes siguen sumando exactamente el importe (regla 5) y se calculan en céntimos enteros (regla 1).

El cambio se ve en la salida de `gasto anotar` (línea "Partes: ...") y en cualquier cálculo futuro que use `repartirIgual` (saldos, liquidación).

## Decisiones tomadas al planificar

Estas decisiones salen de leer el texto de la feature y el dominio. El implementador las aplica tal cual; si el dueño del producto no está de acuerdo, se cambia esta spec antes de implementar.

- **D1. Un céntimo sobrante para el pagador y el resto por orden alfabético.** Decisión del dueño del producto. Si sobra al menos un céntimo, la parte del pagador es `base + 1`. Los `sobrantes - 1` que quedan van de uno en uno a los demás participantes (sin el pagador), por orden alfabético sin mayúsculas ni tildes (regla 13). Como siempre sobran menos céntimos que participantes, nadie recibe más de un céntimo de más y el caso límite de `docs/domain-model.md` se mantiene igual.
- **D2. Si el pagador no participa, se mantiene la regla actual.** Sin parte del pagador no hay dónde poner los sobrantes sin convertirle en participante (lo que rompería el caso "El pagador no está entre los participantes: paga, pero no le toca parte"). En ese caso los sobrantes van de uno en uno a los participantes por orden alfabético, como hoy (reglas 4 y 13).
- **D3. El cambio es retroactivo.** Las partes no se guardan (`ARCHITECTURE.md`, sección Datos): se recalculan con `repartirIgual`. Los gastos ya anotados pasan a repartirse con la regla nueva. Hoy no hay ninguna orden que muestre gastos anteriores ni saldos, así que no hay efecto visible; no se migra nada ni se guarda versión de regla.

## Non-Goals

- No añadir órdenes nuevas (saldos, liquidación, listar o borrar gastos).
- No cambiar el formato del fichero del grupo ni guardar las partes.
- No cambiar el formato de la salida de `gasto anotar` (solo cambian los importes de las partes).
- No añadir opciones para elegir la regla de reparto ni repartos no iguales.
- No cambiar validaciones de `anotarGasto`, `parsearImporte` ni `almacen.ts`.

## Job Story

Cuando anoto un gasto que no se divide exacto entre los participantes,
quiero que quien pagó sea el primero en quedarse un céntimo sobrante en su parte,
para que el que adelantó el dinero absorba el redondeo antes que los demás, sin que nadie pague más de un céntimo de más.

## Users And Permissions

- Cualquier persona que use la CLI: no hay cuentas ni permisos. El pagador es un `Miembro` del grupo.

## Acceptance Scenarios

Grupo "Piso Lavapiés" con miembros Ana, Bea y Carlos, salvo que se diga otro.

### Scenario 1: el pagador participa y no es el primero alfabéticamente

Given el grupo "Piso Lavapiés"
When se ejecuta `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Carlos`
Then `codigo` es 0 y la salida es exactamente `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`
And el gasto guardado es igual que hoy: `{ id: 1, concepto: "Cena", importeCentimos: 1000, pagador: "Carlos", participantes: ["Ana", "Bea", "Carlos"] }`

### Scenario 2: varios céntimos sobrantes, uno al pagador y el resto por orden alfabético

Given el grupo "Viaje a Oporto" con miembros Bea, carlos, Ángel y Dani
When se ejecuta `gasto anotar "Viaje a Oporto" "Peaje" --importe 10,02 --pagador Dani`
Then la salida es `Gasto 1 anotado en "Viaje a Oporto": "Peaje", 10,02 €, pagado por Dani. Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`
And las partes suman 10,02 € (base 250, sobran 2: uno para Dani y otro para Ángel, primero alfabético entre los demás)

### Scenario 3: el pagador es el primero alfabéticamente (ejemplo del dominio)

Given el grupo "Piso Lavapiés"
When Ana anota "Cena" de 10,00 € entre todos
Then las partes son Ana 3,34 €, Bea 3,33 € y Carlos 3,33 € (mismo resultado que con la regla anterior)

### Scenario 4: el pagador no participa (D2)

Given el grupo "Piso Lavapiés"
When se ejecuta `gasto anotar "Piso Lavapiés" "Taxi" --importe 10,01 --pagador Ana --participantes Bea,Carlos`
Then las partes son Bea 5,01 € y Carlos 5,00 € (sobrante por orden alfabético) y Ana no tiene parte

### Scenario 5: importe exacto

Given el grupo "Piso Lavapiés"
When Bea anota 9,00 € entre todos
Then las tres partes son 3,00 € y nadie recibe céntimos de más

### Scenario 6: importe menor que el número de participantes

Given los participantes Ana, Bea y Carlos
When se reparte 1 céntimo pagado por Carlos
Then las partes son Ana 0, Bea 0 y Carlos 1
When se reparten 2 céntimos pagados por Carlos
Then las partes son Ana 1, Bea 0 y Carlos 1
When se reparten 2 céntimos pagados por Ana
Then las partes son Ana 1, Bea 1 y Carlos 0 (el segundo céntimo salta a Ana, que ya tiene el suyo, y va a Bea)

### Scenario 7: invariantes

Given cualquier importe entero > 0, de 1 a 6 participantes y un pagador que puede estar o no entre ellos
When se llama a `repartirIgual`
Then las partes suman el importe, salen en orden alfabético (sin mayúsculas ni tildes) y cada parte es `base` o `base + 1` (nadie recibe más de un céntimo de más)
And si el pagador participa y `importe % n > 0`, su parte es `base + 1`
And los `base + 1` que no son del pagador son los primeros por orden alfabético entre los participantes que no son el pagador; si el pagador no participa, los primeros por orden alfabético entre todos

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `ARCHITECTURE.md`, `README.md`, `package.json` — convenciones, glosario ("Céntimos sobrantes", "Parte", "Pagador"), capas, comandos.
- `docs/domain-model.md` — reglas 4, 5 y 13, caso límite "nadie recibe más de un céntimo de más", escenario de la cena.
- `feature_list.json` — única feature; no hay `PROGRESS.md` ni otros documentos de `docs/` (build-brief, ADR, DESIGN.md, etc. no existen).
- `src/dominio/gasto.ts` — `repartirIgual(importeCentimos, participantes)` y `compararNombres`; el comentario de cabecera y el de la función describen la regla actual.
- `src/ordenes/gasto-anotar.ts` — único llamador de `repartirIgual` (línea ~65), con `gasto.importeCentimos` y `gasto.participantes`; tiene `gasto.pagador` a mano.
- `src/almacen.ts` — valida y guarda gastos; no usa `repartirIgual` ni guarda partes.
- `src/cli.ts` — tabla de órdenes; la descripción "anota un gasto repartido a partes iguales" sigue siendo válida.
- `tests/gasto.test.ts`, `tests/gasto-anotar.test.ts`, `tests/cli.test.ts` — tests que fijan la regla actual.

### Existing Patterns To Follow

- Reglas de dominio en funciones puras en `src/dominio/`, sin importar Node ni otras capas.
- Tests de dominio llamando a la función; tests de CLI a través de `ejecutar` con `CUENTAS_DIR` en una carpeta temporal (`mkdtempSync`).
- Comentarios de cabecera que citan las reglas numeradas de `docs/domain-model.md`.
- Identificadores y mensajes en español; nombres resueltos a como están guardados en el grupo (`buscarMiembro`), así que el pagador de un `Gasto` coincide exactamente con uno de sus participantes si participa.

### Current Gaps

- No hay `PROGRESS.md`; no hay suite E2E aparte (la CLI se prueba con vitest vía `ejecutar`).
- No hay órdenes de saldos ni liquidación, así que D3 no tiene efecto visible hoy.

## Technical Approach

Cambiar la firma de `repartirIgual` a `repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]`. El parámetro es obligatorio para que ningún llamador futuro olvide la regla.

Algoritmo:

1. Ordenar participantes con `compararNombres` (igual que hoy).
2. `base = Math.floor(importe / n)`, `sobrantes = importe % n`.
3. Ver si el pagador participa (comparación por igualdad exacta de cadena: los nombres del gasto ya están resueltos a los del grupo; usar `claveDeNombre` si se quiere ser robusto, con el mismo resultado).
4. Si participa y `sobrantes > 0`, su parte es `base + 1` y quedan `sobrantes - 1` céntimos. Si no participa, quedan los `sobrantes`.
5. Repartir los céntimos que quedan de uno en uno a los demás participantes (los ordenados sin el pagador), por orden alfabético. Como `sobrantes < n`, nunca hacen falta más que los que hay y nadie recibe dos.
6. Devolver las partes de todos los participantes en orden alfabético, como hoy.

Sin el pagador entre los participantes, el resultado es exactamente el del código actual.

En `gasto-anotar.ts`, pasar `gasto.pagador` como tercer argumento. Nada más cambia en la orden.

## Expected File Changes

- `src/dominio/gasto.ts` — modify; nueva firma y regla de `repartirIgual`, comentarios actualizados.
- `src/ordenes/gasto-anotar.ts` — modify; pasar `gasto.pagador`.
- `tests/gasto.test.ts` — modify; casos de `repartirIgual` con pagador (escenarios 2–7) y nueva propiedad.
- `tests/gasto-anotar.test.ts` — modify; escenarios 1 y 2 con las salidas nuevas; añadir el escenario 4 (pagador que no participa con sobrante).
- `docs/domain-model.md` — modify; reglas 4 y 13, caso límite y ejemplo (ver abajo).
- `CONTEXT.md` — modify (opcional pero recomendado); en "Céntimos sobrantes" añadir "Si el pagador participa, el primero es para él y el resto van por orden alfabético".

## Visual Design Impact

- UI involved: no (solo cambian importes dentro de un mensaje de texto ya existente).
- Design source: not applicable.
- New design artifact required: no.

## Durable Documentation Impact

- `docs/domain-model.md`: update — es la fuente de verdad de la regla. Regla 4: "Un gasto se reparte a partes iguales entre sus participantes. Si sobran céntimos, el primero es para el pagador, si participa, y los demás se reparten de uno en uno entre el resto de participantes por orden alfabético." Cambiar el ejemplo por 10,02 € entre Ángel, Bea, carlos y Dani, pagados por Dani: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €. Regla 13: sigue, referida al reparto de los céntimos que no van al pagador. Caso límite "nadie recibe más de un céntimo de más": se mantiene sin cambios. Añadir que el cambio afecta a los gastos ya anotados porque las partes no se guardan.
- `CONTEXT.md`: update — definición de "Céntimos sobrantes" (ver arriba).
- `ARCHITECTURE.md`: not needed — no cambian capas, datos ni dependencias; sigue siendo cierto que las partes se recalculan con `repartirIgual`.
- `CONSTRAINTS.md`: not needed — no existe y la regla es de dominio, ya cubierta por `docs/domain-model.md`.
- `AGENTS.md`: not needed — no cambia el flujo de trabajo.

## Implementation Plan

1. Actualizar `docs/domain-model.md` y `CONTEXT.md` con la regla nueva (D1–D3).
2. Escribir primero los tests de dominio nuevos en `tests/gasto.test.ts` y verlos fallar.
3. Cambiar `repartirIgual` y su comentario en `src/dominio/gasto.ts` (y la cabecera si menciona la regla).
4. Pasar `gasto.pagador` en `src/ordenes/gasto-anotar.ts`.
5. Actualizar los tests de `tests/gasto-anotar.test.ts` y añadir el escenario del pagador que no participa.
6. Ejecutar `pnpm typecheck` y `pnpm test`; probar a mano con `CUENTAS_DIR` temporal.
7. Actualizar `feature_list.json` con estado y evidencia.

## Implementation Tasks

- [ ] Reescribir la regla 4, ajustar la 13 y cambiar el ejemplo en `docs/domain-model.md`; el caso límite "nadie recibe más de un céntimo de más" se queda igual.
- [ ] Actualizar "Céntimos sobrantes" en `CONTEXT.md`.
- [ ] `tests/gasto.test.ts`: reemplazar los casos de `repartirIgual` por los escenarios 2 (`repartirIgual(1002, ["Bea", "carlos", "Ángel", "Dani"], "Dani")` → Ángel 251, Bea 250, carlos 250, Dani 251), 3, 4, 5, los tres casos del 6 y un solo participante (pagador o no).
- [ ] `tests/gasto.test.ts`: mantener la propiedad actual (suma = importe y diferencia máx. 1) recorriendo también cada pagador posible, participante o no, y añadir el escenario 7: pagador participante con `importe % n > 0` tiene `base + 1`; los demás `base + 1` son los primeros por orden alfabético entre los no pagadores.
- [ ] `src/dominio/gasto.ts`: nueva firma `repartirIgual(importe, participantes, pagador)` y algoritmo.
- [ ] `src/ordenes/gasto-anotar.ts`: pasar `gasto.pagador`.
- [ ] `tests/gasto-anotar.test.ts`: escenario 1 → salida con `Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €`, renombrar el test (ya no "es para Ana").
- [ ] `tests/gasto-anotar.test.ts`: escenario 2 → `Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €`, renombrar ("uno para el pagador y el resto por orden alfabético").
- [ ] `tests/gasto-anotar.test.ts`: nuevo caso 10,01 € pagado por Ana entre Bea y Carlos → `Partes: Bea 5,01 € y Carlos 5,00 €.`
- [ ] `pnpm typecheck` y `pnpm test` en verde; actualizar `feature_list.json`.

## Verification Plan

- `pnpm typecheck` — sin errores (detecta cualquier llamada a `repartirIgual` sin pagador).
- `pnpm test` — todos los tests pasan, incluidos los nuevos y actualizados.
- Prueba a mano, con carpeta temporal:
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Carlos
  # Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.
  pnpm cuentas gasto anotar "Piso Lavapiés" "Taxi" --importe 10,01 --pagador Ana --participantes Bea,Carlos
  # Partes: Bea 5,01 € y Carlos 5,00 €.
  pnpm cuentas grupo crear "Viaje a Oporto" --miembros Bea,carlos,Ángel,Dani
  pnpm cuentas gasto anotar "Viaje a Oporto" "Peaje" --importe 10,02 --pagador Dani
  # Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.
  ```
- E2E: no hay comando E2E persistente; la cobertura de la CLI a través de `ejecutar` en `tests/gasto-anotar.test.ts` es la que el proyecto usa para flujos de usuario y basta.

Code quality commands (de `AGENTS.md`, sección Verificación):

- `pnpm typecheck`
- `pnpm test`

## Evidence To Capture

- Resumen de `pnpm typecheck` y `pnpm test` (número de tests pasados) en la evidencia de `feature_list.json`.
- Nombres de los tests nuevos/actualizados en `tests/gasto.test.ts` y `tests/gasto-anotar.test.ts`.
- Salida de la prueba a mano de los dos `gasto anotar` de arriba.

## Validator Checklist

- [ ] Implementation stays within this feature's scope (sin órdenes nuevas, sin cambios de formato de fichero ni de mensaje).
- [ ] Acceptance scenarios 1–7 pass, con las salidas exactas indicadas.
- [ ] D1, D2 y D3 se aplican tal como están escritas.
- [ ] `docs/domain-model.md` y `CONTEXT.md` describen la regla nueva (primer sobrante al pagador si participa, el resto por orden alfabético) y mantienen el caso límite "nadie recibe más de un céntimo de más".
- [ ] Los cálculos siguen en céntimos enteros, en una función pura de `src/dominio/`.
- [ ] Verification evidence is present.
- [ ] E2E: justificado que basta la cobertura vía `ejecutar` (no hay harness E2E).
- [ ] `feature_list.json` actualizado (no existe `PROGRESS.md`; no hace falta crearlo para esta feature).
- [ ] `pnpm typecheck` y `pnpm test` ran and passed.
- [ ] No unrelated product behavior or extra feature work was added.
