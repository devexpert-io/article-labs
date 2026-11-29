# Feature Implementation Spec: Liquidar con la lista más corta de pagos

## Source Feature

- `id`: liquidar
- `area`: dominio (saldos y liquidación) + CLI
- `depends_on`: []
- `status`: not_started
- `source`: `feature_list.json`
- Discovery: `docs/build-brief.md`, `docs/risks-and-open-questions.md`, reglas 8, 9, 10, 13 y 14 de `docs/domain-model.md`

## Goal

Añadir la orden `liquidar "<grupo>"`. Calcula los saldos del grupo a partir de sus gastos y muestra la liquidación: la lista con el menor número exacto de pagos propuestos que deja todos los saldos a cero. Sale un pago por línea, con el formato `Bea paga 3,33 € a Ana`, y las líneas van en el orden de la regla 14. Si no hace falta ningún pago, la salida es exactamente `Las cuentas están a cero.` La orden no escribe nada.

## Non-Goals

- Registrar pagos: no hay orden `pago` ni campo `pagos` en el fichero, y `src/almacen.ts` no cambia.
- Orden para mostrar saldos.
- Límite de miembros, aproximaciones u otro algoritmo para grupos grandes.
- Guardar la liquidación o cambiar el fichero del grupo.
- Opciones de la orden: no admite ninguna.

## Job Story

Cuando un grupo ha anotado sus gastos,
quiero ver qué pagos hay que hacer,
para dejar las cuentas a cero con el menor número de pagos.

## Users And Permissions

- Cualquier persona con acceso a la carpeta de datos puede liquidar cualquier grupo. No hay roles.

## Acceptance Scenarios

Todos se prueban a través de `ejecutar`, con `CUENTAS_DIR` en una carpeta temporal.

### Scenario 1: cena entre tres

Given el grupo "Piso" con Ana, Bea y Carlos, y un gasto de 10,00 € que paga Ana entre todos
When se ejecuta `liquidar "Piso"`
Then el código es 0 y la salida es exactamente `Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana`

### Scenario 2: mínimo exacto donde la estrategia sencilla falla

Given el grupo con Ana, Bea, Carlos, Dani y Eva, un gasto de 4,00 € que paga Ana entre Carlos y Dani, y otro de 3,00 € que paga Bea solo para Eva. Saldos: Ana +4, Bea +3, Carlos −2, Dani −2, Eva −3.
When se ejecuta `liquidar`
Then salen 3 líneas, no 4: `Eva paga 3,00 € a Bea`, `Carlos paga 2,00 € a Ana` y `Dani paga 2,00 € a Ana`, en ese orden

### Scenario 3: cuentas a cero

Given un grupo recién creado, o uno cuyos gastos dejan todos los saldos a cero (por ejemplo, un gasto con un solo participante que es el propio pagador)
When se ejecuta `liquidar`
Then el código es 0 y la salida es exactamente `Las cuentas están a cero.`

### Scenario 4: orden de las líneas (regla 14)

Given saldos con varios importes distintos y empates de importe
Then las líneas van de mayor a menor importe; si el importe empata, por quien paga en orden alfabético (`compararNombres`); si también coincide quien paga, por quien recibe

### Scenario 5: errores

- Grupo que no existe: código 1 y `No existe un grupo con el nombre "<nombre normalizado>".`
- Fichero ilegible: código 1 y `El grupo "<nombre>" no se puede leer: <detalle>.`
- Sin argumentos: código 1, `Falta el nombre del grupo.` y debajo `Uso: pnpm cuentas liquidar "<grupo>"`
- Dos posicionales: `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.` y debajo el uso
- Cualquier `--opcion`: `Opción desconocida: --opcion` y debajo el uso

### Scenario 6: no cambia nada

Given un grupo con gastos
When se ejecuta `liquidar` dos veces
Then el contenido del fichero del grupo es idéntico byte a byte, y las dos salidas son iguales

## Repository Research

### Files Inspected

- `AGENTS.md`, `ARCHITECTURE.md`, `CONTEXT.md`, `docs/domain-model.md`, `docs/build-brief.md`, `docs/risks-and-open-questions.md`
- `feature_list.json`: no existe `PROGRESS.md`
- `src/cli.ts`: tabla `ORDENES`; la ayuda sale de ella. `ordenEscrita` maneja órdenes de una palabra.
- `src/ordenes/gasto-anotar.ts`, `src/ordenes/grupo-crear.ts`, `src/ordenes/orden.ts`: estructura de una orden, `falloDeUso`, `exito` y `fallo`
- `src/argumentos.ts`: `leerArgumentos(args, permitidas)`
- `src/almacen.ts`: `leerGrupo` devuelve `leido`, `no-existe` o `ilegible`, y ya valida pagadores y participantes
- `src/dominio/gasto.ts`: `repartirIgual`, `compararNombres`, `GrupoConGastos`
- `src/dominio/dinero.ts`: `formatearImporte(centimos)` da `3,33 €`
- `tests/gasto-anotar.test.ts`, `tests/cli.test.ts`: patrón de carpeta temporal y helper `cuentas(...)`

### Existing Patterns To Follow

- Dominio puro en `src/dominio/`, sin importar Node. Las órdenes devuelven `fallo(...)`, nunca lanzan por errores del usuario.
- Mensajes de error de lectura copiados de `gasto-anotar.ts`, incluido el `try/catch` alrededor de `leerGrupo`.
- Las partes de cada gasto se recalculan con `repartirIgual` (regla 4).
- Importes siempre en céntimos enteros.

### Current Gaps

- No existe cálculo de saldos ni el tipo `Pago`.
- El estado "gasto borrado" no existe en el código: todos los gastos del fichero cuentan.

## Technical Approach

**`src/dominio/saldo.ts`** (regla 8):
- `interface Pago { paga: string; recibe: string; importeCentimos: number }`. Se usa tanto para pagos registrados como para pagos propuestos.
- `interface Saldo { miembro: string; centimos: number }`.
- `calcularSaldos(miembros, gastos, pagos: readonly Pago[] = [])` devuelve un `Saldo[]` en el orden de `miembros`:
  - para cada gasto, `+importe` al pagador y `−parte` a cada participante (con `repartirIgual`);
  - para cada pago, `+importe` a quien paga y `−importe` a quien recibe.
- La orden pasa `[]` como pagos. El parámetro existe para la feature futura y para el test de "liquidar y pagar".

**`src/dominio/liquidacion.ts`** (reglas 10 y 14):
- `liquidar(saldos: readonly Saldo[]): Pago[]`. Precondición: los saldos suman cero (regla 9).
- Algoritmo exacto con programación dinámica sobre subconjuntos:
  1. Quitar los saldos cero y ordenar el resto con `compararNombres`. Quedan n miembros, con índices 0..n−1.
  2. `suma[mask]` para cada `mask`.
  3. `dp[0] = 0`. Para cada `mask > 0`: `dp[mask] = max(dp[mask sin i] para i en mask) + (suma[mask] === 0 ? 1 : 0)`. En caso de empate, se toma la `i` de índice más bajo para que el resultado sea determinista.
  4. `dp[completo]` es el máximo de subgrupos disjuntos que suman cero, y el número de pagos es `n − dp[completo]`.
  5. Reconstrucción: desde la máscara completa, quitar cada vez la `i` elegida. Las máscaras de la cadena con `suma === 0` cortan la cadena en subgrupos, y la diferencia entre dos cortes consecutivos es un subgrupo que suma cero.
  6. Cada subgrupo de k miembros se liquida con k − 1 pagos o menos: deudores y acreedores en orden alfabético, emparejados con dos punteros. Cada pago es el mínimo entre lo que debe el deudor y lo que le deben al acreedor, y se avanza el que quede a cero.
  7. Ordenar todos los pagos según la regla 14.
- Coste O(2ⁿ · n). Como supuesto documentado, no hay límite de miembros.
- Una implementación más simple también vale si da el mínimo exacto y es determinista. Los tests son el contrato.

**`src/ordenes/liquidar.ts`**:
- `USO_LIQUIDAR = 'liquidar "<grupo>"'`.
- `leerArgumentos(args, [])` y validar los posicionales como en Scenario 5.
- `leerGrupo` con el mismo manejo de errores que en `gasto-anotar.ts`.
- `calcularSaldos(grupo.miembros, grupo.gastos)` y luego `liquidar`.
- Salida: si no hay pagos, `exito("Las cuentas están a cero.")`. Si los hay, una línea por pago, `` `${paga} paga ${formatearImporte(importeCentimos)} a ${recibe}` ``, unidas con `\n` y sin salto de línea al final.

**`src/cli.ts`**: fila `{ palabras: ["liquidar"], uso: USO_LIQUIDAR, descripcion: "propone la lista más corta de pagos para dejar las cuentas a cero", ejecutar: liquidar }`.

## Expected File Changes

- `src/dominio/saldo.ts`: create; `Pago`, `Saldo` y `calcularSaldos`
- `src/dominio/liquidacion.ts`: create; `liquidar`
- `src/ordenes/liquidar.ts`: create; la orden
- `src/cli.ts`: modify; fila nueva en `ORDENES`
- `tests/saldo.test.ts`: create
- `tests/liquidacion.test.ts`: create
- `tests/liquidar.test.ts`: create; escenarios de la CLI
- `tests/cli.test.ts`: modify; la ayuda incluye `liquidar`
- `ARCHITECTURE.md`: modify (ver abajo)
- `feature_list.json`: modify `status` al terminar

## Visual Design Impact

- UI involved: no. La salida es texto de terminal.
- Design source: not applicable
- New design artifact required: no

## Durable Documentation Impact

- `ARCHITECTURE.md`: update. Añadir `saldo.ts` y `liquidacion.ts` a la lista de `src/dominio/`.
- `CONSTRAINTS.md`: not needed; no hay reglas nuevas de tipo MUST.
- `AGENTS.md`: not needed; el flujo de trabajo no cambia.
- `docs/domain-model.md`: not needed; la regla 14 y los escenarios ya están escritos.
- `CONTEXT.md`: not needed; *Liquidación* y *Pago propuesto* ya existen.

## Implementation Plan

1. Dominio de saldos, con sus tests.
2. Dominio de liquidación, con sus tests, incluida la comparación con fuerza bruta.
3. Orden y fila en `cli.ts`, con los tests de la CLI.
4. Actualizar `ARCHITECTURE.md` y `feature_list.json`, y pasar la verificación.

## Implementation Tasks

- [ ] `calcularSaldos`, con tests:
  - escenario de la cena: Ana +666, Bea −333, Carlos −333;
  - taxi sin Ana: el saldo de Ana no cambia;
  - un pago cambia los dos saldos;
  - los saldos siempre suman 0.
- [ ] `liquidar`, con tests:
  - Scenario 2, con su resultado exacto;
  - saldos vacíos o todos a cero dan `[]`;
  - desempates de la regla 14;
  - propiedades: aplicar los pagos propuestos deja todo a cero; ningún pago es de un miembro a sí mismo; todos los importes son mayores que 0; hay como mucho n − 1 pagos;
  - liquidar dos veces la misma entrada da el mismo resultado.
- [ ] Test de mínimo: en los tests, una búsqueda por fuerza bruta del máximo de subgrupos que suman cero, comparada con `liquidar` en muchos casos deterministas generados con una semilla fija, de hasta 7 miembros con saldo distinto de cero. El número de pagos tiene que coincidir.
- [ ] Test "liquidar y pagar": `calcularSaldos(miembros, gastos, liquidar(saldos))` deja todo a cero, y una liquidación nueva sale vacía.
- [ ] `src/ordenes/liquidar.ts` y la fila en `src/cli.ts`.
- [ ] `tests/liquidar.test.ts` con los escenarios 1 a 6, y la ayuda en `tests/cli.test.ts`.
- [ ] Actualizar `ARCHITECTURE.md` y poner el `status` de la feature en `feature_list.json`.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todo en verde, incluidos los tests nuevos.
- A mano, con `CUENTAS_DIR` en una carpeta temporal:
  - `pnpm cuentas grupo crear "Piso" --miembros Ana,Bea,Carlos`
  - `pnpm cuentas gasto anotar "Piso" "Cena" --importe 10 --pagador Ana`
  - `pnpm cuentas liquidar "Piso"`: sale lo de Scenario 1.
- No hay comando E2E en el repo. Los tests de la CLI a través de `ejecutar` son la cobertura de punta a punta que fija `AGENTS.md`.
- Comprobaciones de calidad (`docs/build-brief.md`): `pnpm typecheck` y `pnpm test`. No hay lint ni comprobación de formato; queda como "none for now".

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test`, con los nombres de los tests nuevos.
- Salida de la prueba a mano.

## Validator Checklist

- [ ] Solo cambian los ficheros listados. `src/almacen.ts` no se toca y no aparece ninguna orden de pagos ni de saldos.
- [ ] Los escenarios 1 a 6 están cubiertos por tests y pasan.
- [ ] El test de fuerza bruta demuestra el mínimo exacto. Una versión que cruce siempre al que más debe con al que más le deben fallaría el Scenario 2.
- [ ] Los textos coinciden exactamente: `X paga N,NN € a Y` y `Las cuentas están a cero.`
- [ ] El dominio no importa Node ni otras capas, y todos los importes van en céntimos enteros.
- [ ] `ARCHITECTURE.md` y `feature_list.json` están actualizados.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
