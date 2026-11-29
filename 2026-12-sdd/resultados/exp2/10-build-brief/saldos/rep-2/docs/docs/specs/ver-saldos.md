# Feature Implementation Spec: Ver el saldo de cada miembro

## Source Feature

- `id`: ver-saldos
- `area`: CLI / dominio (saldos)
- `depends_on`: []
- `status`: not_started al planificar
- `source`: `feature_list.json`

## Goal

Añadir la orden `pnpm cuentas saldos "<grupo>"`, que lee el grupo, calcula el Saldo de cada Miembro con los gastos anotados (reglas 8 y 9 de `docs/domain-model.md`) y muestra una línea por miembro con su nombre y su saldo con signo. La orden solo lee: no escribe nada en la carpeta de datos.

El formato de salida, el orden y los errores ya están decididos en `docs/build-brief.md` («MVP Slice»). Esta spec los convierte en contrato.

## Non-Goals

- Liquidación y pagos propuestos.
- Registrar pagos y ampliar el fichero con `pagos`. El cálculo sigue la regla 8 sin pagos; cuando existan, se añaden en otra feature.
- Borrar gastos.
- Opciones de la orden (`--json`, filtros, detalle por gasto). `saldos` no acepta ninguna opción.
- Cambiar el formato de `formatearImporte` ni la salida de las órdenes que ya existen.

## Job Story

Cuando el grupo ya ha anotado varios gastos,
quiero ver en una sola orden cuánto le deben o cuánto debe cada miembro,
para saber cómo van las cuentas sin calcular nada a mano.

## Users And Permissions

- Cualquier persona con acceso a la carpeta de datos puede ver los saldos de cualquier grupo. No hay cuentas de usuario ni permisos.

## Acceptance Scenarios

Todas se ejecutan a través de `ejecutar` con `CUENTAS_DIR` en una carpeta temporal. «Salida exacta» quiere decir comparar con `toEqual({ codigo, salida })`, sin `\n` al final, igual que en los tests que ya existen.

### Scenario 1: saldos ordenados y alineados

Given el grupo "Piso Lavapiés" con los miembros Ana, Bea y Carlos
And una "Cena" de 10,00 € pagada por Ana y repartida entre todos
And un "Taxi" de 6,00 € pagado por Ana y repartido entre Bea y Carlos
When se ejecuta `saldos "Piso Lavapiés"`
Then `codigo` es 0 y la salida es exactamente:

```text
Ana     +12,66 €
Bea      -6,33 €
Carlos   -6,33 €
```

(Bea y Carlos empatan y van por orden alfabético.)

### Scenario 2: escenario del modelo de dominio

Given el grupo con Ana, Bea y Carlos y solo la cena de 10,00 € pagada por Ana
When se ejecuta `saldos`
Then las líneas son `Ana     +6,66 €`, `Bea     -3,33 €` y `Carlos  -3,33 €`.

### Scenario 3: orden por saldo antes que por nombre, desempate con la regla 13

Given el grupo "Viaje" con los miembros Carlos, bea, Ángel y Dani, en ese orden
And un gasto de 8,00 € pagado por Dani entre todos (partes de 2,00 €)
When se ejecuta `saldos "Viaje"`
Then la salida es exactamente:

```text
Dani    +6,00 €
Ángel   -2,00 €
bea     -2,00 €
Carlos  -2,00 €
```

(«Ángel» va antes que «bea» y «Carlos», sin distinguir mayúsculas ni tildes, y los nombres salen tal como se guardaron.)

### Scenario 4: grupo sin gastos y saldo cero sin signo

Given un grupo recién creado con los miembros Bea y Ana
When se ejecuta `saldos`
Then la salida es `Ana  0,00 €\nBea  0,00 €`: todos los saldos son cero, van por orden alfabético y sin signo.

### Scenario 5: un miembro con saldo cero entre otros

Given Ana, Bea y Carlos, y un gasto de 4,00 € pagado por Ana entre Ana y Bea
When se ejecuta `saldos`
Then la salida es exactamente `Ana     +2,00 €\nCarlos   0,00 €\nBea     -2,00 €`.

### Scenario 6: el nombre del grupo se busca sin mayúsculas ni tildes

Given "Piso Lavapiés" con gastos
When se ejecuta `saldos "piso lavapies"`
Then la salida es la misma que con `saldos "Piso Lavapiés"`.

### Scenario 7: errores de uso

When se ejecuta `saldos` sin argumentos
Then `codigo` es 1 y la salida es `Falta el nombre del grupo.\nUso: pnpm cuentas saldos "<grupo>"`.

When se ejecuta `saldos "Piso" "Extra"`
Then `codigo` es 1 y la salida empieza por `Sobra el argumento "Extra". Si el nombre del grupo tiene espacios, escríbelo entre comillas.` y termina con la línea de uso.

When se ejecuta `saldos "Piso" --json`
Then `codigo` es 1 y la salida es `Opción desconocida: --json\nUso: pnpm cuentas saldos "<grupo>"`.

### Scenario 8: el grupo no existe o no se puede leer

When se ejecuta `saldos "  Casa   Playa "` y no existe ese grupo
Then `codigo` es 1 y la salida es `No existe un grupo con el nombre "Casa Playa".`

Given `piso-lavapies.json` con un contenido que no es JSON
When se ejecuta `saldos "Piso Lavapiés"`
Then `codigo` es 1 y la salida es `El grupo "Piso Lavapiés" no se puede leer: no es JSON válido.`

### Scenario 9: la orden no escribe nada y sale en la ayuda

Given un grupo con gastos
When se ejecuta `saldos`
Then el contenido de su fichero JSON es el mismo, byte a byte, antes y después
And `ayuda` incluye la línea de `saldos "<grupo>"` con su descripción.

## Repository Research

### Files Inspected

- `AGENTS.md`, `ARCHITECTURE.md`, `CONTEXT.md`, `docs/domain-model.md`, `docs/build-brief.md`, `docs/risks-and-open-questions.md`: reglas, capas y decisiones de salida.
- `feature_list.json`: la feature, su verificación y que no tiene dependencias. `PROGRESS.md` no existe.
- `src/cli.ts`: tabla `ORDENES`, ayuda generada y `ordenEscrita`.
- `src/ordenes/gasto-anotar.ts`: patrón de lectura del grupo, mensajes de error, `falloDeUso` y `detalle`.
- `src/ordenes/orden.ts`, `src/ordenes/texto.ts`: los tipos `Orden`, `exito` y `fallo`.
- `src/dominio/gasto.ts`: `GrupoConGastos`, `repartirIgual` (devuelve las partes en orden alfabético) y `compararNombres`.
- `src/dominio/dinero.ts`: `formatearImporte` (pone `-` en los negativos y nunca `+`).
- `src/dominio/grupo.ts`: `normalizarNombre` (NFC, recorta espacios) y `claveDeNombre`.
- `src/almacen.ts`: `leerGrupo` devuelve `leido`, `no-existe` o `ilegible`; un fichero sin `gastos` se lee con la lista vacía.
- `src/argumentos.ts`: `leerArgumentos(args, [])` rechaza cualquier opción.
- `tests/cli.test.ts`, `tests/gasto-anotar.test.ts`: tests con carpeta temporal (`mkdtempSync`) y `ejecutar(args, { CUENTAS_DIR })`.

### Existing Patterns To Follow

- Una orden por fichero en `src/ordenes/`, exportando `USO_<ORDEN>` y la función `Orden`, más una fila en `ORDENES`.
- Los errores devuelven `codigo: 1` y un mensaje, sin lanzar excepciones. Los errores de uso añaden `\nUso: pnpm cuentas <uso>`.
- `leerGrupo` va dentro de `try/catch`. Si lanza: `El grupo "<nombre tal cual>" no se puede leer: <mensaje>.`
- Funciones puras en `src/dominio/`, sin módulos de Node. Los importes se calculan en céntimos enteros.
- Los tests de dominio son ficheros `tests/<módulo>.test.ts` y los de las órdenes, `tests/<orden>.test.ts`.

### Current Gaps

- No hay cálculo de saldos ni ningún módulo `saldo`.
- No hay forma de formatear un importe con `+`.
- No hay pagos ni gastos borrados: el saldo es solo lo pagado en gastos menos las partes.

## Technical Approach

1. **Dominio (`src/dominio/saldo.ts`, nuevo y puro):**
   - `interface Saldo { miembro: string; centimos: number }`.
   - `calcularSaldos(grupo: GrupoConGastos): Saldo[]` arranca a 0 a todos los miembros. Por cada gasto suma `importeCentimos` al pagador y resta a cada participante la parte que le da `repartirIgual(importeCentimos, participantes)`. Devuelve un saldo por miembro, en el orden de `grupo.miembros`. Los nombres de los gastos ya son los guardados en `miembros` (lo valida `leerGrupo`), así que se puede usar un `Map` por nombre exacto.
   - `ordenarSaldos(saldos: readonly Saldo[]): Saldo[]` devuelve una copia ordenada de mayor a menor `centimos`, con empate por `compararNombres`. No modifica lo que recibe.
2. **Presentación (`src/ordenes/saldos.ts`, nuevo):**
   - `USO_SALDOS = 'saldos "<grupo>"'`.
   - `saldos(args, contexto)` llama a `leerArgumentos(args, [])` y comprueba los posicionales: 0 → «Falta el nombre del grupo.», más de 1 → «Sobra el argumento "<x>". Si el nombre del grupo tiene espacios, escríbelo entre comillas.». Después lee el grupo con los mismos mensajes que `gasto-anotar.ts`, calcula y ordena los saldos, y formatea.
   - El signo: `centimos > 0` → `"+" + formatearImporte(centimos)`; si no, `formatearImporte(centimos)`. El cero sale `0,00 €`.
   - Las columnas: `ancho = max(nombre.length)` y `anchoImporte = max(importe.length)`; cada línea es `nombre.padEnd(ancho) + "  " + importe.padStart(anchoImporte)`. Las líneas se unen con `\n`, sin salto al final. Los nombres ya están en NFC (`normalizarNombre`), así que `length` vale para los nombres con tilde que se escriben normalmente.
3. **CLI (`src/cli.ts`):** una fila `{ palabras: ["saldos"], uso: USO_SALDOS, descripcion: "muestra el saldo de cada miembro del grupo", ejecutar: saldos }` después de `gasto anotar`.

`falloDeUso` y `detalle` son privadas en cada orden. `grupo-crear.ts` y `gasto-anotar.ts` tienen su propia `falloDeUso`, así que `saldos.ts` define también las suyas, que son pequeñas. No hay que extraerlas a un módulo común en esta feature.

## Expected File Changes

- `src/dominio/saldo.ts`: crear; `Saldo`, `calcularSaldos` y `ordenarSaldos`.
- `src/ordenes/saldos.ts`: crear; la orden y el formato de salida.
- `src/cli.ts`: modificar; nueva fila en `ORDENES`.
- `tests/saldo.test.ts`: crear; tests de dominio.
- `tests/saldos.test.ts`: crear; los escenarios de la orden a través de `ejecutar`.
- `tests/cli.test.ts`: modificar; comprobar que la ayuda incluye `saldos "<grupo>"`.
- `ARCHITECTURE.md`: modificar; ver abajo.
- `feature_list.json`: el implementador pasa `status` a `passing` con la evidencia, sin marcarla `accepted`.

## Visual Design Impact

- UI involved: no (salida de texto en terminal).
- Design source: no aplica. El formato de las líneas está en `docs/build-brief.md` y en los escenarios de arriba.
- New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: actualizar. En el diagrama de capas, añadir `saldo.ts (cálculo de saldos)` a la lista de `src/dominio/`. No cambian ni las capas ni los datos.
- `CONSTRAINTS.md`: no hace falta; no hay reglas MUST nuevas.
- `AGENTS.md`: no hace falta; no cambia el flujo de trabajo.
- `CONTEXT.md` y `docs/domain-model.md`: no hace falta; Saldo y las reglas 8, 9 y 13 ya cubren la feature.
- `README.md`: no hace falta; la ayuda sale de la tabla.

## Implementation Plan

1. Escribir `tests/saldo.test.ts` y `src/dominio/saldo.ts` hasta que pasen.
2. Escribir `tests/saldos.test.ts` con los escenarios 1-9 y `src/ordenes/saldos.ts`.
3. Registrar la orden en `src/cli.ts` y ampliar `tests/cli.test.ts`.
4. Actualizar `ARCHITECTURE.md`, pasar `pnpm typecheck` y `pnpm test`, hacer la prueba a mano y actualizar `feature_list.json`.

## Implementation Tasks

- [ ] Tests de `calcularSaldos`: cena de 10,00 € (+666/-333/-333), pagador que no participa, un solo participante que es el pagador (todo a 0), grupo sin gastos (todo a 0), varios gastos con céntimos sobrantes que suman 0 (regla 9), y que el resultado sigue el orden de `miembros`.
- [ ] Tests de `ordenarSaldos`: de mayor a menor, empate por la regla 13 (`Ángel` < `bea` < `Carlos`) y que no modifica lo que recibe.
- [ ] Implementar `src/dominio/saldo.ts`.
- [ ] Implementar `src/ordenes/saldos.ts` con `USO_SALDOS`.
- [ ] Añadir la fila en `ORDENES` de `src/cli.ts`.
- [ ] `tests/saldos.test.ts` con los escenarios 1-9, con la salida exacta donde está indicada.
- [ ] Añadir la comprobación de `saldos "<grupo>"` en `ayuda` en `tests/cli.test.ts`.
- [ ] Actualizar `ARCHITECTURE.md`.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todos los tests pasan, los nuevos y los que ya había (incluido «trata como desconocidas gasto y gasto borrar»).
- Prueba a mano en una carpeta temporal, nunca en `.cuentas/` del repo:

  ```bash
  export CUENTAS_DIR="$(mktemp -d)"
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Ana
  pnpm cuentas gasto anotar "Piso Lavapiés" "Taxi" --importe 6,00 --pagador Ana --participantes Bea,Carlos
  pnpm cuentas saldos "Piso Lavapiés"
  pnpm cuentas ayuda
  ```

  Resultado esperado: la tabla del escenario 1 y la línea `saldos "<grupo>"` en la ayuda.
- No hay E2E aparte: la CLI se prueba a través de `ejecutar`, como dice `AGENTS.md`, y eso cubre todo el flujo visible.

Code quality commands (de `AGENTS.md` y `docs/build-brief.md`):

- Lint: none for now; no hay linter configurado.
- Format check: none for now; no hay formateador configurado.
- Type check: `pnpm typecheck`.
- Tests: `pnpm test`.

## Evidence To Capture

- La salida de `pnpm typecheck` y el resumen de `pnpm test` (número de tests y ficheros).
- La salida de la prueba a mano de `pnpm cuentas saldos "Piso Lavapiés"`.
- Los nombres de los tests nuevos de `tests/saldo.test.ts` y `tests/saldos.test.ts`.
- En `feature_list.json`: `status: "passing"` y una nota con la evidencia.

## Validator Checklist

- [ ] Implementation stays within this feature's scope: no hay pagos, ni liquidación, ni opciones nuevas.
- [ ] Acceptance scenarios 1-9 pass, con la salida exacta donde está indicada.
- [ ] `calcularSaldos` y `ordenarSaldos` son puras, están en `src/dominio/saldo.ts`, no importan Node, usan `repartirIgual` y calculan en céntimos enteros.
- [ ] La orden no escribe en la carpeta de datos (escenario 9).
- [ ] `ayuda` incluye `saldos "<grupo>"`.
- [ ] `ARCHITECTURE.md` menciona `saldo.ts`.
- [ ] Verification evidence is present.
- [ ] No E2E harness exists; la cobertura a través de `ejecutar` es suficiente según `AGENTS.md`.
- [ ] `feature_list.json` was updated correctly; `PROGRESS.md` does not exist and was not required.
- [ ] `pnpm typecheck` and `pnpm test` ran and passed.
- [ ] No unrelated product behavior or extra feature work was added.
