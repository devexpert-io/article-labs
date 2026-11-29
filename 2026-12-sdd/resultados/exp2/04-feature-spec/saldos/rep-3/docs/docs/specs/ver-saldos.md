# Feature Implementation Spec: Ver el saldo de cada miembro

## Source Feature

- `id`: ver-saldos
- `area`: CLI / dominio (saldos)
- `depends_on`: [] (ninguna)
- `status`: not_started (al planificar)
- `source`: `feature_list.json`

## Goal

Añadir la orden `saldos "<grupo>"` (`pnpm cuentas saldos "Piso Lavapiés"`), que lee el grupo guardado y muestra el saldo de cada miembro: una línea por miembro con su nombre y su saldo en euros. El saldo se calcula con la regla 8 de `docs/domain-model.md` en una función pura nueva del dominio, se prueba con tests y cumple la regla 9 (los saldos suman cero). La orden solo lee: no cambia ningún fichero.

## Non-Goals

- Registrar pagos (`Pago`) o borrar gastos: aún no existen en el código ni en el fichero del grupo. Esta feature solo cuenta gastos. La función de saldos debe quedar fácil de ampliar con pagos, pero no se añade ningún campo `pagos` ni se lee.
- Liquidación o pagos propuestos (regla 10).
- Opciones de la orden (`--formato`, filtros, orden distinto). `saldos` no acepta ninguna opción.
- Listar gastos o mostrar el detalle de cómo sale cada saldo.
- Refactorizar `gasto-anotar.ts` o `grupo-crear.ts` más allá de lo indicado en "Technical Approach".
- Cambiar el formato del fichero del grupo o `src/almacen.ts`.

## Job Story

Cuando he anotado varios gastos en un grupo,
quiero ver cuánto le deben o debe cada miembro,
para saber cómo están las cuentas antes de saldarlas.

## Users And Permissions

- Cualquier persona con acceso a la carpeta de datos: puede ver los saldos de cualquier grupo. No hay cuentas de usuario (ver `CONTEXT.md`, "Usuario" es un término rechazado).

## Formato De Salida (contrato)

```text
Saldos de "Piso Lavapiés":
Ana: +6,66 €
Bea: -3,33 €
Carlos: -3,33 €
```

- Primera línea: `Saldos de "<nombre guardado del grupo>":`. Después, exactamente una línea por miembro, `<miembro>: <saldo>`, separadas por `\n`, sin línea final vacía (como las demás órdenes, `main.ts` añade el salto).
- Miembros de mayor a menor saldo: primero a quien más le deben, al final quien más debe. Si dos miembros tienen el mismo saldo, van por orden alfabético sin distinguir mayúsculas ni tildes (regla 13, `compararNombres` de `src/dominio/gasto.ts`). El orden de creación del grupo no influye.
- Cada nombre sale tal como está guardado.
- Saldo con `formatearImporte` (`src/dominio/dinero.ts`). Positivo con `+` delante (`+6,66 €`), negativo con `-` (`-3,33 €`), cero sin signo (`0,00 €`).
- Código de salida 0.

## Acceptance Scenarios

### Scenario 1: escenario del modelo de dominio

Given el grupo "Piso Lavapiés" creado con `--miembros Carlos,Bea,Ana`
And un gasto de 10,00 € pagado por Ana entre todos
When se ejecuta `saldos "Piso Lavapiés"`
Then la salida es exactamente el ejemplo de "Formato De Salida" y el código es 0: Ana primero por tener el saldo mayor, y Bea antes que Carlos porque empatan a `-3,33 €`.

### Scenario 2: grupo sin gastos, todos empatados

Given el grupo "Viaje a Oporto" recién creado con `--miembros Bea,carlos,Ángel,Dani` (su fichero no tiene `gastos`)
When se ejecuta `saldos "Viaje a Oporto"`
Then el código es 0 y la salida es exactamente:

```text
Saldos de "Viaje a Oporto":
Ángel: 0,00 €
Bea: 0,00 €
carlos: 0,00 €
Dani: 0,00 €
```

### Scenario 3: varios gastos, pagador que no participa y miembro que no participa

Given "Piso Lavapiés" con Ana, Bea y Carlos
And la cena de 10,00 € que paga Ana entre todos
And un taxi de 20,00 € que paga Bea solo entre Bea y Carlos
When se ejecuta `saldos "Piso Lavapiés"`
Then la salida es exactamente:

```text
Saldos de "Piso Lavapiés":
Bea: +6,67 €
Ana: +6,66 €
Carlos: -13,33 €
```

Bea va antes que Ana porque tiene más saldo, aunque Ana va antes por orden alfabético y por orden de creación. Los saldos suman cero.

### Scenario 4: céntimos sobrantes y gasto de un solo participante

Given un gasto de 10,00 € con los céntimos repartidos según la regla 4 (Ana 3,34 €)
And un gasto cuyo único participante es su propio pagador
When se calculan los saldos
Then las partes salen de `repartirIgual` (no se recalcula el reparto a mano), el gasto de un solo participante pagado por él no cambia ningún saldo y los saldos suman cero.

### Scenario 5: el nombre del grupo se resuelve como en las demás órdenes

Given el grupo "Piso Lavapiés"
When se ejecuta `saldos "  piso lavapies "`
Then la salida usa el nombre guardado: `Saldos de "Piso Lavapiés":`.

### Scenario 6: errores de uso

When se ejecuta `saldos` sin nombre de grupo
Then sale `Falta el nombre del grupo.` seguido de `\nUso: pnpm cuentas saldos "<grupo>"` y código 1.
When se ejecuta `saldos "A" "B"`
Then sale `Sobra el argumento "B". Si el nombre tiene espacios, escríbelo entre comillas.` con el uso y código 1.
When se ejecuta `saldos "Piso Lavapiés" --importe 3`
Then sale `Opción desconocida: --importe` con el uso y código 1.

### Scenario 7: el grupo no existe o no se puede leer

When se ejecuta `saldos "Nadie"` y no existe ese grupo (con o sin carpeta de datos)
Then sale `No existe un grupo con el nombre "Nadie".`, código 1, y no se crea ni la carpeta ni ningún fichero.
Given un fichero de grupo con JSON roto o datos imposibles
When se ejecuta `saldos` sobre él
Then sale `El grupo "<nombre>" no se puede leer: <detalle>.` y código 1, sin lanzar.

### Scenario 8: solo lectura y ayuda

Given un grupo con gastos
When se ejecuta `saldos`
Then el fichero del grupo queda byte a byte igual.
When se ejecuta `ayuda`
Then aparece la fila `saldos "<grupo>"` con la descripción `muestra el saldo de cada miembro`.

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md`, `ARCHITECTURE.md`, `README.md`, `package.json`, `feature_list.json` — reglas, glosario, capas y comandos.
- `src/cli.ts` — tabla `ORDENES`, ayuda generada y `ordenEscrita` (ya admite órdenes de una palabra).
- `src/ordenes/gasto-anotar.ts` — patrón de orden que lee un grupo: `falloDeUso`, manejo de `no-existe` / `ilegible` / excepción, `detalle(error)`.
- `src/ordenes/grupo-crear.ts`, `src/ordenes/orden.ts`, `src/ordenes/texto.ts` — tipos `Orden`, `exito`, `fallo`.
- `src/almacen.ts` — `leerGrupo` devuelve `GrupoConGastos` validado; sin `gastos` → lista vacía.
- `src/dominio/gasto.ts` — `Gasto`, `GrupoConGastos`, `repartirIgual`.
- `src/dominio/dinero.ts` — `formatearImporte` (admite negativos, no pone `+`).
- `tests/gasto-anotar.test.ts`, `tests/cli.test.ts`, `tests/gasto.test.ts` — estilo de tests con `ejecutar` y carpeta temporal en `CUENTAS_DIR`.

No existen `PROGRESS.md`, `docs/specs/` (este es el primer spec), `CONSTRAINTS.md`, `DESIGN.md` ni `docs/adr/`.

### Existing Patterns To Follow

- Una orden por fichero en `src/ordenes/`, exportando `USO_<ORDEN>` y la función `Orden`; fila en `ORDENES` de `src/cli.ts`.
- Errores de usuario como `fallo(...)` (código 1), nunca excepciones. Errores de argumentos con el uso detrás.
- Reglas en funciones puras de `src/dominio/`, sin importar Node ni otras capas.
- Tests de dominio puros (`tests/gasto.test.ts`) y de orden vía `ejecutar` con `mkdtempSync` (`tests/gasto-anotar.test.ts`).

### Current Gaps

- No hay función de saldos ni modelo de `Pago`. El saldo hoy sale solo de gastos.
- No hay comando de E2E aparte; los tests de `ejecutar` hacen ese papel.

## Technical Approach

1. **Dominio** — crear `src/dominio/saldo.ts`:
   - `export interface Saldo { miembro: string; centimos: number }`.
   - `export function calcularSaldos(grupo: GrupoConGastos): Saldo[]`: empieza con 0 para cada miembro de `grupo.miembros`; por cada gasto suma `importeCentimos` al pagador y resta a cada participante su parte de `repartirIgual(importeCentimos, participantes)`. Devuelve los saldos ordenados de mayor a menor `centimos` y, si empatan, con `compararNombres(a.miembro, b.miembro)` (regla 13). Así el orden se prueba en el dominio y la orden solo redacta las líneas en el orden recibido. Solo enteros. No muta el grupo. Comentario de cabecera citando las reglas 8 y 9 y que los pagos se añadirán aquí cuando existan.
2. **Orden** — crear `src/ordenes/saldos.ts`:
   - `export const USO_SALDOS = 'saldos "<grupo>"'`.
   - `saldos(args, contexto)`: `leerArgumentos(args, [])`; validar exactamente un posicional (mensajes del escenario 6); leer el grupo con el mismo manejo de errores que `gasto-anotar.ts` (copiar sus tres ramas y mensajes); llamar a `calcularSaldos`; redactar la salida del contrato. El signo `+` lo pone la orden (`centimos > 0 ? "+" + formatearImporte(c) : formatearImporte(c)`), sin cambiar `formatearImporte`.
   - No llama a `guardarGrupo` ni escribe nada.
   - La duplicación de la lectura del grupo con `gasto-anotar.ts` es aceptable. Extraer un helper común queda fuera de alcance.
3. **CLI** — añadir en `ORDENES` (`src/cli.ts`) `{ palabras: ["saldos"], uso: USO_SALDOS, descripcion: "muestra el saldo de cada miembro", ejecutar: saldos }`, después de `gasto anotar`.

## Expected File Changes

- `src/dominio/saldo.ts` — create; `calcularSaldos` y tipo `Saldo`.
- `src/ordenes/saldos.ts` — create; la orden.
- `src/cli.ts` — modify; fila nueva en `ORDENES`.
- `tests/saldo.test.ts` — create; tests puros de `calcularSaldos`.
- `tests/saldos.test.ts` — create; escenarios 1–8 vía `ejecutar`.
- `tests/cli.test.ts` — modify; la ayuda incluye `saldos` con su uso.
- `ARCHITECTURE.md` — modify; ver abajo.

## Visual Design Impact

- UI involved: sí, solo texto de terminal.
- Design source: no aplica (no hay `DESIGN.md`); el formato está fijado en "Formato De Salida".
- New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: update — en el diagrama de capas, añadir `saldo.ts (saldos de los miembros)` a la lista de `src/dominio/`.
- `CONSTRAINTS.md`: not needed — no hay reglas nuevas de MUST/MUST NOT.
- `AGENTS.md`: not needed — no cambia el flujo de trabajo.
- `docs/domain-model.md` / `CONTEXT.md`: not needed — la regla 8 ya define el saldo.
- `README.md`: not needed.

## Implementation Plan

1. Escribir `tests/saldo.test.ts` y `src/dominio/saldo.ts` (dominio primero).
2. Escribir `src/ordenes/saldos.ts` y registrarla en `src/cli.ts`.
3. Escribir `tests/saldos.test.ts` y ampliar `tests/cli.test.ts`.
4. Actualizar `ARCHITECTURE.md`, ejecutar la verificación y actualizar `feature_list.json`.

## Implementation Tasks

- [ ] `calcularSaldos`: grupo sin gastos → todo 0; ejemplo cena (+666, -333, -333); cena + taxi (+666, +667, -1333); gasto de un solo participante que es el pagador → sin cambios; pagador fuera de los participantes; suma cero en varios grupos con céntimos sobrantes; no muta el grupo; orden de mayor a menor saldo, con empates por `compararNombres` (incluidos nombres con tilde y en minúscula) y sin depender del orden de `miembros`.
- [ ] Orden `saldos` con validación de argumentos y lectura del grupo.
- [ ] Fila en `ORDENES` y test de ayuda.
- [ ] Tests de `ejecutar` para los escenarios 1–8, incluida la comprobación de que el fichero no cambia y de que no se crea la carpeta de datos.
- [ ] Línea en `ARCHITECTURE.md`.
- [ ] `feature_list.json`: pasar `status` a `passing` con la evidencia (no `accepted`: eso lo decide el validador).

## Verification Plan

- `pnpm typecheck` — sin errores.
- `pnpm test` — todos los tests pasan, incluidos los nuevos.
- A mano, con una carpeta temporal:
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Ana
  pnpm cuentas saldos "Piso Lavapiés"   # salida del contrato, código 0
  pnpm cuentas saldos "Nadie"; echo $?  # mensaje de error, 1
  pnpm cuentas ayuda                    # incluye saldos
  ```
- E2E: no hay comando E2E persistente. Los tests vía `ejecutar` (`tests/saldos.test.ts`) cubren el flujo de la orden, que es la convención de `AGENTS.md`.

Code quality commands (de `AGENTS.md`): `pnpm typecheck` y `pnpm test`. No hay lint ni format definidos.

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test` (número de tests y ficheros).
- Salida de la prueba a mano de `saldos "Piso Lavapiés"`.
- Nombres de los tests nuevos, en `feature_list.json` (no existe `PROGRESS.md`; crearlo solo si el implementador lo necesita para notas de sesión).

## Validator Checklist

- [ ] Solo se añade la orden `saldos`; sin pagos, liquidación ni opciones nuevas.
- [ ] `calcularSaldos` es pura, está en `src/dominio/`, usa `repartirIgual` y solo enteros.
- [ ] La salida coincide carácter a carácter con el contrato (cabecera, `Miembro: ±importe`, cero sin signo, de mayor a menor saldo con empates por orden alfabético de la regla 13).
- [ ] Los escenarios 1–8 tienen test y pasan.
- [ ] Los saldos suman cero en los tests (regla 9).
- [ ] La orden no escribe ficheros ni crea la carpeta de datos.
- [ ] Mensajes en español y con los términos de `CONTEXT.md` (`Miembro`, `Saldo`; nunca "usuario" ni "deuda").
- [ ] `ARCHITECTURE.md` actualizado.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
- [ ] `feature_list.json` actualizado con evidencia; `src/almacen.ts` y el formato del fichero sin cambios.
