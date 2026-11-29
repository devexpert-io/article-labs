# Feature Implementation Spec: Ver el saldo de cada miembro

## Source Feature

- `id`: ver-saldos
- `area`: CLI / dominio (saldos)
- `depends_on`: []
- `status`: not_started
- `source`: `feature_list.json`
- Brief: `docs/build-brief.md` (aprobado), `docs/risks-and-open-questions.md`

## Goal

Añadir la orden `saldos "<grupo>"` (por ejemplo, `pnpm cuentas saldos "Piso Lavapiés"`). La orden muestra el saldo de cada miembro del grupo, una línea por miembro con su nombre y su saldo. El saldo se calcula con la regla 8 de `docs/domain-model.md`, en céntimos enteros, y los saldos suman cero (regla 9). La orden solo lee: no escribe nada en la carpeta de datos.

## Non-Goals

- Liquidación o pagos propuestos (regla 10).
- Registrar pagos o borrar gastos. Hoy no existen. Por eso, en esta feature el saldo es lo que ha pagado en gastos menos sus partes. Cuando lleguen esas features, ellas tendrán que ampliar el cálculo.
- Cabecera, total, nota para el grupo vacío, colores u opciones como `--json` o `--miembro`.
- Desglose de cada saldo por gasto.
- Cambiar el formato de los ficheros o de `leerGrupo`.

## Job Story

Cuando mi grupo ya tiene varios gastos anotados,
quiero ver de un vistazo cuánto le deben o cuánto debe cada miembro,
para saber cómo van las cuentas sin sumar las partes a mano.

## Users And Permissions

- Cualquiera que ejecute la CLI con acceso a la carpeta de datos puede ver los saldos de cualquier grupo. No hay cuentas ni permisos.

## Output Contract

- La salida tiene solo una línea por miembro, unidas con `\n`. No hay `\n` al final, igual que en las otras órdenes. No hay cabecera, ni total, ni notas.
- Cada línea es `nombre.padEnd(anchoMáximoDeNombre) + "  " + saldo`. El nombre se escribe como está guardado en el grupo.
- El saldo usa `formatearImporte`. Si es mayor que cero, lleva un `+` delante. Si es cero, sale `0,00 €` sin signo. Si es negativo, sale como lo da `formatearImporte` (`-3,33 €`).
- Las líneas van de mayor a menor saldo en céntimos. Si dos saldos son iguales, van por orden alfabético con `compararNombres` (regla 13).
- Los importes no se alinean a la derecha: solo se rellenan los nombres.

## Acceptance Scenarios

### Scenario 1: cena repartida entre todos

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos, y un gasto de 10,00 € que paga Ana entre todos
When se ejecuta `saldos "Piso Lavapiés"`
Then `codigo` es 0 y `salida` es exactamente `"Ana     +6,66 €\nBea     -3,33 €\nCarlos  -3,33 €"`

### Scenario 2: orden por saldo, no por nombre

Given ese grupo con la cena y además un taxi de 20,00 € que paga Carlos entre Bea y Carlos
When se ejecuta `saldos "Piso Lavapiés"`
Then las líneas son `Carlos  +6,67 €`, `Ana     +6,66 €` y `Bea     -13,33 €`, en ese orden
(Carlos: -3,33 + 20 - 10 = +6,67; Bea: -3,33 - 10 = -13,33; Ana: +6,66.)

### Scenario 3: empates por orden alfabético de la regla 13

Given el grupo "Viaje" con `Bea,carlos,Ángel` y un gasto de 9,00 € que paga Bea entre todos
When se ejecuta `saldos "Viaje"`
Then la salida es `"Bea     +6,00 €\nÁngel   -3,00 €\ncarlos  -3,00 €"`

### Scenario 4: grupo sin gastos

Given un grupo recién creado con Ana, Bea y Carlos (su fichero no tiene `gastos`)
When se ejecuta `saldos`
Then salen los tres por orden alfabético, cada uno con `0,00 €`: `"Ana     0,00 €\nBea     0,00 €\nCarlos  0,00 €"`

### Scenario 5: un miembro con saldo cero entre positivos y negativos

Given la cena de 10,00 € que paga Ana solo entre Ana y Bea, en el grupo de Ana, Bea y Carlos
When se ejecuta `saldos`
Then el orden es Ana `+5,00 €`, Carlos `0,00 €`, Bea `-5,00 €`

### Scenario 6: el nombre del grupo se compara como en la regla 11

Given el grupo "Piso Lavapiés"
When se ejecuta `saldos "piso lavapies"`
Then funciona igual que con el nombre exacto

### Scenario 7: errores de uso

When se ejecuta `saldos` sin argumentos, o `saldos "Piso Lavapiés" sobra`, o `saldos "Piso Lavapiés" --importe 1`
Then `codigo` es 1. La salida contiene, respectivamente, "Falta el nombre del grupo.", `Sobra el argumento "sobra".` (con la pista de las comillas, como en `grupo crear`) y "Opción desconocida: --importe". Siempre acaba en `\nUso: pnpm cuentas saldos "<grupo>"`.

### Scenario 8: el grupo no existe o no se puede leer

When el grupo no existe
Then `codigo` es 1, la salida es `No existe un grupo con el nombre "<nombre normalizado>".` y no se crea ningún fichero ni carpeta
When el fichero del grupo está roto (JSON inválido o datos imposibles)
Then `codigo` es 1 y la salida es `El grupo "<nombre>" no se puede leer: <detalle>.`

### Scenario 9: solo lee

Given un grupo con gastos
When se ejecuta `saldos`
Then el contenido del fichero del grupo es igual, byte a byte, al de antes

### Scenario 10: ayuda

When se ejecuta `ayuda`
Then aparece la línea de `saldos "<grupo>"` con una descripción como "muestra el saldo de cada miembro"

## Repository Research

### Files Inspected

- `AGENTS.md`, `ARCHITECTURE.md`, `CONTEXT.md`, `docs/domain-model.md`, `docs/build-brief.md`, `docs/risks-and-open-questions.md`, `feature_list.json`
- `src/cli.ts`: tabla `ORDENES`. Cada fila tiene `palabras`, `uso`, `descripcion` y `ejecutar`. Una orden de una sola palabra (`["saldos"]`) funciona sin cambios en `ejecutar` ni en `ordenEscrita`.
- `src/ordenes/gasto-anotar.ts`: el patrón a copiar para leer el grupo (`leerGrupo` con try/catch y los estados `no-existe`/`ilegible`), `falloDeUso` y `detalle`.
- `src/ordenes/grupo-crear.ts`: el mensaje de "Sobra el argumento".
- `src/ordenes/orden.ts`: `Orden`, `exito` y `fallo`.
- `src/almacen.ts`: `leerGrupo` devuelve `GrupoConGastos`, con `gastos: []` si el fichero no tiene ese campo.
- `src/dominio/gasto.ts`: `repartirIgual`, `compararNombres` y los tipos `Gasto`, `GrupoConGastos` y `Parte`.
- `src/dominio/dinero.ts`: `formatearImporte`, que ya admite negativos.
- `src/argumentos.ts`: `leerArgumentos(args, [])` rechaza cualquier opción.
- `tests/gasto-anotar.test.ts` y `tests/cli.test.ts`: tests con carpeta temporal en `CUENTAS_DIR`, una función `cuentas(...)` y comparaciones exactas con `toEqual`.

### Existing Patterns To Follow

- Las reglas van en funciones puras dentro de `src/dominio/`, sin importar Node. Los textos y el formato van en `src/ordenes/`.
- Los errores del usuario devuelven `fallo(...)` con `codigo: 1`, nunca una excepción.
- Los tests del dominio van en `tests/<modulo>.test.ts`. Los tests de la orden van en `tests/<orden>.test.ts` y pasan por `ejecutar`.

### Current Gaps

- No existe `PROGRESS.md`, y la skill lo menciona como entrada. No bloquea esta feature.
- Todavía no hay pagos ni borrado de gastos (ver Non-Goals).

## Technical Approach

1. **Dominio**: crear `src/dominio/saldo.ts` con
   `export interface Saldo { miembro: string; centimos: number }` y
   `export function calcularSaldos(grupo: GrupoConGastos): Saldo[]`.
   - Empezar todos los miembros de `grupo.miembros` a 0. Por cada gasto, sumar `importeCentimos` al pagador y restar a cada participante su parte según `repartirIgual`.
   - Devolver la lista ordenada por `centimos` de mayor a menor y, si hay empate, por `compararNombres`.
   - Todo con enteros: no se divide fuera de `repartirIgual`.
2. **Orden**: crear `src/ordenes/saldos.ts` con `USO_SALDOS = 'saldos "<grupo>"'` y `saldos: Orden`.
   - Validar con `leerArgumentos(args, [])`: hace falta exactamente un posicional.
   - Leer el grupo como en `gasto-anotar.ts`, llamar a `calcularSaldos` y dar el formato del Output Contract.
   - El `+` y la alineación van en una función local de la orden, por ejemplo `formatearSaldo`. No se cambia `formatearImporte`.
3. **CLI**: añadir una fila en `ORDENES` (`src/cli.ts`) con `palabras: ["saldos"]`, `uso: USO_SALDOS` y `descripcion: "muestra el saldo de cada miembro"`.

## Expected File Changes

- `src/dominio/saldo.ts`: crear; cálculo puro de las reglas 8 y 9 y el orden.
- `src/ordenes/saldos.ts`: crear; la orden y el formato.
- `src/cli.ts`: modificar; una fila en `ORDENES`.
- `tests/saldo.test.ts`: crear; tests del dominio.
- `tests/saldos.test.ts`: crear; escenarios 1 a 9 a través de `ejecutar`.
- `tests/cli.test.ts`: modificar; la ayuda incluye `saldos "<grupo>"` (escenario 10).
- `ARCHITECTURE.md`: modificar; añadir `saldo.ts` a la lista de `src/dominio/`.
- `feature_list.json`: modificar al terminar; `status` según el flujo del harness.

## Visual Design Impact

- UI involved: no. Es una salida de texto en la terminal, y su formato está en el Output Contract.
- Design source: no aplica. New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: actualizar. Hay que nombrar `saldo.ts` en la capa de dominio.
- `CONSTRAINTS.md`: no hace falta. No hay reglas nuevas de tipo MUST.
- `AGENTS.md`: no hace falta. El flujo de trabajo no cambia.
- `docs/domain-model.md` y `CONTEXT.md`: no hace falta. La regla 8 ya define el saldo.

## Implementation Plan

1. Dominio y sus tests (`calcularSaldos`).
2. Orden `saldos` y su fila en la CLI.
3. Tests de la orden y de la ayuda.
4. `ARCHITECTURE.md`, verificación y `feature_list.json`.

## Implementation Tasks

- [ ] Crear `src/dominio/saldo.ts` con `Saldo` y `calcularSaldos`.
- [ ] Tests en `tests/saldo.test.ts`: la cena (+666/-333/-333), el taxi con un miembro que no participa (su saldo no cambia), un pagador que no participa, un gasto de un solo participante que es el propio pagador (todo a 0), el grupo sin gastos, que los saldos suman 0 en todos los casos, el orden con empates (regla 13) y que no cambia el grupo que recibe.
- [ ] Crear `src/ordenes/saldos.ts` siguiendo el Output Contract y los errores de los escenarios 7 y 8.
- [ ] Añadir la fila en `ORDENES` de `src/cli.ts`.
- [ ] Tests en `tests/saldos.test.ts` para los escenarios 1 a 9, con `toEqual` sobre `{ codigo, salida }` cuando la salida sea exacta.
- [ ] Añadir a `tests/cli.test.ts` el escenario 10.
- [ ] Actualizar `ARCHITECTURE.md`.
- [ ] Ejecutar `pnpm typecheck` y `pnpm test`, y probar a mano con `CUENTAS_DIR` en una carpeta temporal.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todos pasan, los nuevos incluidos.
- Prueba a mano, nunca con la `.cuentas/` del repo:
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10 --pagador Ana
  pnpm cuentas saldos "Piso Lavapiés"   # Ana +6,66 € / Bea -3,33 € / Carlos -3,33 €
  pnpm cuentas ayuda                    # incluye saldos "<grupo>"
  ```
- E2E: el repo no tiene un comando E2E. Los tests a través de `ejecutar` son la cobertura de integración que pide `AGENTS.md`.

Comandos de calidad (`AGENTS.md`, Verificación): `pnpm typecheck` y `pnpm test`. No hay lint ni comprobación de formato (ver `docs/build-brief.md`).

## Evidence To Capture

- La salida de `pnpm typecheck` y `pnpm test`, con el número de tests.
- La salida de la prueba a mano de `saldos` y `ayuda`.

## Validator Checklist

- [ ] La salida del escenario 1 coincide carácter a carácter.
- [ ] El orden es por saldo de mayor a menor, y los empates van por la regla 13 (escenarios 2, 3 y 5).
- [ ] El signo `+` solo sale en los positivos, y el cero es `0,00 €`.
- [ ] El cálculo está en `src/dominio/` como función pura, sin decimales. El formato está en `src/ordenes/`.
- [ ] La orden no escribe ficheros (escenarios 8 y 9).
- [ ] Los errores devuelven `codigo: 1` con los mensajes del patrón que ya existe.
- [ ] `ARCHITECTURE.md` está actualizado. No se añadieron pagos, liquidación ni otras opciones.
- [ ] `pnpm typecheck` y `pnpm test` pasan. `feature_list.json` está actualizado.
