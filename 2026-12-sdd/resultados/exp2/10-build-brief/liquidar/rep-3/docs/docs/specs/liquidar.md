# Feature Implementation Spec: Liquidar con la lista más corta de pagos

## Source Feature

- `id`: liquidar
- `area`: dominio (saldo y liquidación) + CLI (orden `liquidar`)
- `depends_on`: []
- `status`: not_started
- `source`: `feature_list.json`

## Goal

Añadir la orden `pnpm cuentas liquidar "<grupo>"`. La orden calcula el saldo de cada miembro a partir de los gastos del grupo (regla 8) y propone la liquidación con el **mínimo exacto** de pagos propuestos (reglas 10 y 14-16 de `docs/domain-model.md`). Escribe una línea por pago con el formato `Bea paga 3,33 € a Ana`. La orden solo lee: no cambia ningún fichero.

## Non-Goals

- Registrar pagos o añadir cualquier orden `pago`. Tampoco se lee un campo `pagos` del fichero ni cambia su formato.
- Una orden `saldos` visible para el usuario.
- Un método voraz o aproximado, ni como respaldo para grupos grandes. Tampoco un límite de tamaño.
- Borrar gastos.

## Job Story

Cuando hemos anotado los gastos de un piso o de un viaje,
quiero ver quién tiene que pagar a quién y cuánto,
para dejar las cuentas a cero con el menor número de pagos.

## Users And Permissions

- Miembro del grupo, desde su terminal: puede liquidar cualquier grupo de la carpeta de datos. No hay cuentas ni permisos.

## Acceptance Scenarios

Todos se ejecutan a través de `ejecutar` con `CUENTAS_DIR` en una carpeta temporal.

### Scenario 1: cena con céntimos sobrantes

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos, y un gasto "Cena" de 10,00 € que paga Ana entre todos
When `liquidar "Piso Lavapiés"`
Then el código es 0 y la salida es exactamente:
```
Bea paga 3,33 € a Ana
Carlos paga 3,33 € a Ana
```

### Scenario 2: el método voraz no basta

Given el grupo "Viaje" con Ana, Bea, Carlos, Dani, Eva y Fede, y los gastos: Ana paga 3,00 € con participante Carlos, Bea paga 2,00 € con participante Dani, y Bea paga 2,00 € con participante Eva (saldos: Ana +3, Bea +4, Carlos −3, Dani −2, Eva −2, Fede 0)
When `liquidar "Viaje"`
Then el código es 0 y la salida es exactamente estas 3 líneas, sin ninguna línea para Fede:
```
Carlos paga 3,00 € a Ana
Dani paga 2,00 € a Bea
Eva paga 2,00 € a Bea
```

### Scenario 3: cuentas a cero

Given un grupo sin gastos, o con un solo gasto cuyo único participante es el propio pagador
When `liquidar "<grupo>"`
Then el código es 0 y la salida es exactamente `Las cuentas están a cero.`

### Scenario 4: nombre del grupo escrito de otra forma

Given el grupo "Piso Lavapiés"
When `liquidar "piso lavapies"`
Then se liquida ese grupo, con los nombres de los miembros como están guardados.

### Scenario 5: errores

- Grupo inexistente: código 1 y `No existe un grupo con el nombre "<nombre normalizado>".`
- Fichero ilegible: código 1 y `El grupo "<nombre>" no se puede leer: <detalle>.`, como en `gasto anotar`.
- Sin nombre: código 1, `Falta el nombre del grupo.` y la línea de uso.
- Argumento de más: código 1 y `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.` con la línea de uso.
- Cualquier opción `--x`: código 1 y `Opción desconocida: --x` con la línea de uso.

### Scenario 6: solo lectura

Given cualquier grupo con gastos
When `liquidar` se ejecuta dos veces
Then el fichero del grupo no cambia (mismo contenido byte a byte) y las dos salidas son idénticas.

## Repository Research

### Files Inspected

- `AGENTS.md`, `ARCHITECTURE.md`, `CONTEXT.md`, `docs/domain-model.md`, `docs/build-brief.md`, `docs/risks-and-open-questions.md`, `feature_list.json`. `PROGRESS.md` no existe.
- `src/cli.ts`: tabla `ORDENES` y ayuda generada a partir de ella.
- `src/ordenes/orden.ts`: `Orden`, `exito` y `fallo`.
- `src/ordenes/gasto-anotar.ts`: patrón de lectura del grupo, mensajes de error y `falloDeUso`.
- `src/ordenes/grupo-crear.ts`: patrón de "Sobra el argumento".
- `src/almacen.ts`: `leerGrupo` devuelve `leido`, `no-existe` o `ilegible`, y lee `gastos` como `[]` si no están.
- `src/dominio/gasto.ts`: `Gasto`, `GrupoConGastos`, `repartirIgual` y `compararNombres` (regla 13).
- `src/dominio/dinero.ts`: `formatearImporte` (`333` → `3,33 €`).
- `src/argumentos.ts`: `leerArgumentos(args, permitidas)`.
- `tests/gasto-anotar.test.ts`: patrón de tests con `mkdtempSync` y `cuentas(...)`.

### Existing Patterns To Follow

- Dominio puro en `src/dominio/`, sin Node. Las órdenes solo unen piezas y redactan mensajes.
- Importes en céntimos enteros. Para formatear se usa `formatearImporte`.
- El orden alfabético se calcula siempre con `compararNombres`.
- Los errores del usuario devuelven `codigo: 1`, no lanzan excepciones.

### Current Gaps

- No existe el cálculo de saldo ni el de liquidación.
- No existen pagos registrados: el saldo se calcula con `pagos = []`.

## Technical Approach

**Saldo** (`src/dominio/saldo.ts`):
- `interface PagoEntreMiembros { paga: string; recibe: string; centimos: number }` es el tipo que también usan los pagos propuestos.
- `calcularSaldos(grupo: GrupoConGastos, pagos: readonly PagoEntreMiembros[] = []): Saldo[]`, con `Saldo = { miembro: string; centimos: number }`. Sale un saldo por cada miembro del grupo, en el orden de `grupo.miembros`. Por cada gasto, el pagador suma el importe y cada participante resta su parte de `repartirIgual`. Por cada pago, quien paga suma y quien recibe resta (regla 8).

**Liquidación** (`src/dominio/liquidacion.ts`), `liquidar(saldos: readonly Saldo[]): PagoEntreMiembros[]`:
1. Si los saldos no suman 0, lanza `Error`. Es un fallo de programación, porque la regla 9 lo garantiza.
2. `v` = miembros con saldo ≠ 0, ordenados con `compararNombres`. Se trabaja con máscaras de bits sobre los índices de `v`.
3. `suma[m]` para toda máscara. `maxSubgrupos(m)` está memorizada para máscaras con `suma[m] = 0`: vale `0` si `m = 0`. Si no, es el máximo de `1 + maxSubgrupos(m ^ s)` entre los `s ⊆ m` que contienen el bit más bajo de `m` y tienen `suma[s] = 0`. El coste es O(3ⁿ), aceptado para grupos pequeños (ver riesgos).
4. Reconstrucción (regla 15): mientras quede `m ≠ 0`, se elige el `s` válido que da el máximo con **menos miembros**. A igual tamaño, gana el que tiene la lista de índices ordenada lexicográficamente menor. Ese `s` es un subgrupo.
5. Dentro de cada subgrupo: mientras quede alguien con saldo, el deudor con el saldo más negativo paga al acreedor con el saldo más positivo `min(-deudor, acreedor)`. Los empates se resuelven con `compararNombres`. Esto da `|s| − 1` pagos.
6. Orden final: `centimos` descendente, después `compararNombres(paga)` y después `compararNombres(recibe)`.

**Orden** (`src/ordenes/liquidar.ts`): `USO_LIQUIDAR = 'liquidar "<grupo>"'`. Usa `leerArgumentos(args, [])` y exactamente un posicional. Lee el grupo con los mismos mensajes que `gasto-anotar.ts`. Calcula `liquidar(calcularSaldos(grupo))`. Si la lista está vacía, devuelve `exito("Las cuentas están a cero.")`. Si no, una línea por pago (`${paga} paga ${formatearImporte(centimos)} a ${recibe}`) unidas con `\n`, sin salto de línea final. Nunca llama a `guardarGrupo`.

La lectura del grupo y `detalle(error)` se pueden copiar tal cual o extraer a un helper común en `src/ordenes/`. Lo que se elija, que no cambie los mensajes de `gasto anotar`.

## Expected File Changes

- `src/dominio/saldo.ts`: create. Contiene `Saldo`, `PagoEntreMiembros` y `calcularSaldos`.
- `src/dominio/liquidacion.ts`: create. Contiene `liquidar`.
- `src/ordenes/liquidar.ts`: create. Contiene la orden y `USO_LIQUIDAR`.
- `src/cli.ts`: modify. Fila `{ palabras: ["liquidar"], uso: USO_LIQUIDAR, descripcion: "propone los pagos que dejan las cuentas a cero" }`.
- `tests/saldo.test.ts`, `tests/liquidacion.test.ts` y `tests/liquidar.test.ts`: create.
- `ARCHITECTURE.md`: modify (ver abajo).

## Visual Design Impact

- UI involved: no. Es una CLI de texto.
- Design source: not applicable.
- New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: update. Añadir `saldo.ts` y `liquidacion.ts` a la lista de `src/dominio/`.
- `CONSTRAINTS.md`: not needed. Las reglas nuevas ya están en `docs/domain-model.md` (14-16).
- `AGENTS.md`: not needed. No cambia el flujo de trabajo.
- `CONTEXT.md` y `docs/domain-model.md`: not needed. Ya recogen Liquidación, Pago propuesto y las reglas 14-16.

## Implementation Plan

1. Saldo puro con sus tests.
2. Liquidación pura con sus tests, incluida la comparación con una búsqueda exhaustiva de referencia.
3. Orden `liquidar`, fila en `src/cli.ts` y tests a través de `ejecutar`.
4. `ARCHITECTURE.md`, typecheck y tests.

## Implementation Tasks

- [ ] `calcularSaldos` y su test: la cena de la regla 4 da Ana +666, Bea −333 y Carlos −333. Pagador fuera de los participantes. Gasto con un solo participante que es el pagador. Los saldos suman 0. Un pago de prueba mueve los dos saldos con el signo correcto.
- [ ] `liquidar` y su test: Scenario 1 y Scenario 2 a nivel de dominio. Lista vacía con todo a cero. Miembro con saldo 0 ausente. Empate de importe ordenado por quien paga. Lanza si los saldos no suman 0.
- [ ] Test de propiedad con un generador determinista (semilla fija, sin dependencias), con 2 a 7 miembros y saldos aleatorios que suman 0:
  - al aplicar los pagos, todos los saldos quedan a 0;
  - cada pago va de un saldo negativo a uno positivo y su importe es un entero mayor que 0;
  - el número de pagos es igual al mínimo de una referencia exhaustiva independiente escrita en el test, por ejemplo la búsqueda por todas las particiones.
- [ ] `src/ordenes/liquidar.ts` y la fila en `src/cli.ts`.
- [ ] `tests/liquidar.test.ts`: Scenarios 1-6 a través de `ejecutar`. Que `ayuda` incluya `liquidar "<grupo>"`.
- [ ] Actualizar `ARCHITECTURE.md`.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todo en verde, incluidos los tests que ya existían.
- Manual, con `CUENTAS_DIR` en una carpeta temporal (nunca `.cuentas/`): crear "Viaje" como en Scenario 2, anotar los 3 gastos y ejecutar `pnpm cuentas liquidar "Viaje"`. Deben salir las 3 líneas esperadas.
- No hay E2E persistente en el repo. Los tests a través de `ejecutar` cubren el flujo de la CLI, como manda `AGENTS.md`.

Code quality commands (de `AGENTS.md` y `docs/build-brief.md`):

- Lint: none for now (no hay linter).
- Format check: none for now.
- Type check: `pnpm typecheck`.
- Tests: `pnpm test`.

## Evidence To Capture

- La salida de `pnpm typecheck` y `pnpm test` (número de tests y de ficheros).
- La salida de la prueba manual de Scenario 2.
- Actualizar `status` en `feature_list.json` según el flujo del harness.

## Validator Checklist

- [ ] Implementation stays within this feature's scope: no hay órdenes `pago` ni `saldos`, ni cambios en el formato del fichero.
- [ ] Scenarios 1-6 pasan con la salida exacta.
- [ ] La liquidación es exacta: el test contra la referencia exhaustiva existe y pasa, y Scenario 2 da 3 líneas.
- [ ] Todo se calcula en céntimos enteros. `src/dominio/` no importa Node.
- [ ] `liquidar` no escribe ficheros.
- [ ] `ARCHITECTURE.md` lista los nuevos ficheros de dominio.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] Verification evidence is present and `feature_list.json` was updated correctly.
- [ ] No unrelated product behavior or extra feature work was added.
