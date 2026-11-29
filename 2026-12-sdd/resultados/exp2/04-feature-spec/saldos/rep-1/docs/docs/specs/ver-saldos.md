# Feature Implementation Spec: Ver el saldo de cada miembro

## Source Feature

- `id`: ver-saldos
- `area`: CLI + dominio (saldos)
- `depends_on`: [] (ninguna)
- `status`: not_started (al planificar)
- `source`: `feature_list.json`

## Goal

Añadir la orden `saldos "<grupo>"` (`pnpm cuentas saldos "Piso Lavapiés"`) que lee el grupo y muestra el saldo de cada miembro: una línea por miembro con su nombre y su saldo en euros. El saldo se calcula cada vez en una función pura del dominio, en céntimos enteros, aplicando las reglas 8 y 9 de `docs/domain-model.md`. No se guarda nada.

Hoy el repo solo tiene gastos (no hay pagos ni borrado de gastos), así que el saldo de un miembro es lo que ha pagado en gastos menos sus partes. La función queda preparada para que una feature futura sume los pagos sin cambiar la orden.

## Non-Goals

- Registrar pagos (`pago registrar`) ni incluirlos en el fichero del grupo. No se añade el campo `pagos` al almacén.
- Calcular o mostrar la liquidación (pagos propuestos).
- Borrar gastos o filtrar gastos borrados (no existe el estado "borrado" en los datos actuales).
- Mostrar el detalle de gastos por miembro, textos como "le deben"/"debe", colores u opciones nuevas (`--json`, orden, etc.).
- Cambiar el formato de ficheros, `leerGrupo` o las órdenes existentes.

## Job Story

Cuando he anotado varios gastos en un grupo,
quiero ver de un vistazo el saldo de cada miembro,
para saber quién ha puesto de más y quién debe.

## Users And Permissions

- Cualquiera que ejecute la CLI con acceso a la carpeta de datos. No hay cuentas ni permisos: un `Miembro` es solo un nombre.

## Formato de salida (contrato)

```text
Saldos de "Piso Lavapiés":
  Ana     +6,66 €
  Bea     -3,33 €
  Carlos  -3,33 €
```

- Primera línea: `Saldos de "<nombre guardado del grupo>":`.
- Después, una línea por miembro, con el nombre tal como se guardó, ordenadas de mayor a menor saldo: primero a quien más le deben, al final quien más debe.
- Si dos miembros tienen el mismo saldo, van por orden alfabético sin distinguir mayúsculas ni tildes, como en la regla 13 (`compararNombres`). El orden en que se guardaron los miembros no influye.
- Cada línea: dos espacios, el nombre rellenado con espacios hasta el nombre más largo (`padEnd`), dos espacios y el saldo.
- Saldo con `formatearImporte`; si es positivo se antepone `+` (`+6,66 €`). Negativo: `-3,33 €`. Cero: `0,00 €` sin signo.
- Éxito: `codigo: 0`. Las líneas se unen con `\n`, sin salto final.

## Acceptance Scenarios

### Scenario 1: cena repartida entre todos (escenario de `docs/domain-model.md`)

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos y un gasto de 10,00 € pagado por Ana entre todos
When se ejecuta `saldos "Piso Lavapiés"`
Then la salida es exactamente el bloque del contrato de arriba y el código es 0.

### Scenario 2: grupo sin gastos, todos empatados a cero

Given "Viaje a Oporto" recién creado con `--miembros Bea,carlos,Ángel,Dani` (fichero sin campo `gastos`)
When se ejecuta `saldos "Viaje a Oporto"`
Then cada miembro sale con `0,00 €`, en el orden Ángel, Bea, carlos, Dani (alfabético sin tildes ni mayúsculas, no el guardado), y el código es 0.

### Scenario 2b: empate de saldo distinto de cero

Given un grupo creado con `--miembros Carlos,Bea,Ana` y una cena de 10,00 € pagada por Ana entre todos
When se ejecuta `saldos`
Then el orden es Ana `+6,66 €`, Bea `-3,33 €`, Carlos `-3,33 €`: Bea va antes que Carlos por el empate, aunque Carlos se guardó primero.

### Scenario 3: varios gastos, pagador que no participa y miembro que no participa

Given "Piso Lavapiés" con la cena anterior y un taxi de 20,00 € pagado por Bea solo entre Bea y Carlos
When se ejecuta `saldos "Piso Lavapiés"`
Then el orden es Bea `+6,67 €`, Ana `+6,66 €`, Carlos `-13,33 €` (Bea pasa delante de Ana por tener más saldo) y los saldos suman cero.

### Scenario 4: gasto de un solo participante que es el pagador

Given un gasto de 5,00 € pagado por Ana solo para Ana
When se ejecuta `saldos`
Then ningún saldo cambia por ese gasto.

### Scenario 5: nombre del grupo escrito de otra forma

Given "Piso Lavapiés" existe
When se ejecuta `saldos "piso lavapies"`
Then encuentra el grupo y la cabecera usa el nombre guardado `"Piso Lavapiés"`.

### Scenario 6: errores de uso y de datos (código 1, sin escribir ficheros)

- Sin nombre: `Falta el nombre del grupo.` + `\nUso: pnpm cuentas saldos "<grupo>"`.
- Dos posicionales: `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.` + línea de uso.
- Cualquier opción `--x`: `Opción desconocida: --x` + línea de uso (vía `leerArgumentos(args, [])`).
- Grupo inexistente: `No existe un grupo con el nombre "<nombre normalizado>".`
- Fichero roto: `El grupo "<nombre normalizado>" no se puede leer: <detalle>.` (mismos textos que `gasto anotar`).

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md`, `ARCHITECTURE.md`, `README.md`, `package.json`.
- `feature_list.json` — una sola feature; `PROGRESS.md` no existe.
- `src/cli.ts` — tabla `ORDENES`; la ayuda sale de ella. El emparejado por `palabras` admite una orden de una palabra (`["saldos"]`).
- `src/ordenes/gasto-anotar.ts` — patrón de lectura del grupo y mensajes de error a copiar.
- `src/ordenes/grupo-crear.ts`, `src/ordenes/orden.ts`, `src/ordenes/texto.ts`, `src/argumentos.ts`.
- `src/almacen.ts` — `leerGrupo` devuelve `GrupoConGastos` con `gastos: []` si falta el campo.
- `src/dominio/gasto.ts` — `repartirIgual`, tipos `Gasto`, `GrupoConGastos`.
- `src/dominio/dinero.ts` — `formatearImporte` ya admite negativos, no pone `+`.
- `tests/gasto-anotar.test.ts`, `tests/cli.test.ts`, `tests/gasto.test.ts` — estilo de tests (carpeta temporal con `mkdtempSync`, `ejecutar(args, { CUENTAS_DIR })`, `toEqual` sobre `{ codigo, salida }`).

### Existing Patterns To Follow

- Una orden por fichero en `src/ordenes/`, con `USO_<ORDEN>` exportado y `falloDeUso` que añade `\nUso: pnpm cuentas …`.
- Reglas en funciones puras de `src/dominio/`, sin imports de Node; comentario de cabecera que cita las reglas.
- Errores de usuario como `fallo(...)` con `codigo: 1`, nunca excepciones; `leerGrupo` se envuelve en `try/catch`.
- Tests de dominio directos y tests de orden a través de `ejecutar`.

### Current Gaps

- No hay pagos: la parte "más lo que ha pagado, menos lo que ha recibido" de la regla 8 no se puede aplicar todavía.
- `cli.test.ts` no tiene un test de que la ayuda liste `saldos`.

## Technical Approach

1. **Dominio** — nuevo `src/dominio/saldo.ts`:
   - `export interface Saldo { miembro: string; centimos: number }`.
   - `export function calcularSaldos(grupo: GrupoConGastos): Saldo[]`: parte de 0 por cada miembro; por cada gasto suma `importeCentimos` al pagador y resta cada parte de `repartirIgual(importe, participantes)` a su participante. Devuelve un `Saldo` por miembro ordenado por `centimos` de mayor a menor y, si empatan, con `compararNombres` de `src/dominio/gasto.ts` (regla 13). El orden es parte del dominio, así que se prueba en los tests de `calcularSaldos`; la orden solo pinta la lista tal como llega. Solo enteros; la suma es 0 por construcción (regla 5 ⇒ regla 9).
   - Comentario de cabecera: reglas 8 y 9; nota de que los pagos se sumarán cuando existan.
2. **Orden** — nuevo `src/ordenes/saldos.ts`:
   - `export const USO_SALDOS = 'saldos "<grupo>"'`.
   - `saldos(args, contexto)`: `leerArgumentos(args, [])`, valida un único posicional, lee el grupo con los mismos casos y textos que `gasto-anotar.ts`, llama a `calcularSaldos` y redacta la salida del contrato. El `+` y el relleno se hacen aquí (es presentación).
3. **CLI** — fila en `ORDENES` de `src/cli.ts`: `palabras: ["saldos"]`, `uso: USO_SALDOS`, `descripcion: "muestra el saldo de cada miembro"`.

No se toca `almacen.ts`. Duplicar el pequeño bloque de lectura de grupo de `gasto-anotar.ts` es aceptable; extraerlo a un helper común en `src/ordenes/` también, si no cambia mensajes ni comportamiento de `gasto anotar`.

## Expected File Changes

- `src/dominio/saldo.ts` — create; `calcularSaldos` y tipo `Saldo`.
- `src/ordenes/saldos.ts` — create; la orden.
- `src/cli.ts` — modify; fila nueva en `ORDENES`.
- `tests/saldo.test.ts` — create; tests de dominio.
- `tests/saldos.test.ts` — create; escenarios 1–6 vía `ejecutar`.
- `tests/cli.test.ts` — modify; la ayuda incluye `saldos "<grupo>"`.
- `ARCHITECTURE.md` — modify; ver abajo.

## Visual Design Impact

- UI involved: sí, solo texto de terminal.
- Design source: no hay `DESIGN.md`; el formato queda fijado en "Formato de salida (contrato)".
- New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: update — añadir `saldo.ts (cálculo de saldos)` en la lista de `src/dominio/` del diagrama de capas.
- `CONSTRAINTS.md`: not needed — no hay regla MUST nueva.
- `AGENTS.md`: not needed — no cambia el flujo de trabajo.
- `docs/domain-model.md` / `CONTEXT.md`: not needed — la regla 8 ya define el saldo.
- `README.md`: not needed.

## Implementation Plan

1. Escribir `calcularSaldos` con sus tests de dominio.
2. Escribir la orden `saldos` y registrarla en `src/cli.ts`.
3. Tests de la orden vía `ejecutar` y test de ayuda.
4. Actualizar `ARCHITECTURE.md`, `feature_list.json` y pasar la verificación.

## Implementation Tasks

- [ ] Crear `src/dominio/saldo.ts` con `Saldo` y `calcularSaldos`.
- [ ] `tests/saldo.test.ts`: grupo sin gastos → todo 0; cena 10,00 € → +666/-333/-333; cena + taxi → +666/+667/-1333; pagador único participante → 0; los saldos suman 0 con varios gastos de importes no divisibles; orden de mayor a menor saldo; empates por orden alfabético sin mayúsculas ni tildes e independiente del orden de `miembros`; no muta el grupo.
- [ ] Crear `src/ordenes/saldos.ts` con `USO_SALDOS` y `saldos`.
- [ ] Añadir la fila `saldos` en `ORDENES` de `src/cli.ts`.
- [ ] `tests/saldos.test.ts`: escenarios 1–6 (incluido 2b) con salida exacta y código; comprobar que el fichero del grupo no cambia tras `saldos`.
- [ ] `tests/cli.test.ts`: la ayuda contiene `saldos "<grupo>"`.
- [ ] Actualizar `ARCHITECTURE.md`.
- [ ] Ejecutar verificación; poner `ver-saldos` en `passing` en `feature_list.json` con la evidencia (no `accepted`: eso lo decide el validador).

## Verification Plan

- `pnpm typecheck` — sin errores.
- `pnpm test` — todos los tests pasan, incluidos los nuevos.
- Prueba a mano con carpeta temporal (nunca `.cuentas/` del repo):
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas saldos "Piso Lavapiés"          # todos 0,00 €
  pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10 --pagador Ana
  pnpm cuentas saldos "Piso Lavapiés"          # +6,66 / -3,33 / -3,33
  pnpm cuentas saldos "No existe"; echo $?     # mensaje y 1
  pnpm cuentas ayuda                           # lista saldos
  ```
- No hay comando E2E persistente; los tests vía `ejecutar` son la cobertura de flujo que pide `AGENTS.md`.

Code quality commands (de `AGENTS.md`): `pnpm typecheck`, `pnpm test`. No hay lint ni formateador configurados.

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test` (número de tests).
- Salida de la prueba a mano del escenario 1.
- Nombres de los tests nuevos en `tests/saldo.test.ts` y `tests/saldos.test.ts`.

## Validator Checklist

- [ ] La salida coincide carácter a carácter con el contrato (cabecera, orden de mayor a menor saldo con empates alfabéticos, alineado, `+`, `0,00 €`).
- [ ] `calcularSaldos` es pura, está en `src/dominio/`, usa solo enteros y reutiliza `repartirIgual`.
- [ ] Los escenarios 1–6 (incluido 2b) tienen test y pasan; hay un test de que los saldos suman cero.
- [ ] `saldos` no escribe ni modifica ficheros.
- [ ] Los errores usan `codigo: 1` y los mismos textos que `gasto anotar` para grupo inexistente o ilegible.
- [ ] No se añadieron pagos, liquidación, borrado ni opciones nuevas.
- [ ] Términos del glosario (`Miembro`, `Saldo`), todo en español.
- [ ] `ARCHITECTURE.md` actualizado; `feature_list.json` actualizado (no existe `PROGRESS.md`: no hace falta crearlo).
- [ ] `pnpm typecheck` y `pnpm test` pasan.
