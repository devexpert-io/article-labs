---
title: Orden saldos - Plan
type: feat
date: 2026-11-29
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-plan-bootstrap
execution: code
---

# Orden saldos - Plan

## Goal Capsule

- **Objetivo:** cualquier miembro de un grupo puede ver de un vistazo cuánto le deben o cuánto debe cada uno, sin echar cuentas a mano.
- **Medio:** una función pura de dominio calcula y ordena los saldos (KTD1) y una orden `saldos` nueva los muestra (KTD3).
- **Autoridad:** los requisitos R1–R8 de este plan y las reglas de `docs/domain-model.md` mandan sobre las unidades. Las convenciones de `AGENTS.md` y `ARCHITECTURE.md` mandan sobre la forma del código.
- **Perfil de ejecución:** un solo PR con U1 y U2, en ese orden.
- **Condiciones de parada:** parar y preguntar si alguna regla de `docs/domain-model.md` contradice R1–R8, o si hiciera falta cambiar el formato del fichero de datos.
- **Quién termina:** `ce-work` o una persona implementa, verifica con el Verification Contract y entrega el PR.

## Product Contract

### Summary

Nueva orden `pnpm cuentas saldos "<grupo>"`. Muestra una línea por miembro con su nombre y su saldo con signo. Primero va quien más tiene a favor y al final quien más debe. Si dos miembros empatan, van por orden alfabético según la regla 13.

### Problem Frame

La CLI ya anota gastos, pero no dice cómo va el grupo. Para saber quién debe y cuánto, hay que sumar a mano las partes de cada gasto. El saldo (regla 8) es el dato que falta, y la liquidación también lo necesita más adelante.

### Requirements

**Cálculo**

- R1. El saldo de cada miembro es lo que pagó en gastos menos sus partes, con las partes calculadas según la regla 4. Se calcula siempre en céntimos enteros.
- R2. Los saldos de un grupo suman exactamente cero (regla 9).
- R3. Un grupo sin gastos muestra a todos sus miembros con saldo cero.

**Salida**

- R4. Hay una línea por miembro, con todos los miembros incluidos, también los que están a cero. Cada línea es el nombre tal como está guardado, un espacio y el saldo: `Ana +6,66 €`.
- R5. El saldo lleva signo: `+` si es positivo, `-` si es negativo y ninguno si es cero (`0,00 €`). El importe va con coma decimal y `€`, igual que en el resto de la CLI.
- R6. Las líneas van de mayor a menor saldo. Si dos saldos son iguales, van por orden alfabético sin distinguir mayúsculas ni tildes (regla 13).
- R7. La salida es solo las líneas de los miembros: no lleva cabecera, ni total, ni frases como "le deben" o "debe".

**Errores y ayuda**

- R8. El nombre del grupo se resuelve como en `gasto anotar` (sin distinguir mayúsculas ni tildes). Si falta el grupo, sobra un argumento, llega una opción desconocida o el grupo no existe o no se puede leer, la orden termina con código 1 y el mismo tipo de mensaje que `gasto anotar`. La orden sale en `pnpm cuentas ayuda`.

### Key Decisions

- **Orden por saldo, de mayor a menor, con desempate alfabético.** Gobierna R6. (session-settled: user-directed — chosen over el orden en que se creó el grupo y el orden alfabético: deja ver de un vistazo quién tiene que pagar)
- **Signo explícito y nada más que las líneas.** Gobierna R5 y R7. El signo sigue el escenario de `docs/domain-model.md` (`Ana +6,66 €`). Un total no aporta nada porque siempre es cero. (session-settled: user-approved — chosen over una cabecera, una línea de total y frases como "le deben" o "debe": el signo y el glosario ya lo dicen)
- **De momento el saldo solo sale de los gastos.** Gobierna R1. Los pagos todavía no existen. (session-settled: user-approved — chosen over esperar a que existan los pagos: la feature de pagos tendrá que añadirlos al saldo, como pide la regla 8)

### Scope Boundaries

- Los pagos y su efecto en el saldo quedan para la feature de pagos. Cuando exista, R1 se amplía con lo pagado y lo recibido (regla 8).
- La liquidación y los pagos propuestos no entran en este plan.
- Las columnas no se alinean: cada línea es nombre, espacio y saldo, como las partes que muestra `gasto anotar`. Se podría revisar si la salida cuesta de leer con nombres largos.
- La lectura del grupo y sus mensajes de error no se extraen a un módulo compartido con `gasto anotar` (ver KTD3). Si llega una tercera orden que lee grupos, entonces sí merece la pena extraerlos.

## Planning Contract

### Key Technical Decisions

- KTD1. **Una función pura nueva en `src/dominio/saldo.ts`.** Recibe un `GrupoConGastos` y devuelve la lista de `{ miembro, centimos }` ya ordenada según R6. Reutiliza `repartirIgual` y `compararNombres` de `src/dominio/gasto.ts`, para que las partes y el desempate sigan la misma regla que al anotar. El orden va en el dominio porque es una regla de producto, no de presentación, y así se prueba sin ficheros.
- KTD2. **El formato con signo es una función pura en `src/dominio/dinero.ts`, al lado de `formatearImporte`.** Antepone `+` a los positivos y deja igual los negativos y el cero, que ya formatea `formatearImporte`. `formatearImporte` no cambia, porque `gasto anotar` muestra importes sin signo.
- KTD3. **La orden `saldos` copia la estructura de `src/ordenes/gasto-anotar.ts`.** Llama a `leerArgumentos` sin opciones permitidas, valida los posicionales, llama a `leerGrupo` con los mismos tres casos de error y redacta la salida. Se repiten unas diez líneas de lectura y errores en lugar de sacarlas a un módulo compartido. Con dos órdenes, extraerlas obligaría a tocar `gasto anotar` y sus tests sin necesidad.

### Sequencing

U1 crea el cálculo y el formato. U2 conecta la orden con la CLI. U2 depende de U1.

## Implementation Units

### U1. Cálculo y formato de saldos en el dominio

- **Goal:** funciones puras que dan los saldos ordenados de un grupo y formatean un saldo con signo.
- **Requirements:** R1, R2, R3, R5, R6.
- **Dependencies:** ninguna.
- **Files:**
  - crear `src/dominio/saldo.ts`
  - modificar `src/dominio/dinero.ts`
  - crear `tests/saldo.test.ts`
  - modificar `tests/dinero.test.ts`
- **Approach:**
  1. Parte de un saldo 0 para cada miembro de `grupo.miembros`. Por cada gasto, suma su importe al pagador y resta a cada participante la parte que le da `repartirIgual` (KTD1).
  2. Ordena de mayor a menor céntimos y, si empatan, con `compararNombres` (R6).
  3. Añade a `dinero.ts` el formato con signo (KTD2).
- **Patterns to follow:** las funciones puras de `src/dominio/gasto.ts` y su cabecera, que cita las reglas que implementa. Los tests de `tests/gasto.test.ts`, que arman los grupos en memoria.
- **Test scenarios:**
  - Escenario del dominio: cena de 10,00 € que paga Ana entre Ana, Bea y Carlos. Da Ana +666, Bea -333 y Carlos -333, en ese orden.
  - Grupo sin gastos: todos los miembros a 0 y por orden alfabético (R3, R6).
  - Taxi de 20,00 € que paga Bea entre Bea y Carlos: Ana sigue a 0 (escenario del dominio).
  - Empate con tildes y mayúsculas: miembros `Bea`, `carlos` y `Ángel`, todos a 0, salen como `Ángel`, `Bea`, `carlos` (regla 13).
  - El pagador no participa: paga 30,00 € entre los otros dos y su saldo es +3000.
  - Gasto con un solo participante que además es el pagador: ningún saldo cambia.
  - Varios gastos con céntimos sobrantes y pagadores distintos: los saldos suman exactamente 0 (R2). Se recorren varios importes, como el bucle de `repartirIgual` en `tests/gasto.test.ts`.
  - Formato: 666 da `+6,66 €`, -333 da `-3,33 €` y 0 da `0,00 €` (R5).
- **Verification:** los tests de dominio pasan sin tocar ficheros y `pnpm typecheck` no da errores.

Estos tests encuentran fallos en el cálculo y en el orden. No encuentran fallos al leer los ficheros ni al conectar la orden: eso lo cubre U2.

### U2. Orden `saldos` en la CLI

- **Goal:** `pnpm cuentas saldos "<grupo>"` muestra los saldos según R4–R8.
- **Requirements:** R4, R7, R8, y R1–R6 de punta a punta.
- **Dependencies:** U1.
- **Files:**
  - crear `src/ordenes/saldos.ts`
  - modificar `src/cli.ts`
  - modificar `ARCHITECTURE.md`
  - crear `tests/saldos.test.ts`
  - modificar `tests/cli.test.ts`
- **Approach:**
  1. La orden sigue KTD3: lee el grupo, llama al cálculo de U1 y une las líneas `nombre saldo` con saltos de línea, sin nada más (R7).
  2. Añade una fila a `ORDENES` en `src/cli.ts` con las palabras `["saldos"]`, el uso `saldos "<grupo>"` y una descripción corta, por ejemplo "muestra el saldo de cada miembro".
  3. En `ARCHITECTURE.md`, añade `saldo.ts` a la lista de ficheros de `src/dominio/`.
- **Patterns to follow:** `src/ordenes/gasto-anotar.ts`, que tiene la lectura del grupo, `falloDeUso` con la línea de uso y `detalle(error)`. Para los tests, `tests/gasto-anotar.test.ts`: carpeta temporal en `CUENTAS_DIR` y grupos creados con `ejecutar`.
- **Test scenarios:**
  - Crear el grupo "Piso Lavapiés" con Ana, Bea y Carlos y anotar la cena de 10,00 € que paga Ana. `saldos "Piso Lavapiés"` devuelve código 0 y la salida exacta `Ana +6,66 €\nBea -3,33 €\nCarlos -3,33 €`.
  - Grupo recién creado: tres líneas a `0,00 €` en orden alfabético.
  - El grupo escrito como `piso lavapies` encuentra el grupo, y los nombres salen como están guardados (R8).
  - El orden cambia con los saldos: tras un gasto que paga Carlos, Carlos sale el primero.
  - Errores con código 1: falta el nombre del grupo, sobra un segundo argumento, llega una opción como `--miembros` o el grupo no existe. El mensaje es del mismo tipo que en `gasto anotar` y, cuando es un error de uso, incluye la línea `Uso: pnpm cuentas saldos "<grupo>"`.
  - Fichero del grupo con JSON roto: código 1 y un mensaje que dice que el grupo no se puede leer.
  - `saldos` no cambia el fichero del grupo: su contenido es igual antes y después.
  - En `tests/cli.test.ts`, la ayuda incluye `saldos` con su uso.
- **Verification:** los tests de la orden pasan a través de `ejecutar`. `pnpm cuentas ayuda` muestra la orden. Una prueba a mano con `CUENTAS_DIR` apuntando a una carpeta temporal muestra los saldos del escenario de la cena.

Estos tests encuentran fallos de lectura de argumentos, de lectura del fichero y de formato de la salida. No pasan por `src/main.ts`, que es la única capa que no se prueba, según `ARCHITECTURE.md`.

## Verification Contract

| Comprobación | Cuándo | Qué demuestra |
|---|---|---|
| `pnpm typecheck` | Después de U1 y de U2 | El tipado estricto se mantiene |
| `pnpm test` | Después de U1 y de U2 | R1–R8 y que los tests de antes siguen pasando |
| `pnpm cuentas ayuda` y `pnpm cuentas saldos "<grupo>"` con `CUENTAS_DIR` en una carpeta temporal | Al terminar U2 | La orden funciona de punta a punta y nunca toca la `.cuentas/` del repo |

## Definition of Done

- R1–R8 están cubiertos por los tests de U1 y U2, y `pnpm typecheck` y `pnpm test` pasan.
- No se añaden dependencias de ejecución. Los identificadores, los mensajes y los documentos están en español y usan el glosario de `CONTEXT.md`: Miembro, Saldo, Gasto.
- `ARCHITECTURE.md` incluye `saldo.ts` entre los ficheros de `src/dominio/`.
- `gasto anotar` y `grupo crear` se comportan igual que antes.
- En el diff no queda código de intentos descartados ni ficheros de prueba sueltos.
