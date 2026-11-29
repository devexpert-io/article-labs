# Feature Implementation Spec: Ver el saldo de cada miembro

## Source Feature

- `id`: ver-saldos
- `area`: CLI / dominio (saldos)
- `depends_on`: []
- `status`: not_started (al planificar)
- `source`: `feature_list.json`

## Goal

Añadir la orden `saldos "<grupo>"`, por ejemplo `pnpm cuentas saldos "Piso Lavapiés"`. Muestra el saldo de cada miembro del grupo: una línea por miembro con su nombre y su saldo.

El saldo se calcula con la regla 8 de `docs/domain-model.md` a partir de los gastos guardados. Como los pagos todavía no existen, por ahora solo cuentan los gastos. El cálculo vive en una función pura de dominio que la feature de pagos y la futura liquidación podrán ampliar y reutilizar.

## Non-Goals

- Registrar pagos o contarlos en el saldo.
- Liquidación y pagos propuestos.
- Desglose del saldo gasto a gasto, filtrar por miembro o salida en JSON o CSV.
- Escribir en el fichero del grupo o cambiar su formato. `saldos` solo lee.
- Palabras como "debe" o "le deben" en la salida.

## Job Story

Cuando un miembro de un grupo ha anotado varios gastos,
quiero ver en una sola orden el saldo de cada miembro,
para saber a quién le deben y quién debe sin sumar a mano.

## Users And Permissions

- Quien ejecuta la CLI puede ver los saldos de cualquier grupo de su carpeta de datos (`CUENTAS_DIR` o `.cuentas/`). No hay cuentas ni permisos.

## Acceptance Scenarios

Todos se prueban con `ejecutar`, con `CUENTAS_DIR` apuntando a una carpeta temporal. La salida es el texto exacto, con las líneas separadas por `\n` y sin salto de línea al final, igual que en las demás órdenes.

### Escenario 1: salida de referencia (orden, signos, cero y alineación)

Given el grupo "Cena" con los miembros Ana, Bea, Carlos y Dani, y un gasto de 10,00 € que pagó Ana entre Ana, Bea y Carlos
When se ejecuta `saldos "Cena"`
Then `codigo` es 0 y `salida` es exactamente:

```text
Saldos de "Cena":
  Ana     +6,66 €
  Dani     0,00 €
  Bea     -3,33 €
  Carlos  -3,33 €
```

- Los saldos van de mayor a menor. Si dos miembros empatan, como Bea y Carlos, van por orden alfabético según la regla 13 (`compararNombres`).
- Un positivo lleva `+`. Cero sale como `0,00 €`, sin signo.
- Cada línea lleva dos espacios de sangría. El nombre se rellena por la derecha hasta el más largo del grupo, luego van dos espacios y el importe, alineado a la derecha al ancho del importe más largo.

### Escenario 2: grupo sin gastos

Given el grupo "Piso Lavapiés" con los miembros Bea, carlos y Ángel, y ningún gasto (el fichero no tiene `gastos`)
When se ejecuta `saldos "Piso Lavapiés"`
Then `codigo` es 0 y cada miembro sale con `0,00 €`, en orden alfabético según la regla 13: Ángel, Bea, carlos.

### Escenario 3: varios gastos, pagador que no participa y nombre escrito de otra forma

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos, y dos gastos:
- 10,00 € que pagó Carlos entre todos.
- 20,00 € que pagó Ana solo entre Bea y Carlos.

When se ejecuta `saldos "piso lavapies"`
Then la cabecera dice `Saldos de "Piso Lavapiés":`, con el nombre tal como está guardado. Los saldos son Ana +16,66 €, Carlos -3,33 € y Bea -13,33 €, en ese orden, y suman cero.

### Escenario 4: errores de uso

Cada caso devuelve `codigo: 1`. El mensaje termina con la línea `Uso: pnpm cuentas saldos "<grupo>"`.
- Sin argumentos: `Falta el nombre del grupo.`
- `saldos "Piso" "otro"`: `Sobra el argumento "otro". Si el nombre del grupo tiene espacios, escríbelo entre comillas.`
- `saldos "Piso" --importe 3`: `Opción desconocida: --importe`, que da `leerArgumentos` sin opciones permitidas.

### Escenario 5: el grupo no existe o no se puede leer

- Grupo inexistente: `{ codigo: 1, salida: 'No existe un grupo con el nombre "Viaje a Oporto".' }`, con el nombre normalizado igual que en `gasto anotar`.
- Fichero con JSON roto: `codigo: 1` y una salida que cumple `/^El grupo "Piso Lavapiés" no se puede leer: .+\.$/`.

### Escenario 6: solo lectura

Given un grupo con gastos
When se ejecuta `saldos`
Then el contenido del fichero del grupo es el mismo, byte a byte, antes y después.

### Escenario 7: ayuda

When se ejecuta `ayuda`
Then la salida contiene `saldos "<grupo>"` y una descripción, por ejemplo "muestra el saldo de cada miembro".

## Repository Research

### Files Inspected

- `AGENTS.md`, `ARCHITECTURE.md`, `CONTEXT.md`, `docs/domain-model.md`, `docs/build-brief.md`, `docs/risks-and-open-questions.md` — reglas, capas y decisiones de esta feature.
- `feature_list.json` — la entrada `ver-saldos`. `PROGRESS.md` no existe.
- `src/cli.ts` — la tabla `ORDENES` y la ayuda, que sale de esa tabla.
- `src/ordenes/gasto-anotar.ts` — patrón para leer el grupo, manejar errores y llamar a `falloDeUso`.
- `src/ordenes/orden.ts`, `src/argumentos.ts`, `src/ordenes/texto.ts` — los tipos `Orden`, `exito` y `fallo`, y `leerArgumentos`.
- `src/almacen.ts` — `leerGrupo` devuelve `leido`, `no-existe` o `ilegible`, y un fichero sin `gastos` se lee con la lista vacía.
- `src/dominio/gasto.ts` — `repartirIgual`, `compararNombres` y el tipo `GrupoConGastos`.
- `src/dominio/dinero.ts` — `formatearImporte`, que ya formatea negativos (`-3,34 €`) pero no pone `+`.
- `src/dominio/grupo.ts` — `normalizarNombre` y `claveDeNombre`.
- `tests/gasto-anotar.test.ts`, `tests/cli.test.ts` — cómo se usa la carpeta temporal y el helper `cuentas(...)`, y cómo se prueba la ayuda.

### Existing Patterns To Follow

- Una orden por fichero en `src/ordenes/`, con un `USO_*` exportado y una fila en `ORDENES`.
- Los errores del usuario se devuelven con `fallo(...)` y nunca se lanzan. Las excepciones de `leerGrupo` se capturan y se muestran como `no se puede leer: <detalle>.`
- El dominio es puro y no importa nada de Node. Los importes siempre van en céntimos enteros.
- Los tests de las órdenes usan `mkdtempSync` en `tmpdir()` y `ejecutar(args, { CUENTAS_DIR })`.

### Current Gaps

- No hay ninguna función de saldo, ni pagos en el modelo ni en el fichero.
- No hay E2E aparte: las pruebas con `ejecutar` son la cobertura de extremo a extremo que pide `AGENTS.md`.

## Technical Approach

1. **Dominio** (`src/dominio/saldo.ts`, nuevo):
   - Tipo: `export interface Saldo { miembro: string; centimos: number }`.
   - Función: `export function calcularSaldos(grupo: GrupoConGastos): Saldo[]`.
   - Empieza con cada miembro de `grupo.miembros` a 0.
   - Por cada gasto, suma `importeCentimos` al pagador y resta a cada participante su parte de `repartirIgual(importeCentimos, participantes)`.
   - Devuelve un saldo por miembro, ordenado de mayor a menor `centimos` y, si empatan, con `compararNombres`.
   - Un comentario indica que los pagos (regla 8) se sumarán aquí cuando existan.
2. **Orden** (`src/ordenes/saldos.ts`, nuevo):
   - Constante: `export const USO_SALDOS = 'saldos "<grupo>"'`.
   - `leerArgumentos(args, [])` y validación de los posicionales: exactamente uno.
   - Lectura y manejo de errores de `leerGrupo` igual que en `gasto-anotar.ts`.
   - Llamada a `calcularSaldos` y redacción del texto:
     - Signo: `+` delante de `formatearImporte` si `centimos > 0`.
     - Alineación: `padEnd` en el nombre y `padStart` en el importe, como en el escenario 1.
   - No llama a `guardarGrupo`.
3. **CLI** (`src/cli.ts`): una fila con `palabras: ["saldos"]`, `uso: USO_SALDOS` y `descripcion: "muestra el saldo de cada miembro"`.

Si el helper `detalle(error)` se repite, se puede dejar duplicado en la orden, igual que hoy. Moverlo a un módulo común es opcional y no forma parte del alcance.

## Expected File Changes

- `src/dominio/saldo.ts` — crear: `Saldo` y `calcularSaldos`.
- `src/ordenes/saldos.ts` — crear: la orden `saldos`.
- `src/cli.ts` — modificar: la fila nueva en `ORDENES`.
- `tests/saldo.test.ts` — crear: tests unitarios de `calcularSaldos`.
- `tests/saldos.test.ts` — crear: escenarios 1 a 6 a través de `ejecutar`.
- `tests/cli.test.ts` — modificar: el escenario 7 (la ayuda incluye `saldos "<grupo>"`).
- `ARCHITECTURE.md` — modificar: añadir `saldo.ts` a la lista de `src/dominio/`.

## Visual Design Impact

- UI involved: no, la salida es texto de CLI.
- Design source: no aplica. El formato de la salida está fijado en el escenario 1.
- New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: actualizar. Una sola línea en el diagrama de capas para nombrar `saldo.ts` (cálculo de saldos).
- `CONSTRAINTS.md`: no hace falta. No hay reglas MUST nuevas, y la de los céntimos ya está en `AGENTS.md`.
- `AGENTS.md`: no hace falta. No cambia el flujo de trabajo.
- `docs/domain-model.md`: no hace falta. La regla 8 ya cubre el cálculo, y el caso límite del miembro con saldo cero ya se añadió en la fase de descubrimiento.
- `README.md`: no hace falta.

## Implementation Plan

1. Escribir `tests/saldo.test.ts` e implementar `calcularSaldos` hasta que pase.
2. Escribir `tests/saldos.test.ts` e implementar `src/ordenes/saldos.ts`.
3. Registrar la orden en `src/cli.ts` y añadir el test de la ayuda.
4. Actualizar `ARCHITECTURE.md`.
5. Ejecutar `pnpm typecheck`, `pnpm test` y la prueba a mano.

## Implementation Tasks

- [ ] Tests de `calcularSaldos`:
  - La cena (+666, -333, -333).
  - Un pagador que no participa.
  - Un gasto con un solo participante, que es el propio pagador: todo queda a 0.
  - Un grupo sin gastos.
  - Un miembro sin gastos con saldo 0.
  - El orden con empates.
  - La suma es cero (regla 9) en todos los casos.
- [ ] Implementar `src/dominio/saldo.ts` sin importar nada de Node.
- [ ] Tests de la orden: escenarios 1 a 6, con la salida exacta.
- [ ] Implementar `src/ordenes/saldos.ts` con `USO_SALDOS`, la validación de los posicionales, la lectura del grupo y el formato.
- [ ] Añadir la fila en `ORDENES` de `src/cli.ts` y el test de la ayuda en `tests/cli.test.ts`.
- [ ] Actualizar `ARCHITECTURE.md`.
- [ ] Ejecutar la verificación y guardar la evidencia.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todos pasan, los existentes y los nuevos.
- A mano, con una carpeta temporal:
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Cena" --miembros Ana,Bea,Carlos,Dani
  pnpm cuentas gasto anotar "Cena" "Cena" --importe 10,00 --pagador Ana --participantes Ana,Bea,Carlos
  pnpm cuentas saldos "Cena"
  pnpm cuentas ayuda
  ```
  La salida de `saldos` es la del escenario 1 y la ayuda lista `saldos "<grupo>"`.
- No hay más E2E: las pruebas con `ejecutar` recorren argumentos, almacén y salida, que es la cobertura que fija `AGENTS.md`.

Code quality commands to run (from `AGENTS.md` and `docs/build-brief.md`):

- Lint: ninguno por ahora. El proyecto no tiene linter.
- Format check: ninguno por ahora.
- Type check: `pnpm typecheck`.
- Tests: `pnpm test`.

## Evidence To Capture

- La salida de `pnpm typecheck` y de `pnpm test`, con el número de tests.
- La salida a mano de `pnpm cuentas saldos "Cena"` con la carpeta temporal.
- Los nombres de los tests que cubren los escenarios 1 a 7 y la regla 9.

## Validator Checklist

- [ ] Implementation stays within this feature's scope: sin pagos ni liquidación, y sin escribir en el fichero.
- [ ] Los escenarios 1 a 7 pasan, y la salida del escenario 1 coincide carácter a carácter.
- [ ] `calcularSaldos` es pura, trabaja en céntimos enteros y está cubierta por un test de la regla 9.
- [ ] La orden sigue las capas de `ARCHITECTURE.md` y la ayuda sale de la tabla `ORDENES`.
- [ ] `ARCHITECTURE.md` nombra `saldo.ts`.
- [ ] Verification evidence is present.
- [ ] E2E aparte no es necesario: está justificado arriba y la cobertura con `ejecutar` existe.
- [ ] `feature_list.json` actualizado: el estado de `ver-saldos`. `PROGRESS.md` no existe en este repo.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] No unrelated product behavior or extra feature work was added.
