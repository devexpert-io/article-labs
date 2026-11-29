---
title: Orden liquidar - Plan
type: feat
date: 2026-11-29
topic: liquidar
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Orden liquidar - Plan

## Goal Capsule

- **Objetivo:** con una sola orden, un grupo ve la lista más corta de pagos propuestos que deja todos los saldos a cero, y puede hacer esos pagos sin echar cuentas a mano.
- **Medio:** cálculo exacto del mínimo de pagos, buscando la partición de los saldos en el mayor número posible de subgrupos que suman cero (KTD3).
- **Autoridad de producto:** `docs/domain-model.md` (reglas 1, 8, 9, 10 y 13) y este Product Contract. Si no coinciden, manda el modelo de dominio. En el cómo mandan las KTD, dentro de lo que fijan los R.
- **Bloqueos abiertos:** ninguno.
- **Perfil de ejecución:** un solo PR con U1–U3, en orden. Sin dependencias nuevas, solo Node y su biblioteca estándar.
- **Condiciones de parada:** parar y preguntar si un R o un AE resulta imposible de cumplir tal como está escrito, o si hace falta cambiar el formato del fichero de un grupo.
- **Quién termina:** `ce-work` implementa y verifica. El commit y el PR los pide el usuario.

---

## Product Contract

Preservación del Product Contract: se reestructura sin cambiar el alcance. Se añade el Problem Frame. Las dos preguntas que quedaban para la planificación se resuelven en KTD3 y KTD1, y por eso desaparece la sección Outstanding Questions. Los R y los AE no cambian.

### Summary

Nueva orden `liquidar "<grupo>"`. Calcula el saldo de cada Miembro a partir de los gastos del grupo y muestra la liquidación: una línea por pago propuesto, con el formato `Bea paga 3,33 € a Ana`. La lista tiene el menor número de pagos posible. La orden solo consulta datos: no guarda nada.

### Problem Frame

Hoy la CLI permite crear un grupo y anotar gastos, pero no dice quién debe a quién. Para cerrar cuentas, el grupo tiene que calcular cada saldo a mano y decidir los pagos, y casi siempre acaba haciendo más pagos de los necesarios.

### Key Decisions

- **Mínimo garantizado, sin límite de tamaño de grupo.** La regla 10 pide el menor número de pagos. Un método voraz suele acertar, pero a veces propone un pago de más. Gobierna R5. (session-settled: user-approved — chosen over un método voraz o un límite de Miembros: la regla 10 se cumple siempre y los grupos reales son lo bastante pequeños para que el cálculo exacto sea inmediato)
- **Salida determinista, de mayor a menor importe.** Con los mismos datos sale siempre el mismo texto, y los pagos más grandes aparecen primero. Gobierna R9. (session-settled: user-directed — chosen over ordenar por quien paga y después por quien recibe: el grupo ve antes los pagos que más pesan)
- **Unas cuentas a cero se anuncian con una frase fija y no se consideran un error.** Una salida vacía parecería un fallo. Gobierna R10. (session-settled: user-directed — chosen over una frase con el nombre del grupo: el texto es fijo y no depende del grupo)
- **Solo pagan los Miembros que deben y solo cobran aquellos a los que les deben.** Una propuesta en la que paga alguien con saldo positivo sería absurda para el grupo. Gobierna R6.

### Requirements

**Orden y entrada**

- R1. `liquidar "<grupo>"` recibe solo el nombre del grupo. Si falta, sobra un argumento o se pasa una opción, la orden termina con código 1 y un mensaje con el uso, igual que las órdenes que ya existen.
- R2. Si el grupo no existe o su fichero no se puede leer, la orden termina con código 1 y un mensaje claro, con los mismos casos que `gasto anotar`.
- R3. La orden aparece en `pnpm cuentas ayuda` con su uso y una descripción.

**Cálculo**

- R4. El saldo de cada Miembro sigue la regla 8 y se calcula con todos los gastos del grupo que no se han borrado.
- R5. La liquidación tiene el menor número posible de pagos propuestos que deja todos los saldos a cero (regla 10), para cualquier grupo y cualquier combinación de saldos.
- R6. Cada pago propuesto va de un Miembro con saldo negativo a otro con saldo positivo, y su importe es mayor que cero.
- R7. Si se registraran todos los pagos propuestos, todos los saldos quedarían exactamente a cero, sin que sobre ni falte un céntimo.
- R8. Calcular la liquidación no modifica el fichero del grupo ni ningún otro dato.

**Salida**

- R9. Cada pago propuesto ocupa una línea: `<quien paga> paga <importe> a <quien recibe>`. Los nombres van como se guardaron y el importe como en el resto de la CLI (`3,33 €`). Las líneas van de mayor a menor importe. Si dos pagos tienen el mismo importe, se ordenan alfabéticamente por quien paga y, si también coincide quien paga, por quien recibe, siempre con el orden de la regla 13. Con los mismos datos, la salida es idéntica.
- R10. Si todos los saldos son cero, la orden termina con código 0 y su salida es exactamente `Las cuentas están a cero.`

Key Flows se omite porque la orden es una sola consulta, sin pasos ni estados. Los Requirements y los Acceptance Examples cubren todos los caminos.

### Acceptance Examples

- AE1. Cena del modelo de dominio
  - **Covers R4, R5, R9.**
  - **Given:** el grupo "Cena" (Ana, Bea, Carlos) con un gasto de 10,00 € que paga Ana entre los tres. Los saldos son Ana +6,66 €, Bea -3,33 € y Carlos -3,33 €.
  - **When:** se ejecuta `liquidar "Cena"`.
  - **Then:** la salida es `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`, en ese orden: el importe es el mismo y Bea va antes que Carlos.
- AE2. Un caso en el que el método voraz propone un pago de más
  - **Covers R5, R6, R7, R9.**
  - **Given:** un grupo cuyos gastos dejan los saldos Ana +5,00 €, Bea +4,00 €, Carlos -4,00 €, Dani -3,00 € y Eva -2,00 €. Si siempre paga quien más debe a quien más le deben, salen 4 pagos.
  - **When:** se ejecuta `liquidar`.
  - **Then:** salen exactamente 3 pagos, de mayor a menor importe: `Carlos paga 4,00 € a Bea`, `Dani paga 3,00 € a Ana` y `Eva paga 2,00 € a Ana`.
- AE3. Grupo sin gastos
  - **Covers R10.**
  - **Given:** el grupo "Piso", recién creado.
  - **When:** se ejecuta `liquidar "Piso"`.
  - **Then:** la orden termina con código 0 y la salida es exactamente `Las cuentas están a cero.`
- AE4. Liquidar no cambia nada
  - **Covers R8, R9.**
  - **Given:** un grupo con gastos.
  - **When:** se ejecuta `liquidar` dos veces seguidas.
  - **Then:** las dos salidas son idénticas y el fichero del grupo no cambia.

### Scope Boundaries

- Mostrar el saldo de cada Miembro queda fuera. Eso sería una orden `saldo` aparte.
- Registrar pagos, ni los propuestos ni otros, queda fuera. Lo hará la orden de pagos.
- No se limita el número de Miembros ni se cambia de método en grupos grandes (ver Key Decisions).
- Se consideró y se descartó un aviso o un tiempo máximo para grupos muy grandes. La decisión de producto descarta cualquier límite, y ningún grupo real se acerca al tamaño en el que el cálculo se nota (ver Risks). Se reconsideraría si aparecieran grupos de más de 20 Miembros con saldo.

### Dependencies / Assumptions

- Todavía no se registran pagos, así que de momento el saldo solo depende de los gastos. Cuando llegue la orden de pagos, R4 incluirá los pagos registrados y el formato de R9 y R10 no cambiará. Así se cumple el escenario "Liquidar y pagar" del modelo de dominio: después de registrar todos los pagos propuestos, una liquidación nueva sale a cero.
- Se da por hecho que en un grupo real hay como mucho unos 20 Miembros con saldo distinto de cero, y para esos tamaños el cálculo exacto es inmediato. Esto no se ha medido.

### Sources / Research

- `docs/domain-model.md`: reglas 8 (saldo), 9 (suma cero), 10 (liquidación) y 13 (orden alfabético), y el escenario "Liquidar y pagar".
- `src/dominio/gasto.ts`: `compararNombres` ya aplica el orden de la regla 13 y `repartirIgual` calcula las partes de cada gasto.
- `src/dominio/dinero.ts`: `formatearImporte` escribe los importes como `3,33 €`.
- `src/cli.ts`: la tabla `ORDENES`, de la que sale la ayuda (R3).
- `src/almacen.ts`: `leerGrupo` devuelve `leido`, `no-existe` o `ilegible` (R2). Nada en `src/` calcula saldos ni guarda pagos todavía.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Los saldos se calculan en un módulo de dominio propio, `src/dominio/saldo.ts`.** Es una función pura que recibe el grupo con sus gastos y devuelve el saldo en céntimos de cada Miembro, en el orden de `grupo.miembros`. Las partes se calculan con `repartirIgual`, para que coincidan céntimo a céntimo con lo que muestra `gasto anotar`. Queda aparte para que la futura orden `saldo` lo reutilice, y para que la orden de pagos tenga un único sitio donde sumar los pagos registrados.
- KTD2. **La liquidación es otra función pura, en `src/dominio/liquidacion.ts`.** Recibe una lista de saldos y devuelve los pagos propuestos ya ordenados según R9: quién paga, quién recibe y cuántos céntimos. No conoce el grupo, los ficheros ni el formato de texto, así que se prueba con saldos inventados sin crear grupos.
- KTD3. **El mínimo se busca como la partición con más subgrupos que suman cero.** Con `n` Miembros de saldo distinto de cero, el mínimo de pagos es `n − k`, donde `k` es el mayor número de subgrupos disjuntos que suman cero y juntos cubren a todos. `k` se calcula con programación dinámica sobre subconjuntos: `O(2^n · n)` en tiempo y un array con tipo de tamaño `2^n`. Gobierna R5. Hereda la etiqueta del Key Decision "Mínimo garantizado" y cita R5. Desempates deterministas, que cumplen R9:
  1. Los Miembros con saldo se recorren en el orden de la regla 13 (`compararNombres`).
  2. Ante empates en la programación dinámica gana el índice más bajo.
  3. Dentro de cada subgrupo, paga quien más debe a quien más le deben, y los empates se resuelven por la regla 13.
  4. Al final se ordenan las líneas según R9.
  (session-settled: user-approved — chosen over un método voraz sobre todo el grupo: el voraz no garantiza el mínimo, como muestra AE2)
- KTD4. **Dentro de cada subgrupo, el método voraz da exactamente `tamaño − 1` pagos y cumple R6.** Como `k` es máximo, ningún subgrupo contiene un subconjunto propio que sume cero. Por eso cada pago deja a cero a un solo Miembro, salvo el último, que deja a cero a los dos. Cada pago es `min(lo que debe quien paga, lo que le deben a quien recibe)`, siempre de un saldo negativo a uno positivo. Todo se calcula con enteros en céntimos (regla 1) y nunca se reparte un importe, así que R7 se cumple de forma exacta.
- KTD5. **La orden sigue el patrón de `gasto anotar`.** Lee los argumentos con `leerArgumentos(args, [])`, de modo que cualquier opción da "Opción desconocida". Lee el grupo con `leerGrupo` y no llama nunca a `guardarGrupo` (R8). Cada pago propuesto se escribe con `formatearImporte`, y las líneas se unen con `\n`. Los mensajes de error, con su `Uso:`, imitan los de `src/ordenes/gasto-anotar.ts`.

### High-Level Technical Design

Las capas siguen `ARCHITECTURE.md`. La orden une las piezas y el dominio no sabe nada de ficheros ni de texto.

```mermaid
flowchart TB
  CLI["src/cli.ts: fila 'liquidar' en ORDENES"] --> ORD["src/ordenes/liquidar.ts"]
  ORD --> ALM["src/almacen.ts: leerGrupo (solo lectura)"]
  ORD --> SAL["src/dominio/saldo.ts: saldos por Miembro"]
  SAL --> GAS["src/dominio/gasto.ts: repartirIgual"]
  ORD --> LIQ["src/dominio/liquidacion.ts: pagos propuestos ordenados"]
  LIQ --> CMP["src/dominio/gasto.ts: compararNombres"]
  ORD --> DIN["src/dominio/dinero.ts: formatearImporte"]
```

El cálculo de la liquidación (KTD3, KTD4), a modo de guía y no como código:

```text
saldos ≠ 0, ordenados por la regla 13  →  v[0..n-1]
suma[mascara]  = suma de v en la máscara, incremental por el bit más bajo
mejor[mascara] = max sobre i de la máscara de mejor[mascara sin i] + (suma[mascara] == 0 ? 1 : 0)
reconstruir: desde la máscara completa, quitar cada vez el i de índice más bajo que alcanza el máximo;
             las máscaras de suma cero del camino delimitan los subgrupos
cada subgrupo: mientras queden saldos, quien más debe paga a quien más le deben min(|debe|, le deben)
ordenar los pagos: importe desc, quien paga (regla 13), quien recibe (regla 13)
```

### Risks

- El coste crece como `2^n` con los Miembros que tienen saldo distinto de cero. Con 20 son unos 20 millones de pasos y pocos MB, así que es inmediato. Con 25 ya hay cientos de MB de arrays. Hacia 28 la reserva de memoria puede fallar, y la orden terminaría con una excepción visible en lugar de un mensaje. Esa es la frontera de la decisión de no poner límites (ver Scope Boundaries). Los Miembros con saldo cero no cuentan, porque se quitan antes del cálculo.

---

## Implementation Units

### U1. Saldos de un grupo

- **Goal:** calcular el saldo de cada Miembro a partir de los gastos (regla 8).
- **Requirements:** R4. Prepara R5–R10.
- **Dependencies:** ninguna.
- **Files:** crear `src/dominio/saldo.ts` y `tests/saldo.test.ts`.
- **Approach:** función pura según KTD1. Por cada gasto, se suma el importe al pagador y se resta a cada participante la parte que le da `repartirIgual`. Los Miembros sin movimientos quedan con saldo 0. Se acumula en un mapa por nombre guardado y se devuelve en el orden de `grupo.miembros`.
- **Patterns to follow:** funciones puras y comentario de cabecera con las reglas que cubre, como en `src/dominio/gasto.ts`. Tests unitarios como `tests/gasto.test.ts`.
- **Test scenarios:**
  - Cena de 10,00 € que paga Ana entre Ana, Bea y Carlos: saldos Ana +666, Bea -333 y Carlos -333.
  - Taxi de 20,00 € que paga Bea solo entre Bea y Carlos, en un grupo con Ana: Ana tiene saldo 0, Bea +1000 y Carlos -1000.
  - El pagador no participa: Ana paga 20,00 € entre Bea y Carlos, así que Ana tiene +2000 y Bea y Carlos -1000 cada uno.
  - Gasto con un solo participante que es el propio pagador: todos los saldos siguen a 0.
  - Grupo sin gastos: todos los Miembros con saldo 0, en el orden de `grupo.miembros`.
  - Con varios gastos mezclados, los saldos suman exactamente 0 (regla 9).
- **Verification:** los escenarios del modelo de dominio salen céntimo a céntimo.

### U2. Liquidación mínima

- **Goal:** convertir los saldos en la lista más corta de pagos propuestos, ordenada.
- **Requirements:** R5, R6, R7, R9 (orden). Cubre AE1 y AE2 a nivel de dominio.
- **Dependencies:** ninguna. Recibe saldos, no grupos.
- **Files:** crear `src/dominio/liquidacion.ts` y `tests/liquidacion.test.ts`.
- **Approach:**
  1. Quitar los saldos que son cero y ordenar el resto con `compararNombres` (KTD3).
  2. Calcular la partición máxima en subgrupos de suma cero con programación dinámica sobre máscaras de bits, usando arrays con tipo (KTD3).
  3. Liquidar cada subgrupo con el método voraz de KTD4.
  4. Ordenar los pagos según R9.
  5. Sin saldos distintos de cero, devolver la lista vacía.
- **Patterns to follow:** `compararNombres` de `src/dominio/gasto.ts` para todos los desempates alfabéticos.
- **Test scenarios:**
  - Covers AE2. Saldos Ana +500, Bea +400, Carlos -400, Dani -300 y Eva -200: exactamente Carlos→Bea 400, Dani→Ana 300 y Eva→Ana 200, en ese orden.
  - Covers AE1. Saldos Ana +666, Bea -333 y Carlos -333: Bea→Ana 333 y Carlos→Ana 333, con Bea primero.
  - Todos los saldos a 0: lista vacía.
  - Dos Miembros (+250 y -250): un solo pago.
  - Dos parejas independientes que suman cero (+300/-300 y +100/-100) mezcladas en el orden de entrada: 2 pagos, cada uno dentro de su pareja.
  - Mismo importe y mismo pagador: Ana debe -600 y Bea y Carlos tienen +300 cada uno, así que salen Ana→Bea y después Ana→Carlos.
  - Orden alfabético sin tildes ni mayúsculas: con pagos de igual importe, "Ángel" paga antes que "Bea" y "carlos" va después de "Bea".
  - Pagos de importes distintos: salen de mayor a menor aunque el pagador del más pequeño vaya antes en el alfabeto.
  - Invariantes con casos aleatorios de semilla fija (de 2 a 7 Miembros con saldos enteros que suman 0). Si se aplican los pagos, todos los saldos quedan a 0 (R7). Cada pago va de un saldo negativo a uno positivo y su importe es > 0 (R6). El número de pagos es `n − k`, con `k` calculado por fuerza bruta independiente: se enumeran todas las particiones del conjunto y se cuenta el mayor número de bloques que suman cero (R5).
  - Determinismo: la misma lista de saldos en dos órdenes de entrada distintos da exactamente los mismos pagos.
- **Execution note:** escribir primero el test de AE2 y el de las invariantes contra la fuerza bruta. Son los que demuestran el mínimo.
- **Verification:** las invariantes pasan en todos los casos aleatorios y AE2 da 3 pagos.

### U3. Orden `liquidar` en la CLI

- **Goal:** exponer la liquidación como `pnpm cuentas liquidar "<grupo>"`.
- **Requirements:** R1, R2, R3, R8, R9, R10. Cubre AE1, AE3 y AE4 de extremo a extremo.
- **Dependencies:** U1, U2.
- **Files:**
  - crear `src/ordenes/liquidar.ts`
  - modificar `src/cli.ts` (fila nueva en `ORDENES`)
  - crear `tests/liquidar.test.ts`
  - modificar `tests/cli.test.ts` (ayuda)
  - modificar `ARCHITECTURE.md` (lista de módulos de `src/dominio/`)
- **Approach:**
  1. Exportar `USO_LIQUIDAR = 'liquidar "<grupo>"'`.
  2. Validar los argumentos como `gasto anotar` (KTD5), con estos mensajes: "Falta el nombre del grupo." y "Sobra el argumento "X". Si el nombre tiene espacios, escríbelo entre comillas.", cada uno seguido de `Uso:`.
  3. Leer el grupo con los mismos mensajes que `gasto anotar` para `no-existe`, `ilegible` y una excepción al leer.
  4. Calcular con U1 y U2, y después elegir la salida:
     - sin pagos, `exito("Las cuentas están a cero.")` (R10);
     - con pagos, una línea por pago (R9).
  5. Añadir la fila `palabras: ["liquidar"]` con la descripción "propone los pagos que dejan las cuentas a cero".
  6. Añadir `saldo.ts` y `liquidacion.ts` a la lista de `src/dominio/` en `ARCHITECTURE.md`.
- **Patterns to follow:** `src/ordenes/gasto-anotar.ts` (lectura de argumentos y del grupo, `falloDeUso`, `detalle`). Tests como `tests/gasto-anotar.test.ts`, con carpeta temporal en `CUENTAS_DIR` y `ejecutar`.
- **Test scenarios:**
  - Covers AE1. Grupo con Ana, Bea y Carlos y una cena de 10,00 € que paga Ana entre todos. `liquidar` devuelve código 0 y `Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana`.
  - Covers AE2. Grupo con Ana, Bea, Carlos, Dani y Eva y tres gastos de un solo participante: Ana paga 3,00 € para Dani, Ana paga 2,00 € para Eva y Bea paga 4,00 € para Carlos. Así quedan los saldos de AE2, y la salida tiene exactamente sus tres líneas.
  - Covers AE3. Grupo recién creado: código 0 y salida exactamente `Las cuentas están a cero.`
  - Covers AE4. Se ejecuta dos veces: salidas idénticas y el contenido del fichero del grupo es el mismo, byte a byte, antes y después.
  - El nombre del grupo se resuelve como en las otras órdenes: `liquidar "piso lavapies"` encuentra "Piso Lavapiés".
  - Sin nombre del grupo: código 1, "Falta el nombre del grupo." y la línea de uso.
  - Dos posicionales: código 1 y el mensaje de "Sobra el argumento".
  - `--importe 3`: código 1 y "Opción desconocida: --importe".
  - Grupo que no existe: código 1, mensaje "No existe un grupo…" y no se crea ninguna carpeta ni fichero.
  - Fichero ilegible (JSON roto): código 1 y el mensaje "no se puede leer" con el detalle.
  - La ayuda incluye `liquidar "<grupo>"` y su descripción (en `tests/cli.test.ts`).
- **Verification:** los tests pasan por `ejecutar` sin lanzar procesos, y `pnpm cuentas ayuda` muestra la orden.

---

## Verification Contract

| Comprobación | Comando o acción | Prueba |
|---|---|---|
| Tipos | `pnpm typecheck` | TypeScript estricto sin errores |
| Tests | `pnpm test` | U1–U3, incluidas las invariantes contra la fuerza bruta (R5–R7) y los AE1–AE4 |
| A mano | con `CUENTAS_DIR` en una carpeta temporal: `pnpm cuentas grupo crear`, `gasto anotar` y `liquidar` | la salida tiene el formato de R9 y R10, y la `.cuentas/` del repo no se toca |

## Definition of Done

- U1, U2 y U3 están hechos, con sus tests en verde, y `pnpm typecheck` no da errores.
- Los AE1–AE4 están cubiertos por tests que comprueban el texto exacto de la salida.
- No hay dependencias de ejecución nuevas en `package.json`.
- `src/dominio/` no importa módulos de Node ni de otras capas.
- `ARCHITECTURE.md` refleja los dos módulos nuevos de dominio.
- No queda código de intentos descartados en el diff.
