# Feature Implementation Spec: Ver el saldo de cada miembro

## Source Feature

- `id`: ver-saldos
- `area`: CLI + dominio (saldos)
- `depends_on`: [] (usa `grupo crear` y `gasto anotar`, que ya están en el código)
- `status`: not_started (spec aprobada el 2026-11-29)
- `source`: `feature_list.json`

## Goal

Añadir la orden `saldos "<grupo>"` (`pnpm cuentas saldos "Piso Lavapiés"`), que lee el grupo, calcula el saldo de cada miembro a partir de sus gastos y muestra una línea por miembro con su nombre y su saldo.

El saldo se calcula cada vez y no se guarda (domain-model, "Saldo"). Hoy el fichero del grupo solo tiene gastos, así que el saldo es lo que el miembro ha pagado en gastos menos sus partes (regla 8, sin el término de pagos).

## Non-Goals

- Registrar pagos o tenerlos en cuenta en el saldo. Todavía no existen ni en el dominio ni en el almacén. La feature que los añada ampliará `calcularSaldos`.
- Calcular o mostrar la liquidación (pagos propuestos).
- Borrar gastos. No existe un estado `borrado` en los datos y no hay que añadirlo.
- Cambiar el formato del fichero del grupo, `leerGrupo`, `grupo crear` o `gasto anotar`.
- Opciones de salida (`--json`, filtros por miembro, orden distinto).
- Refactorizar la lectura de grupo que ya hay en `gasto-anotar.ts`. Se repite el mismo patrón.

## Job Story

Cuando un grupo ya ha anotado varios gastos,
quiero ver de un vistazo cuánto le deben o debe cada miembro,
para saber quién tiene que poner dinero y quién tiene que recibirlo.

## Users And Permissions

- Cualquiera que ejecute la CLI con acceso a la carpeta de datos. No hay cuentas ni permisos (un `Miembro` es solo un nombre).

## Output Contract

Éxito (`codigo: 0`). La salida es exactamente esta, con los saltos de línea como `\n` y sin salto al final:

```text
Saldos de "Piso Lavapiés":
  Ana     +6,66 €
  Bea     -3,33 €
  Carlos  -3,33 €
```

- Cabecera `Saldos de "<nombre guardado del grupo>":`.
- Una línea por miembro, de mayor a menor saldo: primero el miembro al que más le deben y al final el que más debe. Si dos miembros tienen el mismo saldo, van por orden alfabético según la regla 13 (`compararNombres`: sin mayúsculas ni tildes). El orden en que se creó el grupo no cuenta.
- Cada línea lleva dos espacios, el nombre tal como está guardado rellenado con `padEnd` hasta el nombre más largo, dos espacios y el saldo.
- Saldo positivo con `+` delante. Negativo con el `-` de `formatearImporte`. Cero sin signo: `0,00 €`.
- No hay espacios al final de las líneas: el saldo va siempre al final.

## Acceptance Scenarios

### Scenario 1: cena del domain-model

Given el grupo "Piso Lavapiés" con Ana, Bea y Carlos
And un gasto "Cena" de 10,00 € pagado por Ana entre todos
When se ejecuta `saldos "Piso Lavapiés"`
Then la salida es la del Output Contract (Ana +6,66 €, Bea -3,33 €, Carlos -3,33 €) y `codigo` es 0

### Scenario 2: grupo sin gastos y empate en el saldo

Given el grupo "Cena" creado con `--miembros Carlos,ángel,Bea` y sin gastos (su fichero no tiene `gastos`)
When se ejecuta `saldos "Cena"`
Then los tres miembros salen con `0,00 €`, en orden alfabético según la regla 13 y no en el orden de creación. `codigo` es 0:

```text
Saldos de "Cena":
  ángel   0,00 €
  Bea     0,00 €
  Carlos  0,00 €
```

### Scenario 3: miembro que no participa y varios gastos

Given "Piso Lavapiés" con la cena del escenario 1 y un "Taxi" de 20,00 € que paga Bea entre Bea y Carlos
When se ejecuta `saldos "Piso Lavapiés"`
Then las líneas salen en este orden: Bea +6,67 €, Ana +6,66 € y Carlos -13,33 €. El taxi no cambia el saldo de Ana y los saldos suman cero (regla 9)

Comprobación: Bea paga 20,00 y le tocan 3,33 + 10,00 = 13,33, así que +6,67. Carlos tiene -3,33 - 10,00 = -13,33.

### Scenario 4: el nombre del grupo no distingue mayúsculas ni tildes

Given el grupo "Piso Lavapiés"
When se ejecuta `saldos "piso lavapies"`
Then funciona y la cabecera usa el nombre guardado: `Saldos de "Piso Lavapiés":`

### Scenario 5: errores

- Sin nombre de grupo: `codigo` 1, `Falta el nombre del grupo.` y debajo `Uso: pnpm cuentas saldos "<grupo>"`.
- Dos posicionales: `codigo` 1, `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.` más el uso.
- Una opción cualquiera (`--foo`): `codigo` 1, `Opción desconocida: --foo` más el uso (`leerArgumentos` con lista vacía).
- Grupo que no existe: `codigo` 1, `No existe un grupo con el nombre "<nombre normalizado>".`
- Fichero ilegible: `codigo` 1, `El grupo "<nombre normalizado>" no se puede leer: <detalle>.`
- En todos los casos de error, el fichero del grupo no cambia. `saldos` nunca escribe.

### Scenario 6: ayuda

When se ejecuta `ayuda`
Then aparece la fila `saldos "<grupo>"` con la descripción `muestra el saldo de cada miembro`

## Repository Research

### Files Inspected

- `AGENTS.md`, `CONTEXT.md`, `docs/domain-model.md`, `ARCHITECTURE.md`, `README.md`, `package.json`: convenciones, reglas 1, 8 y 9, capas y comandos.
- `src/cli.ts`: tabla `ORDENES` (de ahí sale la ayuda) y `ordenEscrita`.
- `src/ordenes/gasto-anotar.ts`: patrón de leer el grupo y de los mensajes `no-existe`, `ilegible` y fallo de uso.
- `src/ordenes/grupo-crear.ts`, `orden.ts`, `texto.ts`: `exito`, `fallo` y `Contexto`.
- `src/dominio/gasto.ts`: `GrupoConGastos`, `repartirIgual` y `Parte`.
- `src/dominio/dinero.ts`: `formatearImporte`, que ya admite negativos.
- `src/almacen.ts`: `leerGrupo`. Un fichero sin `gastos` se lee con la lista vacía.
- `tests/gasto-anotar.test.ts`, `tests/gasto.test.ts`, `tests/cli.test.ts`: patrón de carpeta temporal y helper `cuentas(...)`.
- No existen `PROGRESS.md`, `DESIGN.md`, `CONSTRAINTS.md` ni otros documentos de discovery.

### Existing Patterns To Follow

- Una orden por fichero en `src/ordenes/`, con una constante `USO_*` exportada y una fila en `ORDENES`.
- Las reglas en funciones puras en `src/dominio/`, sin importar Node.
- Céntimos enteros. Las partes salen siempre de `repartirIgual`, nunca de una división propia.
- Los errores del usuario devuelven `codigo: 1` con un mensaje. No se lanzan excepciones.
- Los tests de la CLI pasan por `ejecutar(args, { CUENTAS_DIR: <tmp> })`.

### Current Gaps

- No hay módulo de saldos en el dominio.
- No hay pagos. El término de pagos de la regla 8 queda pendiente para su feature.
- No existe `PROGRESS.md`.

## Technical Approach

1. **Dominio**: crear `src/dominio/saldo.ts` con:
   ```ts
   export interface Saldo { miembro: string; centimos: number }
   export function calcularSaldos(grupo: GrupoConGastos): Saldo[]
   ```
   Empieza con un mapa miembro → 0. Por cada gasto suma `importeCentimos` al pagador y resta cada parte de `repartirIgual(importeCentimos, participantes)`. Devuelve los saldos ordenados de mayor a menor `centimos`. Los empates se ordenan con `compararNombres` de `src/dominio/gasto.ts` (regla 13). Es pura y no cambia el grupo. Lleva un comentario que cite las reglas 8 y 9 y diga que los pagos se añadirán cuando existan.
2. **Orden**: crear `src/ordenes/saldos.ts` con `USO_SALDOS = 'saldos "<grupo>"'` y `saldos(args, contexto)`. Lee los argumentos con `leerArgumentos(args, [])`, valida los posicionales y lee el grupo con el mismo `try/catch` y los mismos mensajes que `gasto-anotar.ts`. Después llama a `calcularSaldos` y redacta la salida según el Output Contract. El formato con signo (`+`) es presentación y va en la orden, no en el dominio.
3. **CLI**: añadir `{ palabras: ["saldos"], uso: USO_SALDOS, descripcion: "muestra el saldo de cada miembro", ejecutar: saldos }` a `ORDENES`.

## Expected File Changes

- `src/dominio/saldo.ts`: create. `Saldo` y `calcularSaldos`.
- `src/ordenes/saldos.ts`: create. La orden.
- `src/cli.ts`: modify. Una fila en `ORDENES` y su import.
- `tests/saldo.test.ts`: create. Tests de dominio de `calcularSaldos`.
- `tests/saldos.test.ts`: create. Escenarios 1 a 5 a través de `ejecutar`.
- `tests/cli.test.ts`: modify. La ayuda incluye `saldos` (escenario 6).
- `ARCHITECTURE.md`: modify (ver abajo).

## Visual Design Impact

- UI involved: solo texto de terminal. El formato queda fijado en el Output Contract.
- Design source: not applicable (no hay `DESIGN.md`).
- New design artifact required: no.

## Durable Documentation Impact

- `ARCHITECTURE.md`: update. Añadir `saldo.ts (saldos)` en la lista de `src/dominio/` del diagrama de capas. No hay cambios de datos.
- `CONSTRAINTS.md`: not needed. No hay reglas nuevas de tipo MUST.
- `AGENTS.md`: not needed. El flujo de trabajo no cambia.
- `docs/domain-model.md` y `CONTEXT.md`: not needed. Las reglas 8 y 9 ya describen el saldo.
- `README.md`: not needed.

## Implementation Plan

1. Escribir `calcularSaldos` y sus tests de dominio.
2. Escribir la orden `saldos` y registrarla en `ORDENES`.
3. Escribir los tests de la CLI (escenarios 1 a 6).
4. Actualizar `ARCHITECTURE.md` y pasar la verificación.

## Implementation Tasks

- [ ] `tests/saldo.test.ts`: grupo sin gastos → todos 0. Cena del domain-model → +666, -333, -333. Pagador que no participa → +importe. Gasto de un solo participante que es el pagador → todos 0. Varios gastos con céntimos sobrantes → la suma es 0 (regla 9). Ordena de mayor a menor saldo y desempata por orden alfabético sin mayúsculas ni tildes (por ejemplo, `ángel` antes que `Bea`), sea cual sea el orden de `miembros`. No cambia el grupo que recibe.
- [ ] `src/dominio/saldo.ts` con `calcularSaldos` usando `repartirIgual`.
- [ ] `src/ordenes/saldos.ts` con `USO_SALDOS` y la orden.
- [ ] Fila en `ORDENES` de `src/cli.ts`.
- [ ] `tests/saldos.test.ts`: escenarios 1 a 5. Comparar `salida` exacta con `toEqual`. En los de error, comprobar que el fichero no cambia.
- [ ] `tests/cli.test.ts`: la ayuda incluye `saldos "<grupo>"`.
- [ ] `ARCHITECTURE.md`: añadir `saldo.ts` en la lista del dominio.
- [ ] `pnpm typecheck` y `pnpm test` en verde.

## Verification Plan

- `pnpm typecheck`: sin errores.
- `pnpm test`: todos en verde, también los tests que ya había.
- Prueba a mano en una carpeta temporal:
  ```bash
  export CUENTAS_DIR=$(mktemp -d)
  pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
  pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Ana
  pnpm cuentas saldos "Piso Lavapiés"
  pnpm cuentas saldos "No existe"; echo $?   # mensaje de error y 1
  ```
- No hay E2E aparte en el repo. Los tests a través de `ejecutar` son la cobertura de extremo a extremo que pide `ARCHITECTURE.md`.

Code quality commands: `pnpm typecheck` y `pnpm test` (sección Verificación de `AGENTS.md`). No hay lint ni format.

## Evidence To Capture

- Salida de `pnpm typecheck` y `pnpm test`, con los nombres de los tests nuevos.
- Salida de la prueba a mano de `saldos "Piso Lavapiés"`.
- Pasar `ver-saldos` a `passing` en `feature_list.json` con esa evidencia. `PROGRESS.md` no existe: crearlo solo si el flujo de trabajo lo pide.

## Validator Checklist

- [ ] Solo se ha añadido la orden `saldos` y su cálculo. Nada de pagos, liquidación ni borrado.
- [ ] `calcularSaldos` es pura, está en `src/dominio/`, trabaja en céntimos enteros y usa `repartirIgual`.
- [ ] La salida coincide carácter a carácter con el Output Contract (cabecera, orden de mayor a menor saldo con empates por la regla 13, alineación, `+`, `0,00 €`).
- [ ] Los escenarios 1 a 6 están cubiertos por tests y pasan.
- [ ] Hay un test de que los saldos suman cero con céntimos sobrantes (regla 9).
- [ ] `saldos` no escribe en la carpeta de datos.
- [ ] Los mensajes están en español y usan "Miembro" y "Saldo". Nunca "usuario" ni "deuda".
- [ ] `ARCHITECTURE.md` está actualizado.
- [ ] `pnpm typecheck` y `pnpm test` pasan.
