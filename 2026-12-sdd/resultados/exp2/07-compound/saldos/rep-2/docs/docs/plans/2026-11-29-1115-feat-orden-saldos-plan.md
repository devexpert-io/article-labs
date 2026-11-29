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

- **Objetivo:** cualquier miembro de un grupo ve en la terminal, de un vistazo, a quién le deben y quién debe, sin sumar los gastos a mano.
- **Medio:** una función pura del dominio que calcula los saldos y una orden `saldos` que solo lee el grupo y los muestra (KTD1, KTD3).
- **Jerarquía de autoridad:** `docs/domain-model.md` y `CONTEXT.md` > Product Contract (R-IDs y Key Decisions) > Key Technical Decisions > Implementation Units.
- **Condiciones de parada:** parar y preguntar si una regla de `docs/domain-model.md` contradice un R de este plan, o si el repo ya tiene pagos registrados cuando empiece la implementación (cambiaría R3).
- **Perfil de ejecución:** un solo PR, dos unidades en orden (U1 → U2). La implementación empieza solo cuando el usuario lo pida.

## Product Contract

### Summary

Nueva orden `pnpm cuentas saldos "<grupo>"`. Escribe una línea por miembro con su nombre y su saldo con signo, de mayor a menor saldo. Hoy el saldo sale solo de los gastos anotados, porque los pagos todavía no existen.

### Problem Frame

La CLI ya crea grupos y anota gastos, pero no dice cómo va cada miembro. El saldo (regla 8) no se guarda en ningún sitio, y ahora mismo la única forma de conocerlo es hacer las cuentas a mano con el fichero del grupo.

### Requirements

**La orden**

- R1. `pnpm cuentas saldos "<grupo>"` escribe una línea por cada miembro del grupo con su nombre, tal como está guardado, y su saldo. No escribe cabecera ni total.
- R2. La orden solo lee: no crea ni modifica ningún fichero de datos.
- R3. `ayuda` muestra la orden con su uso, `saldos "<grupo>"`.

**El saldo**

- R4. El saldo de un miembro es lo que ha pagado en gastos menos sus partes, repartidas con la regla 4 (regla 8 con los datos que existen hoy). Los saldos del grupo suman cero (regla 9).
- R5. Las líneas van de mayor a menor saldo. Si hay empate, van por orden alfabético según la regla 13, sin distinguir mayúsculas ni tildes.
- R6. Un saldo positivo se escribe con `+` (`+6,66 €`), uno negativo con `-` (`-3,33 €`) y el cero como `0,00 €`, sin signo.
- R7. Un grupo sin gastos muestra a todos sus miembros con `0,00 €`, por orden alfabético (empate de R5), y sin ningún mensaje especial.

**Errores**

- R8. La orden falla con código 1 y un mensaje claro en los mismos casos y con los mismos textos que `gasto anotar`. Si falta el nombre del grupo, sobra un argumento o hay una opción desconocida, el mensaje termina con la línea de uso. Si el grupo no existe o no se puede leer, el mensaje dice el nombre del grupo. `saldos` no acepta opciones.

### Key Decisions

- **De mayor a menor saldo, con empates por orden alfabético.** Gobierna R5 y R7. (session-settled: user-directed — elegido frente al orden alfabético puro y frente al orden en que se crearon los miembros: primero sale a quien más le deben, y el empate sigue la regla 13)
- **Signo explícito y cero sin signo.** Gobierna R6. (session-settled: user-approved — elegido frente a escribir solo el signo menos: es el formato del escenario de `docs/domain-model.md`)
- **Saldo solo con gastos hasta que existan los pagos.** Gobierna R4. (session-settled: user-approved — elegido frente a esperar a tener pagos: la orden es útil ya, y añadir pagos después no cambia su salida)
- **Solo las líneas de los miembros.** Gobierna R1. (session-settled: user-approved — elegido frente a añadir cabecera o una línea de total: la regla 9 se cubre con tests, no en pantalla)
- **Grupo sin gastos sin mensaje especial.** Gobierna R7. (session-settled: user-approved — elegido frente a avisar de que no hay gastos: todos los saldos a cero ya dicen lo mismo)
- **Los mismos errores que `gasto anotar`.** Gobierna R8. (session-settled: user-approved — elegido frente a mensajes propios: las órdenes se comportan igual)

### Acceptance Examples

- AE1. Cena repartida entre todos. Covers R1, R4, R6.
  - **Given:** el grupo "Piso Lavapiés" con Ana, Bea y Carlos, y un gasto "Cena" de 10,00 € que paga Ana entre los tres.
  - **When:** se ejecuta `saldos "Piso Lavapiés"`.
  - **Then:** la salida es exactamente `Ana +6,66 €`, `Bea -3,33 €` y `Carlos -3,33 €`, en ese orden y una por línea. El empate entre Bea y Carlos va por orden alfabético.
- AE2. El orden lo da el saldo, no el nombre. Covers R5.
  - **Given:** AE1 más un "Taxi" de 20,00 € que paga Bea solo entre Bea y Carlos.
  - **When:** se ejecuta `saldos "Piso Lavapiés"`.
  - **Then:** `Bea +6,67 €`, `Ana +6,66 €` y `Carlos -13,33 €`, en ese orden.
- AE3. Grupo sin gastos, con nombres que prueban la regla 13. Covers R5, R7.
  - **Given:** el grupo "Viaje a Oporto" con los miembros `Bea`, `carlos` y `Ángel`, sin gastos.
  - **When:** se ejecuta `saldos "Viaje a Oporto"`.
  - **Then:** `Ángel 0,00 €`, `Bea 0,00 €` y `carlos 0,00 €`, en ese orden.

### Scope Boundaries

- Fuera de este trabajo: pagos, liquidación y borrar gastos. No existen todavía y tienen sus propias órdenes.
- No se construye: columnas alineadas, salida en otro formato (`--json`) ni el saldo de un único miembro. Nadie lo ha pedido. Se añadiría si un usuario necesitara leer la salida con otro programa.

#### Deferred to Follow-Up Work

- Cuando exista `pago registrar`: el cálculo de U1 tiene que sumar lo pagado a otros miembros y restar lo recibido (regla 8 completa). La salida de `saldos` no cambia.
- Sacar a un helper común de `src/ordenes/` la lectura de un grupo con sus mensajes de "no existe" e "ilegible", que comparten `gasto anotar` y `saldos`. Hoy son dos copias pequeñas. Merece la pena cuando una tercera orden la necesite.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **El cálculo y el orden de los saldos van en un módulo nuevo, `src/dominio/saldo.ts`.** Una función pura recibe un `GrupoConGastos` y devuelve la lista de miembros con su saldo en céntimos, ya ordenada según R5. Las partes se calculan con `repartirIgual` y los empates con `compararNombres` (`src/dominio/gasto.ts`), así que el reparto y el orden alfabético salen de un único sitio. Ordenar en el dominio y no en la orden hace que R5 se pruebe con una función pura, y sigue la regla de `ARCHITECTURE.md` de que `src/ordenes/` no lleva reglas. Implementa R4, R5 y R7.
- KTD2. **El formato con signo va en `src/dominio/dinero.ts`, junto a `formatearImporte`.** Una función nueva añade `+` a los positivos y en el resto de casos delega en `formatearImporte`, que ya escribe `-3,34 €` y `0,00 €`. Implementa R6.
- KTD3. **La orden se llama `saldos`, con una sola palabra, en `src/ordenes/saldos.ts`.** Se añade como una fila más a la tabla `ORDENES` de `src/cli.ts`, de la que sale la ayuda (R3). Lee los argumentos con `leerArgumentos(args, [])`, que ya rechaza cualquier opción (R8). Cada línea es `<miembro> <saldo>` separados por un espacio, igual que las partes que escribe `gasto anotar` (`Ana 3,34 €`), y las líneas se unen con saltos de línea, sin alinear columnas.
- KTD4. **Los errores siguen el código de `src/ordenes/gasto-anotar.ts`.** Se usa el mismo bloque `try`/`leerGrupo` con los mensajes de "no existe" e "ilegible", el mismo `falloDeUso` con la línea de uso y el mismo comienzo del mensaje de "Sobra el argumento". La pista de ese mensaje habla del nombre del grupo y no del concepto, porque `saldos` no tiene concepto: `Si el nombre del grupo tiene espacios, escríbelo entre comillas.` La duplicación se acepta en este trabajo (ver Deferred to Follow-Up Work). Implementa R8.

### Sources

- `docs/domain-model.md`: reglas 4, 8, 9 y 13 y los escenarios de la cena y el taxi, de donde salen AE1 y AE2.
- `ARCHITECTURE.md`, sección "Añadir una orden": los pasos para añadir una orden y la dirección de las dependencias entre capas.
- `src/almacen.ts` `validarGrupo`: garantiza que `pagador` y `participantes` son exactamente nombres de `miembros`. El cálculo puede indexar por el nombre guardado sin normalizar.

---

## Implementation Units

### U1. Cálculo y formato del saldo en el dominio

- **Goal:** funciones puras que dan los saldos ordenados de un grupo y los escriben con signo.
- **Requirements:** R4, R5, R6, R7. Key Decisions de orden, signo y "solo gastos".
- **Dependencies:** ninguna.
- **Files:**
  - Crear `src/dominio/saldo.ts`.
  - Modificar `src/dominio/dinero.ts`.
  - Crear `tests/saldo.test.ts`.
  - Modificar `tests/dinero.test.ts`.
- **Approach:**
  1. Empezar con todos los miembros del grupo a 0. Así salen también los que no aparecen en ningún gasto (R7).
  2. Por cada gasto, sumar el importe al pagador y restar a cada participante la parte que le da `repartirIgual` (KTD1).
  3. Ordenar de mayor a menor saldo y desempatar con `compararNombres` (KTD1).
  4. Añadir a `dinero.ts` el formato con signo (KTD2).
  5. No importar módulos de Node ni de otras capas (`ARCHITECTURE.md`).
- **Patterns to follow:** las funciones puras de `src/dominio/gasto.ts` y su comentario de cabecera con las reglas que cubren. Los tests de `tests/gasto.test.ts`.
- **Test scenarios:**
  - Covers AE1. La cena de 10,00 € que paga Ana entre los tres da Ana 666, Bea -333 y Carlos -333, en ese orden.
  - Covers AE2. Con la cena y el taxi de 20,00 € que paga Bea entre Bea y Carlos, el orden es Bea 667, Ana 666 y Carlos -1333.
  - Covers AE3. Un grupo sin gastos con `Bea`, `carlos` y `Ángel` da los tres a 0 en el orden Ángel, Bea, carlos.
  - Un pagador que no participa (invita) suma todo el importe y los participantes restan sus partes.
  - Un gasto con un solo participante que es el propio pagador deja todos los saldos a 0.
  - Regla 9: con varios gastos, entre ellos uno con céntimos sobrantes y otro de un subconjunto de miembros, la suma de todos los saldos es 0.
  - La función no cambia el grupo que recibe.
  - Formato: 666 da `+6,66 €`, -333 da `-3,33 €`, 0 da `0,00 €` y 5 da `+0,05 €`.
- **Verification:** los tests de dominio pasan y prueban las reglas 8 y 9 y el escenario de la cena. `pnpm typecheck` pasa.

### U2. Orden `saldos` en la CLI

- **Goal:** `pnpm cuentas saldos "<grupo>"` escribe los saldos y falla con los mismos mensajes que `gasto anotar`.
- **Requirements:** R1, R2, R3, R8. Cubre AE1 a AE3 de extremo a extremo.
- **Dependencies:** U1.
- **Files:**
  - Crear `src/ordenes/saldos.ts`.
  - Modificar `src/cli.ts`.
  - Modificar `ARCHITECTURE.md`, para que la lista de `src/dominio/` nombre `saldo.ts`.
  - Crear `tests/saldos.test.ts`.
  - Modificar `tests/cli.test.ts`.
- **Approach:**
  1. Exportar el uso como constante, como `USO_GASTO_ANOTAR`, y añadir la fila `["saldos"]` a `ORDENES` con una descripción en español del tipo "muestra el saldo de cada miembro" (KTD3).
  2. Leer los argumentos sin opciones permitidas y exigir exactamente un posicional (KTD4).
  3. Leer el grupo y traducir "no existe" e "ilegible" a los mensajes de `gasto anotar` (KTD4).
  4. Calcular los saldos con U1 y escribir una línea por miembro (KTD3).
  5. No llamar a `guardarGrupo` (R2).
- **Patterns to follow:** `src/ordenes/gasto-anotar.ts`. Los tests de `tests/gasto-anotar.test.ts`, con una carpeta temporal en `CUENTAS_DIR` y los grupos creados con `ejecutar`.
- **Test scenarios:**
  - Covers AE1. Crear "Piso Lavapiés", anotar la cena que paga Ana y ejecutar `saldos "Piso Lavapiés"` da código 0 y la salida `Ana +6,66 €\nBea -3,33 €\nCarlos -3,33 €`.
  - Covers AE2. Con la cena y el taxi, la salida es `Bea +6,67 €\nAna +6,66 €\nCarlos -13,33 €`.
  - Covers AE3. Un grupo recién creado con `Bea,carlos,Ángel` da `Ángel 0,00 €\nBea 0,00 €\ncarlos 0,00 €`.
  - El nombre del grupo escrito de otra forma (`"piso lavapies"`) encuentra el mismo grupo, como en `gasto anotar`.
  - Un fichero creado antes de anotar gastos, sin el campo `gastos`, se lee y da todos los saldos a 0.
  - Después de `saldos`, el fichero del grupo es idéntico byte a byte (R2).
  - `saldos` sin argumentos da código 1, "Falta el nombre del grupo." y la línea de uso.
  - `saldos "Piso Lavapiés" otro` da código 1, `Sobra el argumento "otro".`, la pista sobre poner el nombre del grupo entre comillas (KTD4) y la línea de uso. No menciona el concepto.
  - `saldos "Piso Lavapiés" --importe 3` da código 1 y "Opción desconocida: --importe".
  - Un grupo que no existe da código 1 y `No existe un grupo con el nombre "<nombre>".`
  - Un fichero de grupo con JSON roto da código 1 y "no se puede leer" con el motivo.
  - `ayuda` incluye `saldos "<grupo>"` (en `tests/cli.test.ts`).
- **Verification:** los tests a través de `ejecutar` pasan. `pnpm cuentas ayuda` muestra la orden. Probarla a mano con `CUENTAS_DIR` apuntando a una carpeta temporal da la salida de AE1.

Los tests de U1 comprueban la aritmética y el orden sin tocar ficheros. Los de U2 comprueban el cableado, los mensajes y que no se escribe nada, pero no repiten cada caso de reparto.

---

## Verification Contract

| Comprobación | Qué demuestra |
|---|---|
| `pnpm typecheck` | TypeScript estricto sin errores |
| `pnpm test` | Tests de dominio (U1) y de CLI a través de `ejecutar` (U2), incluidos los existentes |
| `pnpm cuentas ayuda` | La ayuda lista `saldos "<grupo>"` |
| `pnpm cuentas saldos "<grupo>"` con `CUENTAS_DIR` en una carpeta temporal | La salida de AE1 a mano, sin tocar la `.cuentas/` del repo |

## Definition of Done

- R1 a R8 se cumplen y AE1, AE2 y AE3 tienen un test cada uno en `tests/saldos.test.ts`.
- U1: las reglas 8 y 9 y el escenario de la cena están probados con funciones puras, y `src/dominio/saldo.ts` no importa nada de Node.
- U2: la orden está en la tabla de `src/cli.ts`, sus errores coinciden con los de `gasto anotar` y `ARCHITECTURE.md` nombra `saldo.ts`.
- `pnpm typecheck` y `pnpm test` pasan.
- Todos los identificadores, mensajes y textos nuevos están en español y usan los términos de `CONTEXT.md` (`Miembro`, `Saldo`; nunca "usuario" ni "deuda").
- En el diff no queda código de intentos descartados ni ficheros de prueba fuera de las carpetas temporales.
