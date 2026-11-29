# Feature Implementation Spec: Liquidar con la lista más corta de pagos

## Source Feature

- `id`: liquidar
- `area`: dominio (saldos y liquidación) + CLI (orden nueva)
- `depends_on`: [] (usa `grupo crear` y `gasto anotar`, que ya están en el repo)
- `status`: not_started
- `source`: `feature_list.json`
- `spec`: aprobada el 2026-11-29 con dos cambios: orden de los pagos y mensaje de cuentas a cero

## Goal

Añadir la orden `liquidar "<grupo>"`, que lee el grupo, calcula el saldo de cada miembro a partir de sus gastos y escribe la liquidación: la lista con el **menor número** de pagos propuestos que deja todos los saldos a cero (regla 10 de `docs/domain-model.md`). Cada pago propuesto va en una línea con el formato `Bea paga 3,33 € a Ana`.

Calcular la liquidación no cambia nada: la orden no escribe ficheros.

## Non-Goals

- Registrar pagos (`pago registrar`), guardar `pagos` en el fichero o leerlos. Hoy los saldos salen solo de los gastos (ver "Current Gaps").
- Una orden `saldos` para mostrar el saldo de cada miembro. `calcularSaldos` se crea como función de dominio, pero no tiene orden propia.
- Borrar gastos o tener en cuenta un estado "borrado": hoy no existe en los datos.
- Opciones de la orden (`--formato`, `--json`...). `liquidar` no acepta ninguna opción.
- Refactorizar `gasto-anotar.ts` o `almacen.ts`. Solo se pueden extraer helpers si lo pide la duplicación, sin cambiar el comportamiento.

## Job Story

Cuando el grupo ha anotado sus gastos y quiere dejar las cuentas a cero,
quiero ver quién tiene que pagar a quién y cuánto, con el menor número de pagos,
para hacer el menor número de transferencias posible.

## Users And Permissions

- Cualquiera que ejecute la CLI: puede liquidar cualquier grupo de la carpeta de datos. No hay cuentas ni permisos (ver `CONTEXT.md`, "Usuario").

## Acceptance Scenarios

Todos se ejecutan con `ejecutar` y una carpeta temporal en `CUENTAS_DIR`. En los ejemplos, `Piso` es un grupo creado con `--miembros Ana,Bea,Carlos`.

### Scenario 1: cena del modelo de dominio

Given la cena de 10,00 € que paga Ana entre Ana, Bea y Carlos (saldos +6,66 / -3,33 / -3,33)
When se ejecuta `liquidar "Piso"`
Then `codigo` es 0 y `salida` es exactamente `Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana`
And el fichero del grupo no cambia (mismo contenido byte a byte).

### Scenario 2: el mínimo de pagos, no el resultado del reparto voraz

Given un grupo `Viaje` con Ana, Bea, Carlos, Dani y Eva y estos gastos de un solo participante: Ana paga 4,00 € por Carlos, Ana paga 1,00 € por Dani, Bea paga 2,00 € por Dani, Bea paga 2,00 € por Eva (saldos Ana +5, Bea +4, Carlos -4, Dani -3, Eva -2)
When se ejecuta `liquidar "Viaje"`
Then salen 3 pagos y no 4 (el reparto voraz "mayor deudor al mayor acreedor" da 4):
`Carlos paga 4,00 € a Bea\nDani paga 3,00 € a Ana\nEva paga 2,00 € a Ana`.

### Scenario 3: cuentas a cero

Given un grupo sin gastos, o con un gasto cuyo único participante es su pagador
When se ejecuta `liquidar "Piso"`
Then `codigo` es 0 y `salida` es exactamente `Las cuentas están a cero.`

### Scenario 4: el nombre del grupo se resuelve como en `gasto anotar`

Given el grupo `Piso Lavapiés`
When se ejecuta `liquidar "piso lavapies"`
Then liquida ese grupo y los nombres de los miembros salen como están guardados.

### Scenario 5: errores de uso

Given cualquier estado
When se ejecuta `liquidar` sin grupo, `liquidar "Piso" "otro"` o `liquidar "Piso" --importe 3`
Then `codigo` es 1 y la salida es `Falta el nombre del grupo.`, `Sobra el argumento "otro". Si el nombre tiene espacios, escríbelo entre comillas.` u `Opción desconocida: --importe`, seguida en los tres casos de `\nUso: pnpm cuentas liquidar "<grupo>"`.

### Scenario 6: el grupo no existe o no se puede leer

Given que no hay grupo `Nada`, o que el fichero de `Piso` no es JSON válido
When se ejecuta `liquidar`
Then `codigo` es 1 con `No existe un grupo con el nombre "Nada".` o `El grupo "Piso" no se puede leer: no es JSON válido.` (los mismos textos que `gasto anotar`) y no se crea ni cambia ningún fichero.

### Scenario 7: la ayuda la incluye

When se ejecuta `ayuda`
Then aparece la línea `liquidar "<grupo>"` con la descripción `propone la lista más corta de pagos para dejar las cuentas a cero`.

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md`, `ARCHITECTURE.md`: convenciones, glosario, reglas 1, 8, 9, 10 y 13 y capas.
- `feature_list.json`: única feature, sin dependencias. **No hay `PROGRESS.md`** ni otras specs en `docs/specs/`.
- `src/cli.ts`: tabla `ORDENES`. La ayuda sale de ella y `ordenEscrita` ya trata bien las órdenes de una palabra.
- `src/ordenes/gasto-anotar.ts`: patrón de lectura del grupo (`leerGrupo` con try/catch, `no-existe`, `ilegible`), `falloDeUso` con la línea `Uso:`.
- `src/ordenes/grupo-crear.ts`, `src/ordenes/orden.ts`, `src/ordenes/texto.ts`: `exito`/`fallo`, tipo `Orden`, `Contexto`.
- `src/dominio/gasto.ts`: `repartirIgual`, `compararNombres`, tipos `Gasto`, `GrupoConGastos`.
- `src/dominio/dinero.ts`: `formatearImporte` (1250 → `12,50 €`).
- `src/almacen.ts`: `leerGrupo` devuelve `GrupoConGastos` y descarta los campos que no conoce.
- `tests/cli.test.ts`, `tests/gasto-anotar.test.ts`: estilo de los tests (carpeta temporal con `mkdtempSync`, helper `cuentas(...)`, `toEqual` sobre `{ codigo, salida }`).
- `package.json`: `pnpm typecheck` (tsc) y `pnpm test` (vitest). No hay E2E ni lint.

### Existing Patterns To Follow

- Una orden por fichero en `src/ordenes/`, exporta `USO_<ORDEN>` y la función `Orden`, y tiene una fila en `ORDENES`.
- Las reglas van en `src/dominio/`, en funciones puras sin `node:*`. Los errores del usuario se devuelven con `codigo: 1` y no se lanzan.
- El orden alfabético es siempre el de `compararNombres` (regla 13).
- Importes en céntimos enteros. Solo se formatean al escribir la salida.

### Current Gaps

- No hay cálculo de saldos en el repo. Esta feature lo crea (regla 8, solo la parte de los gastos).
- No hay pagos registrados en el modelo de datos. Cuando llegue esa feature, `calcularSaldos` tendrá que sumar los pagos y la liquidación los tendrá en cuenta sin más cambios.
- Pasar de saldos a la lista *mínima* de pagos es un problema NP-difícil (partición en subconjuntos de suma cero). Hace falta un algoritmo exacto y con un límite (ver "Technical Approach").

## Technical Approach

**Saldos** (`src/dominio/saldo.ts`): `calcularSaldos(grupo: GrupoConGastos): Saldo[]` con `Saldo = { miembro: string; centimos: number }`, uno por miembro y en el orden de `grupo.miembros`. Por cada gasto, el pagador suma `importeCentimos` y cada parte de `repartirIgual` resta lo suyo. La suma es siempre 0 (regla 9, con test).

**Liquidación** (`src/dominio/liquidacion.ts`):
`liquidar(saldos: readonly Saldo[]): { ok: true; pagos: PagoPropuesto[] } | { ok: false; error: string }`, con `PagoPropuesto = { paga: string; recibe: string; centimos: number }`.

1. Quedarse con los saldos distintos de cero y ordenarlos con `compararNombres`. Si no queda ninguno, devolver `[]`.
2. Si hay más de `MAXIMO_PARA_LIQUIDAR = 20` saldos distintos de cero, devolver el error `La liquidación se calcula para un máximo de 20 miembros con saldo distinto de cero, y este grupo tiene N.` (2^20 estados caben de sobra en memoria y tiempo).
3. Mínimo exacto: el número mínimo de pagos es `n − k`, donde `k` es el máximo número de subconjuntos disjuntos de suma cero en que se pueden partir los saldos. Programación dinámica sobre máscaras de bits: `suma[mascara]` y `grupos[mascara] = max_i grupos[mascara sin i] + (suma[mascara] === 0 ? 1 : 0)`. Usar arrays tipados (`Float64Array` para sumas, `Int8Array` para grupos).
4. Reconstrucción determinista: desde la máscara completa, quitar en cada paso el elemento de **menor índice** `i` que mantiene el óptimo. La secuencia que sale, leída al revés, se corta en subconjuntos cada vez que la suma acumulada llega a cero.
5. Dentro de cada subconjunto, emparejar a dos punteros: deudores (saldo < 0) y acreedores (> 0), cada lista en orden alfabético. El primer deudor paga `min(|deuda|, crédito)` al primer acreedor y avanza el que queda a cero. Así un subconjunto de m miembros da como mucho m−1 pagos.
6. Ordenar la lista final de mayor a menor importe. Si dos pagos tienen el mismo importe, por orden alfabético de quien paga y, si también coincide, de quien recibe (`compararNombres`).

El resultado es determinista: con la misma entrada sale la misma salida. Cuando hay varias soluciones mínimas, la que se elige la fijan los pasos 4 a 6. Los tests solo fijan la salida exacta cuando la solución es única o la dan esos pasos.

**Orden** (`src/ordenes/liquidar.ts`): `USO_LIQUIDAR = 'liquidar "<grupo>"'`. `leerArgumentos(args, [])`, exactamente un posicional, lectura del grupo con el mismo manejo y los mismos mensajes que `gasto-anotar.ts`, `calcularSaldos`, `liquidar` y la salida: si no hay pagos, exactamente `Las cuentas están a cero.` (Scenario 3); si los hay, `${paga} paga ${formatearImporte(centimos)} a ${recibe}` unidos con `\n`. No llama a `guardarGrupo`.

## Expected File Changes

- `src/dominio/saldo.ts`: crear; tipo `Saldo` y `calcularSaldos`.
- `src/dominio/liquidacion.ts`: crear; tipo `PagoPropuesto`, `MAXIMO_PARA_LIQUIDAR` y `liquidar`.
- `src/ordenes/liquidar.ts`: crear; la orden.
- `src/cli.ts`: modificar; fila `{ palabras: ["liquidar"], uso: USO_LIQUIDAR, descripcion: "propone la lista más corta de pagos para dejar las cuentas a cero", ejecutar: liquidarOrden }` después de `gasto anotar`.
- `tests/saldo.test.ts`: crear; saldos de los escenarios del modelo de dominio y suma cero.
- `tests/liquidacion.test.ts`: crear; dominio puro.
- `tests/liquidar.test.ts`: crear; escenarios 1 a 6 a través de `ejecutar`.
- `tests/cli.test.ts`: modificar; escenario 7.
- `ARCHITECTURE.md`: modificar (ver más abajo).

## Visual Design Impact

- UI involved: no (salida de texto de la CLI, cuyo formato fijan los escenarios).
- Design source: not applicable. New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: update. Añadir `saldo.ts` y `liquidacion.ts` a la lista de `src/dominio/` y una línea que diga que la liquidación es exacta (DP sobre subconjuntos), está limitada a 20 saldos distintos de cero y desempata de forma determinista.
- `CONSTRAINTS.md`: not needed. No existe y la única regla nueva (el límite) ya va en `ARCHITECTURE.md`.
- `AGENTS.md`: not needed. No cambia el flujo de trabajo.
- `docs/domain-model.md`, `CONTEXT.md`: not needed. La regla 10 y los términos `Liquidación` y `Pago propuesto` ya lo cubren. El límite de 20 lo decidió el planificador, con la aprobación del humano, y se documenta en `ARCHITECTURE.md`.
- `README.md`: not needed.

## Implementation Plan

1. Dominio de saldos con sus tests.
2. Dominio de la liquidación con sus tests, incluido el caso en que el reparto voraz no da el mínimo.
3. La orden `liquidar` y su fila en `ORDENES`.
4. Tests de la CLI y de la ayuda.
5. Actualizar `ARCHITECTURE.md` y pasar la verificación.

## Implementation Tasks

- [ ] Crear `src/dominio/saldo.ts` con `calcularSaldos`, que reutiliza `repartirIgual`.
- [ ] `tests/saldo.test.ts`: cena (Ana +666, Bea −333, Carlos −333), taxi (Ana no cambia), pagador como único participante (todo 0), grupo sin gastos (todo 0) y suma 0 en todos.
- [ ] Crear `src/dominio/liquidacion.ts` con la DP, la reconstrucción, los dos punteros y el orden final.
- [ ] `tests/liquidacion.test.ts`: saldos vacíos o todos a cero → `[]`. Dos miembros → 1 pago. Caso del Scenario 2 → exactamente 3 pagos. Dos parejas independientes (+5/−5, +2/−2) → 2 pagos. Ningún subconjunto de suma cero (+3,+3,−2,−2,−2) → 4 pagos. Propiedades con saldos aleatorios de suma cero (n ≤ 8, generador con semilla fija y sin dependencias): aplicar los pagos deja todo a cero, cada pago tiene `centimos > 0` y `paga ≠ recibe`, el número de pagos coincide con un cálculo de fuerza bruta del mínimo en el test y dos llamadas devuelven lo mismo y la lista está ordenada por importe de mayor a menor, luego por quien paga y luego por quien recibe. 21 saldos distintos de cero → error. 20 → ok.
- [ ] Crear `src/ordenes/liquidar.ts` (sin escritura de ficheros).
- [ ] Añadir la fila a `ORDENES` en `src/cli.ts`.
- [ ] `tests/liquidar.test.ts`: escenarios 1 a 6, incluida la comprobación byte a byte de que el fichero no cambia.
- [ ] `tests/cli.test.ts`: escenario 7.
- [ ] Actualizar `ARCHITECTURE.md`.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: pasan todos, los nuevos y los que ya había.
- A mano, con `CUENTAS_DIR=$(mktemp -d)`: `pnpm cuentas grupo crear Piso --miembros Ana,Bea,Carlos`, `pnpm cuentas gasto anotar Piso Cena --importe 10 --pagador Ana`, `pnpm cuentas liquidar Piso`. Tienen que salir las dos líneas del Scenario 1. `pnpm cuentas ayuda` tiene que mostrar `liquidar`.
- E2E: no hay ninguna orden E2E persistente. Basta con los tests de integración a través de `ejecutar`, que es el método que manda `AGENTS.md` para la CLI.

Code quality commands (de `AGENTS.md`, "Verificación"): `pnpm typecheck` y `pnpm test`. No hay lint ni formateador configurados.

## Evidence To Capture

- La salida de `pnpm typecheck` y `pnpm test`, con los nombres de los ficheros de test nuevos.
- La salida de la prueba a mano del Scenario 1.
- `feature_list.json`: `status` a `passing` cuando pase la verificación (el validador lo deja en `accepted`). `PROGRESS.md` no existe: si el flujo de trabajo lo pide, se crea con una entrada para esta feature. Si no, la evidencia se apunta solo en `feature_list.json`.

## Validator Checklist

- [ ] Solo se añade `liquidar`, sin pagos, sin orden `saldos` y sin refactors ajenos.
- [ ] Los escenarios 1 a 7 pasan con las salidas exactas indicadas.
- [ ] Los pagos salen de mayor a menor importe y, si empatan, por orden alfabético de quien paga (escenarios 1 y 2 y tests de dominio).
- [ ] El Scenario 3 da exactamente `Las cuentas están a cero.` con código 0.
- [ ] El Scenario 2 da 3 pagos, lo que prueba el mínimo y no el reparto voraz.
- [ ] Las funciones de `src/dominio/` son puras y no importan `node:*`, y los importes van siempre en céntimos enteros.
- [ ] `liquidar` no escribe ningún fichero.
- [ ] El límite de 20 está implementado, probado y documentado en `ARCHITECTURE.md`.
- [ ] Se justifica no tener E2E (no hay harness E2E y se prueba con `ejecutar`).
- [ ] `feature_list.json` está actualizado (y `PROGRESS.md`, si se crea).
- [ ] `pnpm typecheck` y `pnpm test` pasan.
