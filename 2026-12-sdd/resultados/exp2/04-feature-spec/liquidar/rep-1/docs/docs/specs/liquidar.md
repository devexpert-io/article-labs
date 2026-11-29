# Feature Implementation Spec: Liquidar con la lista más corta de pagos

## Source Feature

- `id`: liquidar
- `area`: CLI + dominio (saldos y liquidación)
- `depends_on`: [] (usa `grupo crear` y `gasto anotar`, ya implementadas en `src/`)
- `status`: not_started
- `source`: `feature_list.json`

## Goal

Añadir la orden `pnpm cuentas liquidar "<grupo>"`, que calcula los saldos del grupo (regla 8) y propone la **liquidación**: la lista con el menor número de pagos propuestos que deja todos los saldos a cero (regla 10). Se imprime un pago propuesto por línea, con el formato `Bea paga 3,33 € a Ana`. La orden solo lee: no escribe nada en la carpeta de datos.

"Menor número" es estricto: un reparto voraz (el que más debe paga al que más le deben) no basta, porque a veces da un pago de más (ver escenario 3).

## Non-Goals

- Registrar pagos (`pago registrar`), guardar `pagos` en el fichero del grupo o leerlos en `almacen.ts`. Hoy no existen; el saldo se calcula solo con gastos.
- Orden para ver saldos (`saldos`/`saldo`). Se crea la función pura de saldos, pero no una orden que los muestre.
- Borrar gastos, opciones de salida (`--json`, etc.) o minimizar el importe total movido.
- Refactorizar `gasto-anotar.ts` o `almacen.ts` más allá de lo necesario.

## Job Story

Cuando un grupo ha terminado de anotar sus gastos,
quiero saber qué pagos concretos hay que hacer y el mínimo número de ellos,
para dejar las cuentas a cero con las menos transferencias posibles.

## Users And Permissions

- Cualquier persona que ejecute la CLI con acceso a la carpeta de datos. No hay cuentas ni permisos (`Miembro` es solo un nombre).

## Acceptance Scenarios

Todos se prueban con `ejecutar` y `CUENTAS_DIR` en una carpeta temporal.

### Scenario 1: cena del modelo de dominio

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos y el gasto "Cena" de 10,00 € pagado por Ana entre todos
When se ejecuta `liquidar "Piso Lavapiés"`
Then `codigo` es 0 y `salida` es exactamente:
```
Bea paga 3,33 € a Ana
Carlos paga 3,33 € a Ana
```

### Scenario 2: grupo sin gastos o con saldos a cero

Given un grupo sin gastos, o cuyo único gasto lo paga un miembro solo para sí mismo
When se ejecuta `liquidar`
Then `codigo` es 0 y `salida` es exactamente `Las cuentas están a cero.`

### Scenario 3: el mínimo no es el voraz

Given el grupo "Viaje" con Ana, Bea, Carlos, Dani y Elena, y los gastos: 3,00 € pagado por Ana con participante solo Carlos; 2,00 € pagado por Ana solo Dani; 4,00 € pagado por Bea solo Elena (saldos: Ana +5, Bea +4, Carlos −3, Dani −2, Elena −4)
When se ejecuta `liquidar "Viaje"`
Then salen exactamente 3 pagos (el voraz da 4) y la salida es:
```
Elena paga 4,00 € a Bea
Carlos paga 3,00 € a Ana
Dani paga 2,00 € a Ana
```

### Scenario 4: el nombre del grupo se resuelve como en las demás órdenes

Given "Piso Lavapiés" existe
When se ejecuta `liquidar "piso lavapies"`
Then funciona igual que con el nombre exacto y los mensajes usan el nombre guardado y los miembros tal como están guardados.

### Scenario 5: errores de uso y de datos (todos con `codigo` 1)

- Sin argumentos → `Falta el nombre del grupo.\nUso: pnpm cuentas liquidar "<grupo>"`.
- Dos posicionales → `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.` + línea de uso.
- Cualquier opción (`--json`) → `Opción desconocida: --json` + línea de uso.
- Grupo inexistente → `No existe un grupo con el nombre "<nombre normalizado>".`
- Fichero ilegible → `El grupo "<nombre>" no se puede leer: <detalle>.`

### Scenario 6: liquidar no cambia nada

Given un grupo con gastos
When se ejecuta `liquidar` dos veces
Then el fichero del grupo queda byte a byte igual y ambas salidas coinciden.

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `ARCHITECTURE.md`, `docs/domain-model.md`, `README.md`, `package.json`, `feature_list.json`.
- `src/cli.ts` — tabla `ORDENES`; la ayuda sale de ella; `ordenEscrita` ya admite órdenes de una palabra.
- `src/ordenes/gasto-anotar.ts` — patrón a copiar: `leerArgumentos`, `falloDeUso`, lectura con `leerGrupo` y sus tres estados, `detalle(error)`.
- `src/ordenes/orden.ts`, `src/ordenes/texto.ts`, `src/argumentos.ts`.
- `src/almacen.ts` — `leerGrupo` devuelve `GrupoConGastos` validado (pagador y participantes son miembros exactos).
- `src/dominio/gasto.ts` — `repartirIgual` (partes de la regla 4) y `compararNombres` (regla 13).
- `src/dominio/dinero.ts` — `formatearImporte(centimos)` → `"3,33 €"`.
- `tests/gasto-anotar.test.ts`, `tests/cli.test.ts`, `tests/dinero.test.ts` — estilo de tests (carpeta temporal, `cuentas(...)`, `toEqual` sobre `{ codigo, salida }`).
- No existen: `PROGRESS.md`, `docs/specs/` (se crea con este fichero), `CONSTRAINTS.md`, `DESIGN.md`, otros docs de discovery, comando E2E.

### Existing Patterns To Follow

- Dominio puro en `src/dominio/`, sin imports de Node; resultados `{ ok: true, ... } | { ok: false, error }` en español.
- Las órdenes no lanzan: errores de usuario → `fallo(...)` con `codigo: 1`.
- Importes siempre en céntimos enteros; solo se formatean al redactar el mensaje.
- Orden alfabético con `compararNombres`.

### Current Gaps

- No hay función de saldos: hay que crearla (solo gastos; los pagos llegarán con otra feature).
- No hay pagos en el modelo de datos; el cálculo de saldo debe quedar fácil de ampliar (recibe el grupo entero).

## Technical Approach

1. **Saldos** (`src/dominio/saldo.ts`): `calcularSaldos(grupo: GrupoConGastos): Saldo[]` con `Saldo = { miembro: string; centimos: number }`, uno por miembro en el orden de `grupo.miembros`. Por cada gasto: `+importeCentimos` al pagador y `−parte` a cada participante según `repartirIgual`. Suman cero (regla 9).
2. **Liquidación** (`src/dominio/liquidacion.ts`): `liquidar(saldos: readonly Saldo[]): Liquidacion` con `PagoPropuesto = { paga: string; recibe: string; centimos: number }` y `Liquidacion = { ok: true; pagos: PagoPropuesto[] } | { ok: false; error: string }`.
   - Descartar saldos a cero; ordenar el resto con `compararNombres`. Si la suma no es cero, devolver error (no debería pasar).
   - Mínimo exacto: con `n` saldos no nulos, el mínimo de pagos es `n − k`, donde `k` es el máximo número de subconjuntos disjuntos de suma cero en que se puede partir el conjunto. Calcularlo con programación dinámica sobre máscaras de bits: `suma[m]` y `dp[m] = max_{i∈m} dp[m \ {i}] + (suma[m] === 0 ? 1 : 0)` (O(2ⁿ·n)). Reconstruir una partición óptima de forma determinista (por ejemplo: desde la máscara completa, quitar el elemento `i` de menor índice cuyo `dp[m \ {i}]` alcanza el máximo; cada vez que la máscara restante tiene suma cero y `dp` baja, cerrar un subconjunto).
   - Dentro de cada subconjunto de suma cero (de tamaño `t`, da `t − 1` pagos): repetir mientras queden saldos: el que más debe paga al que más le deben `min(|deuda|, crédito)`; empates por `compararNombres`.
   - Límite: si `n > 20`, devolver `{ ok: false, error: "No se puede calcular la liquidación: hay <n> miembros con saldo distinto de cero y el máximo es 20." }` (2²⁰ máscaras ≈ 20M operaciones, menos de un segundo). Ver Riesgos.
   - Salida ordenada de mayor a menor importe (`centimos`); a igual importe, por `paga` con `compararNombres`; si también coincide `paga`, por `recibe` con `compararNombres` (solo para que el orden sea total). Mismo input → mismo output.
3. **Orden** (`src/ordenes/liquidar.ts`): `USO_LIQUIDAR = 'liquidar "<grupo>"'`; `leerArgumentos(args, [])`; validar 1 posicional; leer grupo con el mismo manejo que `gasto-anotar.ts`; `calcularSaldos` → `liquidar`; redactar `${paga} paga ${formatearImporte(centimos)} a ${recibe}` unidas con `\n`, o, si no hay pagos, exactamente `Las cuentas están a cero.` Nunca llamar a `guardarGrupo`.
4. **CLI** (`src/cli.ts`): fila `{ palabras: ["liquidar"], uso: USO_LIQUIDAR, descripcion: "propone la lista más corta de pagos para dejar las cuentas a cero", ejecutar: liquidarOrden }`.

## Expected File Changes

- `src/dominio/saldo.ts` — create; `Saldo`, `calcularSaldos` (regla 8, solo gastos).
- `src/dominio/liquidacion.ts` — create; `PagoPropuesto`, `liquidar` (regla 10).
- `src/ordenes/liquidar.ts` — create; la orden.
- `src/cli.ts` — modify; fila en `ORDENES` e import.
- `tests/saldo.test.ts` — create; escenarios de saldos del modelo de dominio y suma cero.
- `tests/liquidacion.test.ts` — create; dominio puro: vacío, regla 10 con el caso voraz, determinismo, límite de 20, y comprobación de que aplicar los pagos deja todo a cero y que el número coincide con un mínimo por fuerza bruta en casos pequeños.
- `tests/liquidar.test.ts` — create; escenarios 1–6 a través de `ejecutar`.
- `tests/cli.test.ts` — modify; la ayuda incluye `liquidar "<grupo>"`.
- `ARCHITECTURE.md` — modify; ver abajo.

## Visual Design Impact

- UI involved: no (salida de texto de la CLI; formato fijado en este spec).
- Design source: not applicable. New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: update — añadir `saldo.ts` y `liquidacion.ts` a la lista de `src/dominio/` en el diagrama de capas. No cambia la dirección de dependencias.
- `CONSTRAINTS.md`: not needed — no hay reglas MUST nuevas fuera de las del dominio.
- `AGENTS.md`: not needed — no cambia el flujo de trabajo.
- `docs/domain-model.md`: not needed — la regla 10 ya describe el comportamiento. `CONTEXT.md`: not needed (usar `Liquidación`, `Pago propuesto`, `Saldo`; nunca "deuda" ni "usuario" en identificadores o mensajes).
- `README.md`: not needed.

## Implementation Plan

1. Saldos puros con tests.
2. Liquidación pura con tests (incluido el caso donde el voraz falla).
3. Orden `liquidar` y fila en la CLI, con tests a través de `ejecutar`.
4. Actualizar `ARCHITECTURE.md`, ejecutar la verificación y marcar la feature.

## Implementation Tasks

- [ ] Crear `src/dominio/saldo.ts` y `tests/saldo.test.ts` (cena 10,00 €: Ana +666, Bea −333, Carlos −333; taxi sin Ana: Ana 0; gasto del pagador para sí mismo: todos 0).
- [ ] Crear `src/dominio/liquidacion.ts` con DP por máscaras, reparto dentro de cada subconjunto, orden de salida y límite de 20.
- [ ] Crear `tests/liquidacion.test.ts`: `[]` y todos cero → `pagos: []`; escenario 3 → 3 pagos exactos; muchas entradas pequeñas (≤ 7 miembros, generadas de forma fija, sin aleatoriedad no sembrada) → pagos dejan saldos a cero, cada pago > 0, `paga ≠ recibe`, número = mínimo por fuerza bruta; 21 saldos no nulos → error.
- [ ] Crear `src/ordenes/liquidar.ts` siguiendo `gasto-anotar.ts`.
- [ ] Registrar la orden en `src/cli.ts`; añadir el caso de ayuda en `tests/cli.test.ts`.
- [ ] Crear `tests/liquidar.test.ts` con los escenarios 1–6.
- [ ] Actualizar `ARCHITECTURE.md`.
- [ ] `pnpm typecheck` y `pnpm test` en verde; prueba a mano con `CUENTAS_DIR` temporal.
- [ ] Cambiar `status` de `liquidar` en `feature_list.json` a `passing` (no `accepted`: eso lo decide el validador).

## Verification Plan

- `pnpm typecheck` — sin errores.
- `pnpm test` — todos los tests pasan, incluidos los nuevos.
- A mano (nunca en `.cuentas/` del repo):
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Ana
  pnpm cuentas liquidar "Piso Lavapiés"   # Bea paga 3,33 € a Ana / Carlos paga 3,33 € a Ana
  pnpm cuentas ayuda                       # incluye liquidar "<grupo>"
  ```
- E2E: el repo no tiene comando E2E persistente; la CLI se prueba de extremo a extremo a través de `ejecutar` (convención de `AGENTS.md`), que cubre lectura de disco, orden y salida. Suficiente.

Code quality commands (de `AGENTS.md`, sección Verificación): `pnpm typecheck`, `pnpm test`. No hay lint ni formateador configurados.

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test` (número de tests y ficheros).
- Salida de la prueba a mano de arriba.
- Nombre del test del escenario 3 (mínimo frente a voraz).
- No existe `PROGRESS.md`: dejar la evidencia en el informe final de la implementación y el cambio de `status` en `feature_list.json`.

## Risks And Open Questions

- **Límite de 20 miembros con saldo no nulo**: decisión de este spec para que el mínimo exacto sea viable. Si el producto no lo acepta, la alternativa es otro algoritmo exacto; nunca un voraz que incumpla la regla 10.
- **Varias liquidaciones mínimas**: la regla 10 no dice cuál elegir. El spec exige determinismo y orden de salida, pero solo fija líneas exactas cuando la solución óptima es única (escenarios 1 y 3). Los demás tests comprueban propiedades.
- **Pagos futuros**: `calcularSaldos` recibe el grupo entero para que la feature de pagos sume los suyos sin cambiar `liquidar`.

## Validator Checklist

- [ ] Implementation stays within this feature's scope (no pagos guardados, no orden de saldos).
- [ ] Acceptance scenarios 1–6 pass, with exact texts.
- [ ] Pagos ordenados de mayor a menor importe y, a igual importe, por quien paga (escenarios 1 y 3).
- [ ] El número de pagos es mínimo (test contra fuerza bruta y escenario 3), no voraz.
- [ ] Dominio puro en `src/dominio/`, sin imports de Node; importes en céntimos enteros.
- [ ] `liquidar` no escribe en la carpeta de datos.
- [ ] Verification evidence is present.
- [ ] No E2E harness exists; CLI coverage via `ejecutar` is present.
- [ ] `feature_list.json` updated to `passing`; `ARCHITECTURE.md` updated.
- [ ] `pnpm typecheck` and `pnpm test` ran and passed.
- [ ] No unrelated product behavior or extra feature work was added.
