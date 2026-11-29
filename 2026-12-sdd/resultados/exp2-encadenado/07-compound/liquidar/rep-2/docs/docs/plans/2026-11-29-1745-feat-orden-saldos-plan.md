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

- **Objective:** quien comparte gastos en un grupo ve, con una sola orden, cuánto le deben o cuánto debe cada miembro, empezando por quien más tiene a favor.
- **Means:** una orden de solo lectura `saldos "<grupo>"` que calcula los saldos con una función pura de dominio y los muestra ordenados (KTD1, KTD2).
- **Authority:** Product Contract (R-IDs) sobre Planning Contract; `docs/domain-model.md`, `ARCHITECTURE.md` y `AGENTS.md` sobre este plan cuando choquen.
- **Execution profile:** un solo PR. Lightweight: tres unidades en orden U1 → U2 → U3.
- **Stop conditions:** parar y preguntar si cumplir un requisito obliga a cambiar el formato de los ficheros de datos, a añadir dependencias de ejecución o a tocar la regla de reparto (`repartirIgual`).
- **Who finishes:** `ce-work` implementa y verifica. El commit y el PR los decide el usuario.

## Product Contract

### Summary

Añadir la orden `pnpm cuentas saldos "<grupo>"`, que muestra una línea por miembro con su nombre y su saldo con signo, ordenadas de mayor a menor saldo. La orden solo lee el grupo y no cambia nada.

### Problem Frame

La CLI ya guarda grupos y gastos (`grupo crear`, `gasto anotar`), pero no responde a la pregunta para la que existe: cómo van las cuentas de cada miembro. Hoy hay que sumar a mano lo que pagó cada uno y restar sus partes. El saldo está definido en la regla 8 de `docs/domain-model.md` y no se guarda (se recalcula siempre), así que falta tanto el cálculo como la forma de verlo.

### Requirements

**Cálculo**

- R1. El saldo de cada miembro es lo que pagó en gastos menos la suma de sus partes, con las partes calculadas por `repartirIgual` (reglas 4, 5 y 8). Todo en céntimos enteros (regla 1).
- R2. Los saldos de un grupo suman exactamente cero (regla 9).
- R3. Un grupo sin gastos da saldo cero a todos sus miembros.

**Salida**

- R4. La salida tiene una línea por miembro del grupo, con su nombre tal como está guardado y su saldo. No hay cabecera ni línea de total.
- R5. El saldo positivo lleva `+` delante (`+6,66 €`), el negativo `-` (`-3,33 €`) y el cero no lleva signo (`0,00 €`). Los importes usan el formato de `formatearImporte`.
- R6. Las líneas van de mayor a menor saldo. Con el mismo saldo, por orden alfabético sin distinguir mayúsculas ni tildes (regla 13).
- R7. Los nombres van alineados en una columna para que los importes se lean seguidos.

**Uso y errores**

- R8. La orden recibe exactamente un argumento posicional, el nombre del grupo, que se resuelve igual que en `gasto anotar` (sin distinguir mayúsculas, tildes ni espacios). No admite opciones.
- R9. Si falta el grupo, sobra un argumento o se pasa una opción, la orden falla con `codigo: 1`, un mensaje claro y la línea `Uso: pnpm cuentas saldos "<grupo>"`.
- R10. Si el grupo no existe o su fichero no se puede leer, la orden falla con los mismos mensajes que `gasto anotar`.
- R11. La orden no escribe ni crea ningún fichero, tampoco la carpeta de datos.
- R12. La ayuda (`pnpm cuentas ayuda`) incluye la orden con su uso y su descripción.

### Key Decisions

- **Importe con signo y orden de mayor a menor saldo.** Se ve primero a quién le deben más. Governs R5, R6. (session-settled: user-directed — chosen over el orden de creación de los miembros y sobre añadir "debe / le deben" a cada línea: el usuario eligió ver primero a quién le deben más)
- **Empate por orden alfabético de la regla 13.** Governs R6. (session-settled: user-directed — chosen over dejar el empate en el orden de creación: lo pidió el usuario al elegir el formato)
- **Los pagos quedan fuera hasta que existan.** El saldo solo cuenta gastos. Governs R1. (session-settled: user-approved — chosen over esperar a la feature de pagos: los pagos aún no se guardan en ningún sitio)
- **Cero sin signo, nombres en columna y sin línea de total.** La regla 9 se comprueba en los tests, no en la salida. Governs R4, R5, R7. (session-settled: user-approved — chosen over mostrar un total o un `+0,00 €`: no aportan nada a quien lee los saldos)
- **Mismos errores que `gasto anotar`.** Governs R10. (session-settled: user-approved — chosen over mensajes propios: un mismo problema debe leerse igual en todas las órdenes)

### Scope Boundaries

- Fuera: pagos (registrarlos y que cuenten en el saldo) y liquidación. Cuando exista la feature de pagos, tendrá que ampliar el cálculo de R1 según la regla 8.
- Fuera: salida en otros formatos (JSON, CSV) y opciones de filtrado u orden.
- No se cambia el formato de los ficheros de datos ni `src/almacen.ts`.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **El cálculo vive en un módulo nuevo `src/dominio/saldo.ts`, como función pura.** Recibe un `GrupoConGastos` y devuelve un saldo en céntimos por miembro. Reutiliza `repartirIgual` de `src/dominio/gasto.ts` para las partes, así que el reparto de céntimos sobrantes es el mismo que muestra `gasto anotar`. Sigue la regla de `ARCHITECTURE.md`: el dominio no importa Node ni otras capas. Covers R1, R2, R3.
- KTD2. **La ordenación también es dominio y vive en `src/dominio/saldo.ts`.** Es una regla del producto (R6) y se prueba sin la CLI. El desempate reutiliza `compararNombres` de `src/dominio/gasto.ts`, que ya implementa la regla 13. Covers R6.
- KTD3. **Leer el grupo y traducir `no-existe` / `ilegible` a mensajes se saca de `src/ordenes/gasto-anotar.ts` a un módulo compartido de `src/ordenes/`.** Así R10 se cumple por construcción: las dos órdenes usan el mismo código y no pueden divergir. El nuevo módulo devuelve el grupo leído o un `Resultado` de fallo con el texto actual, sin cambiarlo. El refactor no cambia el comportamiento de `gasto anotar`. Covers R10.
- KTD4. **El formato de línea se compone en la orden, no en `formatearImporte`.** La orden añade `+` a los saldos positivos sobre lo que devuelve `formatearImporte` (que ya pone `-` y deja el cero sin signo) y alinea con relleno. Los nombres se rellenan por la derecha hasta el más largo. Los importes se rellenan por la izquierda hasta el más ancho, para que las comas queden en la misma columna. Separador de dos espacios, como la tabla de `ayuda()` en `src/cli.ts`. `formatearImporte` no cambia porque `gasto anotar` depende de él. Covers R4, R5, R7.

### Assumptions

- La anchura de un nombre se mide con la longitud del texto normalizado en NFC, como lo guarda `normalizarNombre`. Con nombres de alfabeto latino, tildes incluidas, la columna queda alineada. Los caracteres anchos (emoji, CJK) pueden desalinearse y se aceptan.

---

## Implementation Units

### U1. Cálculo y orden de los saldos en el dominio

- **Goal:** función pura que da el saldo de cada miembro de un grupo y otra que los ordena según R6.
- **Requirements:** R1, R2, R3, R6. KTD1, KTD2.
- **Dependencies:** ninguna.
- **Files:**
  - crear `src/dominio/saldo.ts`
  - crear `tests/saldo.test.ts`
- **Approach:**
  1. Por cada gasto, sumar el importe al pagador y restar a cada participante su parte de `repartirIgual`.
  2. Devolver un saldo por miembro del grupo, también para los que no aparecen en ningún gasto (R3).
  3. Una función aparte ordena: saldo descendente y, en empate, `compararNombres`.
  4. La cabecera del fichero cita las reglas que implementa, como `src/dominio/gasto.ts`.
- **Patterns to follow:** `src/dominio/gasto.ts` (funciones puras, comentario de cabecera con reglas, `compararNombres`); `tests/gasto.test.ts`.
- **Test scenarios:**
  - Cena de 10,00 € que paga Ana entre Ana, Bea y Carlos: Ana +666, Bea -333, Carlos -333 (escenario de `docs/domain-model.md`).
  - Taxi de 20,00 € que paga Bea entre Bea y Carlos en un grupo de Ana, Bea y Carlos: Ana 0, Bea +1000, Carlos -1000.
  - Pagador que no participa: paga 30,00 € entre los otros dos y su saldo es +3000.
  - Gasto con un solo participante que es el propio pagador: ningún saldo cambia.
  - Grupo sin gastos: todos los miembros con saldo 0 (R3).
  - Varios gastos con céntimos sobrantes (por ejemplo 10,00 € entre tres y 10,02 € entre cuatro): los saldos suman exactamente 0 (R2).
  - Orden: saldos distintos salen de mayor a menor.
  - Empate: miembros `Bea`, `carlos` y `Ángel`, todos a 0, salen como `Ángel`, `Bea`, `carlos` (regla 13).
  - La función de cálculo no modifica el grupo que recibe.
- **Verification:** los tests de `tests/saldo.test.ts` pasan y `src/dominio/saldo.ts` no importa nada de fuera de `src/dominio/`.

### U2. Lectura compartida del grupo en las órdenes

- **Goal:** sacar de `gasto anotar` la lectura del grupo con sus mensajes de error para que `saldos` la reutilice.
- **Requirements:** R10. KTD3.
- **Dependencies:** ninguna.
- **Files:**
  - crear un módulo en `src/ordenes/` para la lectura (el nombre lo decide el implementador)
  - modificar `src/ordenes/gasto-anotar.ts`
  - test: `tests/gasto-anotar.test.ts`, sin cambios
- **Approach:**
  1. Mover el bloque que llama a `leerGrupo`, captura excepciones y traduce `no-existe` / `ilegible`, con su función `detalle`.
  2. Conservar el texto de los tres mensajes tal cual.
  3. `gasto anotar` pasa a llamar al módulo nuevo.
  4. `detalle` también se usa en el error de guardado de `gasto anotar`, así que el módulo nuevo la exporta o `gasto anotar` conserva su propia copia; lo decide el implementador.
- **Patterns to follow:** `src/ordenes/texto.ts` como ejemplo de módulo compartido entre órdenes; `exito` / `fallo` de `src/ordenes/orden.ts`.
- **Test expectation:** ninguno nuevo. Es un refactor sin cambio de comportamiento: los escenarios 8 (grupo que no existe, sin carpeta de datos) y los de fichero ilegible de `tests/gasto-anotar.test.ts` lo protegen y tienen que seguir pasando sin tocarlos. Esta capa detecta cualquier cambio en el texto de los mensajes, pero no si otra orden usa el módulo; eso lo prueba U3.
- **Verification:** `tests/gasto-anotar.test.ts` pasa sin cambios y `gasto-anotar.ts` ya no llama a `leerGrupo` directamente.

### U3. Orden `saldos` en la CLI

- **Goal:** la orden `saldos "<grupo>"` registrada en la tabla de órdenes, con su salida y sus errores.
- **Requirements:** R4, R5, R7, R8, R9, R10, R11, R12. KTD4. Las decisiones de formato y orden (R5, R6) son session-settled en Key Decisions.
- **Dependencies:** U1, U2.
- **Files:**
  - crear `src/ordenes/saldos.ts`
  - modificar `src/cli.ts`
  - modificar `ARCHITECTURE.md` (añadir `saldo.ts` a la lista de `src/dominio/`)
  - crear `tests/saldos.test.ts`
  - modificar `tests/cli.test.ts`
- **Approach:**
  1. Exportar `USO_SALDOS` (`saldos "<grupo>"`) y una función del tipo `Orden`, como `grupo-crear.ts`.
  2. Leer argumentos con `leerArgumentos(args, [])` para que rechace cualquier opción; validar que haya exactamente un posicional (R8, R9) con un `falloDeUso` local, como las otras órdenes.
  3. Leer el grupo con el módulo de U2, calcular y ordenar con U1, y componer las líneas según KTD4.
  4. Añadir la fila a `ORDENES` en `src/cli.ts` con la descripción "muestra el saldo de cada miembro".
- **Patterns to follow:** `src/ordenes/gasto-anotar.ts` y `src/ordenes/grupo-crear.ts` (forma de la orden, mensajes de uso); `tests/gasto-anotar.test.ts` (carpeta temporal en `CUENTAS_DIR`, helper `cuentas(...)`, comprobar que el fichero no cambia).
- **Test scenarios:** en `tests/saldos.test.ts`, a través de `ejecutar` y con una carpeta temporal. Esta capa prueba la orden de punta a punta salvo `src/main.ts`, que solo conecta con la terminal.
  - Piso Lavapiés (Ana, Bea, Carlos) con una cena de 10,00 € que paga Ana: `codigo: 0` y salida exacta de tres líneas, `Ana` `+6,66 €`, `Bea` `-3,33 €`, `Carlos` `-3,33 €`, con los nombres alineados.
  - Grupo recién creado sin gastos: todos a `0,00 €`, sin signo, por orden alfabético.
  - Alineación: con un miembro de nombre largo y saldos de distinta anchura (`+12,00 €` y `-6,00 €`), todos los importes acaban en la misma columna.
  - Orden mixto: después de dos gastos, las líneas salen de mayor a menor saldo y un empate sale por orden alfabético.
  - El nombre del grupo escrito como `piso lavapies` encuentra `Piso Lavapiés`.
  - Grupo que no existe: `codigo: 1` y `No existe un grupo con el nombre "Viaje a Oporto".`, sin crear la carpeta de datos (R10, R11).
  - Fichero de grupo con JSON roto: `codigo: 1` y el mismo mensaje `no se puede leer` que da `gasto anotar`.
  - Sin nombre de grupo, con un argumento de más o con una opción (`--orden x`): `codigo: 1`, mensaje claro y línea `Uso: pnpm cuentas saldos "<grupo>"`.
  - Después de ejecutar `saldos`, el fichero del grupo es idéntico byte a byte (R11).
  - En `tests/cli.test.ts`: la ayuda incluye `saldos "<grupo>"` con su descripción (R12).
- **Verification:** los tests nuevos pasan. `pnpm cuentas saldos "Piso Lavapiés"` con `CUENTAS_DIR` en una carpeta temporal muestra la salida esperada, y `pnpm cuentas ayuda` lista la orden.

---

## Verification Contract

| Comprobación | Qué prueba |
|---|---|
| `pnpm typecheck` | TypeScript estricto sin errores |
| `pnpm test` | Reglas de saldo (U1), refactor sin cambios (U2) y orden de punta a punta (U3) |
| `CUENTAS_DIR=$(mktemp -d) pnpm cuentas ...` | Prueba a mano: crear Piso Lavapiés, anotar la cena de 10,00 € y ejecutar `saldos`; nunca contra la `.cuentas/` del repo |
| `pnpm cuentas ayuda` | La orden aparece en la ayuda |

## Definition of Done

- R1–R12 se cumplen y cada uno tiene al menos un test que lo prueba.
- `pnpm typecheck` y `pnpm test` pasan, incluidos los tests de `gasto anotar` sin modificar.
- `ARCHITECTURE.md` menciona `saldo.ts` en la capa de dominio.
- No hay dependencias de ejecución nuevas ni cambios en `src/almacen.ts` ni en el formato de los ficheros de datos.
- Identificadores, mensajes y comentarios en español; se usa `Saldo` y `Miembro`, nunca "deuda" ni "usuario".
- No queda código de intentos abandonados ni ficheros sueltos en el diff.
