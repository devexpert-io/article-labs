# Feature Implementation Spec: Liquidar con la lista más corta de pagos

## Source Feature

- `id`: liquidar
- `area`: dominio (saldos y liquidación) + CLI (orden `liquidar`)
- `depends_on`: [] (ninguna)
- `status`: not_started en el momento de planificar
- `source`: `feature_list.json`

## Goal

Añadir la orden `pnpm cuentas liquidar "<grupo>"`. Calcula el saldo de cada Miembro a partir de los gastos del grupo (regla 8) y propone la **Liquidación**: la lista con el **menor número** de pagos propuestos que deja todos los saldos a cero (regla 10). Escribe una línea por pago propuesto con el formato `Bea paga 3,33 € a Ana`.

Calcular la liquidación no cambia nada: no se escribe ningún fichero.

## Non-Goals

- Registrar pagos (`pago registrar`) o guardar `pagos` en el fichero del grupo. Todavía no existen pagos en el repo (ver Current Gaps).
- Una orden `saldos` que muestre los saldos. Aquí solo se añade la función pura que los calcula.
- Borrar gastos (`gasto borrar`).
- Opciones de la orden (`--formato`, `--json`...). `liquidar` no acepta ninguna.
- Refactorizar `gasto-anotar.ts` o `almacen.ts` más allá de lo que haga falta para reutilizar código.
- Algoritmos aproximados (voraces) presentados como mínimos.

## Job Story

Cuando un grupo termina un viaje o un mes en el piso,
quiero saber quién tiene que pagar a quién y cuánto, con los menos pagos posibles,
para dejar las cuentas a cero con el mínimo número de transferencias.

## Users And Permissions

- Cualquier persona que ejecuta la CLI sobre la carpeta de datos. No hay cuentas ni permisos (ver `CONTEXT.md`: Miembro no es usuario).

## Acceptance Scenarios

Todos se prueban a través de `ejecutar` con `CUENTAS_DIR` apuntando a una carpeta temporal.

### Escenario 1: cena del modelo de dominio

Given el grupo "Cena" con Ana, Bea y Carlos y un gasto de 10,00 € que paga Ana entre los tres
When se ejecuta `liquidar Cena`
Then `codigo` es 0 y la salida es exactamente:
```
Bea paga 3,33 € a Ana
Carlos paga 3,33 € a Ana
```

### Escenario 2: el mínimo de verdad, no el voraz

Given el grupo "Viaje" con Ana, Bea, Carlos, Dani y Eva y estos gastos de un solo participante: Ana paga 4,00 € con participante Eva; Bea paga 3,00 € con participante Dani; Carlos paga 2,00 € con participante Dani (saldos: Ana +4, Bea +3, Carlos +2, Dani −5, Eva −4)
When se ejecuta `liquidar Viaje`
Then hay 3 pagos (el algoritmo voraz "el que más debe paga al que más le deben" da 4) y la salida es exactamente:
```
Eva paga 4,00 € a Ana
Dani paga 3,00 € a Bea
Dani paga 2,00 € a Carlos
```

### Escenario 3: cuentas ya a cero

Given un grupo sin gastos, o con gastos cuyos saldos son todos cero (p. ej. un gasto con un solo participante que es el propio pagador)
When se ejecuta `liquidar "<grupo>"`
Then no es un error: `codigo` es 0 y la salida es exactamente `Las cuentas están a cero.`

### Escenario 4: el nombre del grupo se resuelve como en el resto de órdenes

Given el grupo "Piso Lavapiés"
When se ejecuta `liquidar "piso lavapies"`
Then funciona igual que con el nombre exacto, y los mensajes usan los nombres tal como están guardados.

### Escenario 5: errores de uso

- Sin grupo: `liquidar` → `codigo` 1, `Falta el nombre del grupo.` seguido de `Uso: pnpm cuentas liquidar "<grupo>"`.
- Argumento de más: `liquidar Piso Lavapiés` (sin comillas) → `codigo` 1, `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.` más la línea de uso.
- Cualquier opción: `liquidar Piso --x 1` → `codigo` 1, `Opción desconocida: --x` más la línea de uso.

### Escenario 6: el grupo no existe o no se puede leer

- No existe: `codigo` 1, `No existe un grupo con el nombre "<nombre normalizado>".`. No se crea ni la carpeta ni ningún fichero.
- Fichero roto: `codigo` 1, `El grupo "<nombre normalizado>" no se puede leer: <detalle>.` (los mismos textos que `gasto anotar`).

### Escenario 7: no se escribe nada

Given cualquier grupo con gastos
When se ejecuta `liquidar` una o varias veces
Then el contenido del fichero del grupo es idéntico byte a byte al de antes.

### Escenario 8: propiedades de la liquidación (tests de dominio)

Para saldos generados al azar (con semilla fija) que suman cero, con hasta 7 miembros y saldo distinto de cero:
- cada pago propuesto tiene importe entero > 0 y va de un miembro con saldo negativo a otro distinto con saldo positivo;
- aplicar todos los pagos deja todos los saldos a cero;
- el número de pagos es igual al mínimo que da una búsqueda exhaustiva escrita en el propio test;
- la salida es determinista: mismos saldos, misma lista;
- la lista va ordenada de mayor a menor importe y, con el mismo importe, por quien paga en orden alfabético (`compararNombres`).

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `ARCHITECTURE.md`, `README.md`, `package.json`: convenciones, glosario, capas, comandos.
- `docs/domain-model.md`: reglas 1, 4, 8, 9, 10 y 13; escenarios "cena" y "liquidar y pagar"; caso "grupo sin gastos ni pagos".
- `feature_list.json`: una sola feature (`liquidar`), sin dependencias.
- `src/cli.ts`: tabla `ORDENES`; la ayuda sale de ella.
- `src/ordenes/gasto-anotar.ts`, `grupo-crear.ts`, `orden.ts`, `texto.ts`: forma de una orden, `falloDeUso`, mensajes de lectura de grupo.
- `src/almacen.ts`: `leerGrupo` (`leido` / `no-existe` / `ilegible`), `GrupoConGastos`; los ficheros no tienen `pagos`.
- `src/dominio/gasto.ts`: `repartirIgual`, `compararNombres`, `Gasto`, `GrupoConGastos`.
- `src/dominio/dinero.ts`: `formatearImporte(centimos)` → `"3,33 €"`.
- `tests/cli.test.ts`, `tests/gasto-anotar.test.ts`: patrón de tests con carpeta temporal y escenarios numerados.
- No existen: `PROGRESS.md`, `CONSTRAINTS.md`, `docs/specs/` (esta es la primera spec), ni comando E2E.

### Existing Patterns To Follow

- Una orden por fichero en `src/ordenes/`, con `export const USO_...` y `falloDeUso` que añade `Uso: pnpm cuentas ...`.
- Errores de usuario como `fallo(...)` (`codigo: 1`), nunca excepciones. Errores del sistema al leer se capturan y se convierten en mensaje (ver `gasto-anotar.ts`).
- Dominio puro en `src/dominio/`, sin importar Node ni otras capas.
- Orden alfabético con `compararNombres` (regla 13).
- Importes siempre en céntimos enteros; solo `formatearImporte` los convierte a texto.

### Current Gaps

- No hay cálculo de saldos. Hay que crearlo (función pura, sin orden propia).
- No hay pagos registrados: el saldo se calcula solo con los gastos. La regla 8 incluye pagos. La feature que los añada tendrá que ampliar `calcularSaldos`; esta spec no la adelanta.

## Technical Approach

1. **Saldos** (`src/dominio/saldo.ts`): `calcularSaldos(grupo: GrupoConGastos): Saldo[]`, con `Saldo = { miembro: string; centimos: number }`, uno por miembro en el orden de `grupo.miembros`. Por cada gasto: `+importeCentimos` al pagador y `−parte` a cada participante según `repartirIgual`. La suma es siempre 0 (regla 9).
2. **Liquidación** (`src/dominio/liquidacion.ts`): `liquidar(saldos: readonly Saldo[]): PagoPropuesto[]`, con `PagoPropuesto = { paga: string; recibe: string; centimos: number }`.
   - Descartar los saldos a cero. Si no queda ninguno, devolver `[]`.
   - Mínimo exacto: con `n` saldos no nulos, el mínimo de pagos es `n − k`, donde `k` es el máximo número de subconjuntos disjuntos que suman cero y cubren a todos. Calcular `k` con programación dinámica sobre máscaras de bits: `suma[m]` y `mejor[m] = max_i mejor[m sin i] + (suma[m] === 0 ? 1 : 0)`. Coste O(2ⁿ·n).
   - Reconstruir la partición en subconjuntos de suma cero. Dentro de cada subconjunto, saldar de forma voraz: el que más debe paga al que más le deben la cantidad menor de las dos; los empates se resuelven con `compararNombres`. Un subconjunto de `t` miembros da como mucho `t − 1` pagos, así que el total es `n − k`.
   - Ordenar los saldos de entrada con `compararNombres` antes de calcular, y ordenar el resultado de mayor a menor `centimos`. Con el mismo importe va primero el que paga antes por orden alfabético (`compararNombres` sobre `paga`). Si también coincide quien paga, se desempata por `recibe` con `compararNombres`, para que el resultado sea determinista.
   - Solo enteros; ningún cálculo con decimales.
3. **Orden** (`src/ordenes/liquidar.ts`): `USO_LIQUIDAR = 'liquidar "<grupo>"'`. `leerArgumentos(args, [])`, validar los posicionales (exactamente 1), leer el grupo con el mismo tratamiento de errores que `gasto-anotar.ts`, `calcularSaldos` → `liquidar`. Escribir una línea `${paga} paga ${formatearImporte(centimos)} a ${recibe}` por pago, unidas con `\n` y sin cabecera; si no hay pagos, `exito("Las cuentas están a cero.")` (`codigo` 0). Nunca llama a `guardarGrupo`.
4. **CLI**: fila `{ palabras: ["liquidar"], uso: USO_LIQUIDAR, descripcion: "propone la lista más corta de pagos para dejar las cuentas a cero", ejecutar: liquidarOrden }` en `ORDENES`, después de `gasto anotar`.

Rendimiento: el algoritmo exacto va bien para los grupos que se esperan (decenas de miembros como mucho, pocos con saldo no nulo). Un test comprueba que 16 saldos no nulos se liquidan en menos de 1 s. No se fija un límite de miembros: por encima de unos 22 saldos no nulos sería lento. Es un riesgo conocido, no un requisito de esta feature.

## Expected File Changes

- `src/dominio/saldo.ts`: crear; `Saldo`, `calcularSaldos`.
- `src/dominio/liquidacion.ts`: crear; `PagoPropuesto`, `liquidar`.
- `src/ordenes/liquidar.ts`: crear; orden y `USO_LIQUIDAR`.
- `src/cli.ts`: modificar; nueva fila en `ORDENES`.
- `tests/saldo.test.ts`: crear; reglas 8 y 9, escenario cena, pagador que no participa, gasto propio.
- `tests/liquidacion.test.ts`: crear; escenarios 2, 3 y 8 a nivel de dominio y el test de rendimiento.
- `tests/liquidar.test.ts`: crear; escenarios 1 a 7 a través de `ejecutar`.
- `tests/cli.test.ts`: modificar; la ayuda incluye `liquidar "<grupo>"`.
- `ARCHITECTURE.md`: modificar (ver más abajo).
- `feature_list.json`: el implementador cambia `status` según el flujo del arnés; no se toca nada más.

## Visual Design Impact

- UI involved: no (solo texto en la terminal; el formato de línea está fijado arriba).
- Design source: no aplica. New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: actualizar. Añadir `saldo.ts` y `liquidacion.ts` a la lista de `src/dominio/` en el diagrama de capas. Indicar que `liquidar` es una orden de solo lectura y que el saldo todavía no incluye pagos.
- `CONSTRAINTS.md`: no hace falta. No hay reglas nuevas aparte de las que ya están en `docs/domain-model.md`.
- `AGENTS.md`: no hace falta. No cambian ni el flujo ni los comandos.
- `docs/domain-model.md`: no hace falta. La regla 10 ya define el comportamiento. El criterio de desempate es un detalle de implementación y se documenta en el comentario de `liquidacion.ts`.
- `PROGRESS.md`: no existe. Si el flujo del arnés lo pide, el implementador lo crea con la evidencia; si no, la evidencia va en el resumen del implementador.

## Implementation Plan

1. Saldos: función pura y sus tests.
2. Liquidación: programación dinámica, reconstrucción, voraz por subconjunto, orden de salida; tests con oráculo exhaustivo.
3. Orden `liquidar` y su fila en la CLI; tests a través de `ejecutar`.
4. `ARCHITECTURE.md`, typecheck y tests.

## Implementation Tasks

- [ ] Crear `src/dominio/saldo.ts` con `calcularSaldos` usando `repartirIgual`.
- [ ] `tests/saldo.test.ts`: cena (Ana +666, Bea −333, Carlos −333), taxi sin Ana (Ana 0), pagador fuera de los participantes, gasto propio, la suma es 0.
- [ ] Crear `src/dominio/liquidacion.ts` con `liquidar` (programación dinámica + reconstrucción + voraz + orden determinista).
- [ ] `tests/liquidacion.test.ts`: escenario 2 (3 pagos exactos), saldos vacíos o a cero → `[]`, propiedades del escenario 8 con PRNG con semilla escrito en el test y oráculo exhaustivo, 16 saldos no nulos < 1 s, `liquidar` no muta su entrada.
- [ ] Crear `src/ordenes/liquidar.ts` según el Technical Approach.
- [ ] Añadir la fila a `ORDENES` en `src/cli.ts`.
- [ ] `tests/liquidar.test.ts`: escenarios 1 a 7, incluido que el fichero no cambia y que no se crea la carpeta cuando el grupo no existe.
- [ ] `tests/cli.test.ts`: la ayuda contiene `liquidar "<grupo>"`.
- [ ] Actualizar `ARCHITECTURE.md`.
- [ ] Ejecutar `pnpm typecheck` y `pnpm test`.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todos en verde, los nuevos y los anteriores.
- Prueba a mano con una carpeta temporal (nunca `.cuentas/` del repo):
  ```bash
  export CUENTAS_DIR="$(mktemp -d)"
  pnpm cuentas grupo crear Cena --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar Cena "Cena" --importe 10 --pagador Ana
  pnpm cuentas liquidar Cena      # Bea paga 3,33 € a Ana / Carlos paga 3,33 € a Ana
  pnpm cuentas ayuda              # incluye liquidar "<grupo>"
  ```
- E2E: el repo no tiene comando E2E persistente. `AGENTS.md` dice que la CLI se prueba a través de `ejecutar` sin lanzar procesos; los tests de `tests/liquidar.test.ts` cubren el flujo de punta a punta excepto `src/main.ts`.

Code quality commands (`AGENTS.md`, sección Verificación): `pnpm typecheck`, `pnpm test`.

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test` (número de tests y ficheros).
- Salida de la prueba a mano de arriba.
- Nombres de los tests de los escenarios 2 y 8 (mínimo exacto frente al voraz).

## Validator Checklist

- [ ] Implementation stays within this feature's scope (no pagos, no `saldos`, no `gasto borrar`).
- [ ] Acceptance scenarios 1–8 pasan; las salidas de los escenarios 1, 2 y 3 coinciden carácter a carácter.
- [ ] Pagos ordenados de mayor a menor importe; con el mismo importe, por quien paga en orden alfabético.
- [ ] El número de pagos es el mínimo (oráculo exhaustivo), no el resultado de un voraz.
- [ ] Solo céntimos enteros en `saldo.ts` y `liquidacion.ts`; los dos son puros y no importan Node.
- [ ] `liquidar` no escribe ficheros.
- [ ] Verification evidence is present.
- [ ] E2E: no hay arnés; queda justificado arriba.
- [ ] `feature_list.json` actualizado según el flujo del arnés; `ARCHITECTURE.md` actualizado.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] Identificadores, mensajes y documentos en español, con los términos de `CONTEXT.md` (Miembro, Saldo, Pago propuesto).
