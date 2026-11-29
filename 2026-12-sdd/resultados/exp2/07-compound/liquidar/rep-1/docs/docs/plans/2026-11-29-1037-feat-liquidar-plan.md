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

- **Objetivo:** un grupo puede saber, con una sola orden, qué pagos tiene que hacer para que todos sus saldos queden a cero, con el menor número de pagos posible.
- **Autoridad de producto:** este Product Contract, `docs/domain-model.md` (reglas 1, 2, 8, 9, 10 y 13, y el escenario "Liquidar y pagar") y `CONTEXT.md` para los términos. Registrar pagos y ver saldos no forman parte de este trabajo.
- **Means:** dos funciones puras nuevas en `src/dominio/` (saldos y liquidación por mínimo exacto) y una orden que las une, siguiendo el patrón de `gasto anotar` (KTD1, KTD2).
- **Bloqueos abiertos:** ninguno.
- **Perfil de ejecución:** un solo PR con U1 → U2 → U3 → U4, en ese orden. Ninguna razón justifica partirlo.
- **Condiciones de parada:** parar y preguntar si la implementación obliga a cambiar el formato del fichero de grupo, a añadir dependencias de ejecución o a cambiar cualquier R de este Product Contract.
- **Quién lo termina:** `ce-work` implementa y verifica con `pnpm typecheck` y `pnpm test`. Publicar el PR solo cuando el usuario lo pida.
- **Preservación del Product Contract:** Product Contract unchanged. Las dos preguntas que el brainstorm dejó para la planificación quedan resueltas y retiradas: qué liquidación se elige entre varias mínimas (KTD3, KTD4) y qué forma tendrán los pagos en el fichero (KTD5).

---

## Product Contract

### Summary

Una orden nueva, `liquidar "<grupo>"`, que solo lee: calcula el saldo de cada miembro y muestra la liquidación, una línea por pago propuesto con el formato `Bea paga 3,33 € a Ana`. Si los saldos ya están a cero, muestra `Las cuentas están a cero.`. No guarda nada.

### Problem Frame

La CLI ya crea grupos y anota gastos, pero al terminar un viaje o un mes de piso nadie sabe quién tiene que pagar a quién. Hoy el grupo tendría que calcular los saldos a mano y luego buscar una combinación de transferencias, y lo normal es acabar haciendo más pagos de los necesarios. La regla 10 del modelo de dominio ya define la liquidación como la lista más corta de pagos propuestos, pero ninguna orden la calcula.

### Key Decisions

- **Mínimo exacto, no aproximado.** La regla 10 pide el menor número de pagos propuestos. El método voraz habitual (el que más debe paga al que más le deben) a veces da un pago de más, así que no cumple la regla. Governs R4.
- **Salida reducida a las líneas de pago, sin cabecera ni recordatorio.** (session-settled: user-directed — chosen over una cabecera con el número de pagos o un recordatorio final de que los pagos no cuentan hasta registrarse: las líneas solas bastan para leerlas o copiarlas.) Governs R6.
- **Mensaje fijo `Las cuentas están a cero.`, sin el nombre del grupo, y con código 0.** (session-settled: user-directed — chosen over un mensaje con el nombre del grupo: el usuario fijó el texto exacto; no es un error.) Governs R7.
- **Si hay varias liquidaciones igual de cortas, da igual cuál se muestre, pero tiene que ser siempre la misma para los mismos datos.** (session-settled: user-approved — chosen over dejar la elección sin fijar: así la salida se puede probar y no cambia entre ejecuciones.) Governs R5, R8.
- **Las líneas van primero por importe, de mayor a menor.** (session-settled: user-directed — chosen over el orden alfabético de quien paga: los pagos más grandes son los que más importan.) Governs R8.
- **Sin límite de miembros.** El mínimo exacto crece deprisa con el número de miembros con saldo distinto de cero. Se asume que los grupos son pequeños (una cena, un piso, un viaje). Governs R4.

### Requirements

**Cálculo**

- R1. El saldo de cada miembro se calcula como dice la regla 8, a partir de los gastos del grupo repartidos según la regla 4, y en céntimos enteros (regla 1).
- R2. Los pagos registrados cuentan en el saldo en cuanto existan en el grupo. Mientras el grupo no tenga pagos, el saldo sale solo de los gastos, y un fichero de grupo sin pagos se lee sin error.
- R3. Calcular la liquidación no cambia nada: ni el fichero del grupo ni otros datos (regla 10).
- R4. La liquidación tiene el menor número posible de pagos propuestos que deja todos los saldos a cero (regla 10).
- R5. Cada pago propuesto va de un miembro con saldo negativo a otro con saldo positivo, por un importe mayor que cero (regla 2). Los miembros con saldo cero no aparecen.

**Salida**

- R6. Cada pago propuesto ocupa una línea con el formato `<quien paga> paga <importe> a <quien recibe>`, por ejemplo `Bea paga 3,33 € a Ana`. Los nombres se muestran como están guardados en el grupo y el importe con dos decimales, coma y ` €`, igual que en el resto de la CLI. No hay más líneas que estas, y el código de salida es 0.
- R7. Si todos los saldos son cero, la salida es exactamente `Las cuentas están a cero.` y el código de salida es 0.
- R8. Con los mismos datos, la salida es siempre la misma. Las líneas van de mayor a menor importe. Si dos importes son iguales, van por orden alfabético de quien paga, y si también coincide quien paga, por orden alfabético de quien recibe, con el orden de la regla 13.

**Uso y errores**

- R9. La orden es `liquidar "<grupo>"`. El grupo se busca como en las demás órdenes, comparando nombres según la regla 11, y la orden sale en la ayuda.
- R10. Si falta el nombre del grupo, si sobra algún argumento o se pasa una opción, si el grupo no existe o si su fichero no se puede leer, la orden muestra un mensaje claro en español y termina con código 1, igual que las demás órdenes.

### Acceptance Examples

- AE1. Cena repartida entre tres. **Covers R1, R4, R6, R8.**
  - **Given:** el grupo "Cena" con Ana, Bea y Carlos y un gasto de 10,00 € que paga Ana entre los tres (saldos: Ana +6,66 €, Bea -3,33 €, Carlos -3,33 €).
  - **When:** se ejecuta `liquidar "Cena"`.
  - **Then:** la salida son exactamente dos líneas, `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`, en ese orden porque tienen el mismo importe, con código 0.
- AE2. El mínimo exacto gana al método voraz. **Covers R4, R5, R8.**
  - **Given:** un grupo con Ana, Bea, Carlos, Dani y Eva y tres gastos de un solo participante: Ana paga 3,00 € por Dani, Ana paga 2,00 € por Eva y Bea paga 4,00 € por Carlos (saldos: Ana +5,00 €, Bea +4,00 €, Carlos -4,00 €, Dani -3,00 €, Eva -2,00 €).
  - **When:** se liquida el grupo.
  - **Then:** salen tres pagos, en este orden: `Carlos paga 4,00 € a Bea`, `Dani paga 3,00 € a Ana` y `Eva paga 2,00 € a Ana`. El método voraz daría cuatro.
- AE7. El importe manda sobre el nombre. **Covers R8.**
  - **Given:** un grupo con Ana, Bea y Carlos y dos gastos: Ana paga 2,00 € por Bea y Ana paga 5,00 € por Carlos.
  - **When:** se liquida el grupo.
  - **Then:** la salida es `Carlos paga 5,00 € a Ana` y después `Bea paga 2,00 € a Ana`.
- AE3. Cuentas ya a cero. **Covers R7.**
  - **Given:** un grupo sin gastos, o uno en el que Ana paga 10,00 € por Bea y Bea paga 10,00 € por Ana.
  - **When:** se liquida el grupo.
  - **Then:** la salida es exactamente `Las cuentas están a cero.`, con código 0.
- AE4. Liquidar no cambia nada. **Covers R3.**
  - **Given:** el grupo de AE1.
  - **When:** se ejecuta `liquidar "Cena"` dos veces.
  - **Then:** el fichero del grupo queda igual y las dos salidas son idénticas.
- AE5. Grupo que no existe. **Covers R10.**
  - **Given:** no hay ningún grupo llamado "Viaje".
  - **When:** se ejecuta `liquidar "Viaje"`.
  - **Then:** sale un mensaje que dice que no existe el grupo, con código 1.
- AE6. Liquidar y pagar (escenario de `docs/domain-model.md`). **Covers R2, R4, R7.**
  - **Given:** un grupo con su liquidación calculada.
  - **When:** se registran todos los pagos propuestos, cuando exista la forma de registrarlos.
  - **Then:** una liquidación nueva muestra `Las cuentas están a cero.`. Este ejemplo no se puede probar hasta que se registren pagos.

### Scope Boundaries

- Registrar pagos (una orden tipo `pago registrar`) queda para más adelante. Esta orden no guarda nada.
- Una orden para ver el saldo de cada miembro queda para más adelante, aunque el cálculo del saldo que necesita esta orden le pueda servir.
- Sin opciones de salida: ni formato máquina, ni cabecera, ni total.
- Sin límite ni aviso por número de miembros.

### Sources / Research

- `docs/domain-model.md`: reglas 1, 2, 4, 8, 9, 10, 11 y 13, el escenario "Liquidar y pagar" y los casos límite.
- `CONTEXT.md`: `Saldo`, `Liquidación`, `Pago propuesto`.
- `src/dominio/gasto.ts`: `repartirIgual` ya da la parte de cada participante con los céntimos sobrantes (regla 4), y `compararNombres` da el orden de la regla 13. Ningún código calcula todavía saldos.
- `src/dominio/dinero.ts`: `formatearImporte` da el formato `3,33 €`.
- `src/almacen.ts`: `leerGrupo` lee `nombre`, `miembros` y `gastos`. Todavía no existen pagos.
- `src/cli.ts` y `src/ordenes/gasto-anotar.ts`: la tabla de órdenes y el patrón de errores con código 1.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Dos módulos de dominio nuevos, sin tocar los que hay.** `src/dominio/saldo.ts` calcula los saldos y `src/dominio/liquidacion.ts` calcula los pagos propuestos a partir de los saldos. Separarlos deja la liquidación probable con saldos escritos a mano y deja el cálculo de saldos listo para una futura orden de saldos. Cumple la regla de `ARCHITECTURE.md`: el dominio no importa Node ni otras capas.
- KTD2. **Mínimo exacto mediante la partición máxima en subconjuntos de suma cero.** Si k miembros tienen saldo distinto de cero y se pueden repartir como mucho en g grupos disjuntos que suman cero cada uno, el mínimo de pagos es k − g. g se calcula con programación dinámica sobre subconjuntos (máscaras de bits), en tiempo O(2^k · k) y memoria O(2^k). Governs R4. Se descarta el método voraz global porque no cumple la regla 10 (AE2).
- KTD3. **Dentro de cada grupo, el que más debe paga al que más le deben.** Los empates se deciden por la regla 13. Cada pago deja a cero al menos a uno de los dos, así que un grupo de tamaño m se salda con m − 1 pagos, el mínimo para ese grupo. Además nunca paga alguien con saldo positivo. Governs R4, R5.
- KTD4. **Determinismo por construcción.** Antes de la programación dinámica, los miembros con saldo distinto de cero se ordenan con `compararNombres`, y la reconstrucción de los grupos desempata siempre por el índice menor. La regla 3 garantiza que no hay dos miembros con la misma clave, así que ese orden es total. El orden final de las líneas lo da R8, aplicado al final sobre todos los pagos. Governs R8.
- KTD5. **El saldo solo se calcula con los gastos hasta que existan los pagos.** (session-settled: user-approved — chosen over aceptar ya una lista de pagos como entrada: no existe todavía ningún formato de pago y prepararlo sería inventarlo.) La futura orden que registre pagos ampliará el modelo del grupo, `validarGrupo` y el cálculo de saldos. Hoy, `validarGrupo` ignora cualquier clave `pagos` de un fichero (`src/almacen.ts`). Governs R2.
- KTD6. **La prueba del mínimo es un oráculo independiente.** Un test con datos pseudoaleatorios de semilla fija compara el número de pagos con un mínimo calculado por fuerza bruta, enumerando particiones de hasta 8 miembros con saldo. No usa la programación dinámica y no añade dependencias. Un ejemplo suelto como AE2 no basta, porque una heurística podría acertarlo y fallar otros casos.

### High-Level Technical Design

Flujo de datos de `liquidar`. Cada caja es una función pura salvo la lectura del grupo.

```mermaid
flowchart TB
  A[leerGrupo: miembros y gastos] --> B[saldos: regla 8 con repartirIgual]
  B --> C[quitar saldos cero y ordenar por regla 13]
  C --> D{¿queda alguien?}
  D -->|no| E["Las cuentas están a cero."]
  D -->|sí| F[DP sobre subconjuntos: máximo de grupos de suma cero]
  F --> G[reconstruir los grupos]
  G --> H[en cada grupo: el que más debe paga al que más le deben]
  H --> I[ordenar pagos por R8 y formatear líneas]
```

Esquema orientativo de la programación dinámica, no es una especificación:

```text
suma[máscara]   = suma de los saldos de los miembros de la máscara
grupos[máscara] = máximo sobre i en la máscara de grupos[máscara sin i]
                  + (1 si suma[máscara] == 0, si no 0)
mínimo de pagos = k − grupos[todos]
reconstrucción: desde la máscara completa, quitar el i que mantiene el óptimo
                (el de menor índice); cada vez que la suma vuelve a cero se cierra un grupo
```

### Risks

- **Grupos grandes.** Con unos 25–30 miembros con saldo distinto de cero, el tiempo y la memoria del cálculo exacto se disparan, y la orden puede tardar muchísimo o morir con un error de Node en lugar de un mensaje con código 1. Se acepta por la decisión de no poner límite (Key Decisions). Si alguien lo sufre de verdad, la primera medida barata sería emparejar antes los saldos opuestos exactos (x y −x), que es seguro y reduce k.
- **Pagos en ficheros futuros.** Si alguien escribe a mano una clave `pagos` en un fichero antes de que exista la orden de pagos, `liquidar` la ignora sin avisar (KTD5).

---

## Implementation Units

### U1. Cálculo de saldos

**Goal:** una función pura que da el saldo en céntimos de cada miembro del grupo a partir de sus gastos.

**Requirements:** R1, R2 (KTD5).

**Dependencies:** ninguna.

**Files:**
- `src/dominio/saldo.ts` (nuevo)
- `tests/saldo.test.ts` (nuevo)

**Approach:**
1. Recibir un `GrupoConGastos` y devolver un saldo por miembro, en el orden de `grupo.miembros`, incluidos los que tienen saldo cero.
2. Por cada gasto: sumar `importeCentimos` al pagador y restar a cada participante la parte que da `repartirIgual`.
3. Solo enteros: no hay ninguna división fuera de `repartirIgual` (regla 1).

**Patterns to follow:** `src/dominio/gasto.ts` (funciones puras con comentario de cabecera que cita las reglas), `tests/gasto.test.ts`.

**Test scenarios:**
- La cena de 10,00 € que paga Ana entre Ana, Bea y Carlos da Ana +666, Bea −333 y Carlos −333.
- El taxi de 20,00 € que paga Bea entre Bea y Carlos no cambia el saldo de Ana, que se queda a 0.
- Un pagador que no participa recibe el importe entero y no se le resta parte.
- Un gasto de un solo participante que es el propio pagador deja todos los saldos a cero.
- Un grupo sin gastos da cero a todos los miembros.
- Con varios gastos cualesquiera, los saldos suman cero (regla 9).

**Verification:** los saldos de los escenarios de `docs/domain-model.md` salen exactos y siempre suman cero.

### U2. Liquidación con el mínimo de pagos

**Goal:** una función pura que, a partir de los saldos, devuelve los pagos propuestos de la liquidación ya ordenados.

**Requirements:** R4, R5, R8 (KTD2, KTD3, KTD4, KTD6).

**Dependencies:** U1 solo para los tests que parten de gastos. La función recibe saldos.

**Files:**
- `src/dominio/liquidacion.ts` (nuevo)
- `tests/liquidacion.test.ts` (nuevo)

**Approach:**
1. Quitar los saldos cero y ordenar el resto con `compararNombres` (KTD4).
2. Calcular la partición máxima en grupos de suma cero y reconstruirla (KTD2).
3. Saldar cada grupo con el que más debe pagando al que más le deben (KTD3).
4. Ordenar todos los pagos según R8 y devolver quién paga, a quién y cuántos céntimos. Sin saldos distintos de cero, la lista sale vacía.

**Execution note:** escribir primero el test del oráculo de fuerza bruta (KTD6) y el de AE2. Son los que distinguen el mínimo exacto de una heurística.

**Patterns to follow:** `compararNombres` en `src/dominio/gasto.ts` para todo orden por nombre.

**Test scenarios:**
- Covers AE1. Saldos Ana +666, Bea −333 y Carlos −333 dan `Bea → Ana 333` y `Carlos → Ana 333`, en ese orden.
- Covers AE2. Saldos Ana +500, Bea +400, Carlos −400, Dani −300 y Eva −200 dan exactamente tres pagos: Carlos → Bea 400, Dani → Ana 300 y Eva → Ana 200.
- Covers AE7. Saldos Ana +700, Bea −200 y Carlos −500 dan primero Carlos → Ana 500 y después Bea → Ana 200.
- Empate de importe y de quien paga: saldos Ana +300, Carlos +300 y Bea −600 dan Bea → Ana 300 antes que Bea → Carlos 300.
- Todos los saldos a cero, o una lista vacía, dan una lista vacía.
- Dos miembros con saldos opuestos dan un solo pago.
- Saldos ±1 céntimo dan un pago de 1 céntimo.
- Oráculo (KTD6): con unos cientos de casos de semilla fija y entre 2 y 8 miembros con saldo, el número de pagos coincide con el mínimo por fuerza bruta. Además, aplicar los pagos deja todos los saldos a cero, cada pago va de un saldo negativo a uno positivo con importe mayor que cero, y la lista respeta R8.
- Determinismo: los mismos saldos dados en otro orden de entrada producen exactamente la misma lista.

**Verification:** el oráculo y AE2 pasan. Ningún pago tiene importe cero ni sale de alguien con saldo positivo.

### U3. Orden `liquidar`

**Goal:** la orden `liquidar "<grupo>"` lee el grupo, calcula la liquidación y la escribe con el formato de R6 y R7, sin escribir nada en disco.

**Requirements:** R3, R6, R7, R9, R10. Covers AE1–AE5 y AE7 de punta a punta.

**Dependencies:** U1, U2.

**Files:**
- `src/ordenes/liquidar.ts` (nuevo)
- `src/cli.ts` (fila nueva en `ORDENES`, palabras `["liquidar"]`)
- `tests/liquidar.test.ts` (nuevo)
- `tests/cli.test.ts` (la ayuda incluye la orden)

**Approach:**
1. Leer las opciones con `leerArgumentos(args, [])`, que ya rechaza cualquier `--opción`.
2. Exigir exactamente un posicional. Si falta, «Falta el nombre del grupo.», y si sobra, el mensaje de «Sobra el argumento», los dos con la línea `Uso:` como en `falloDeUso` de `gasto anotar`.
3. Leer el grupo y tratar `no-existe`, `ilegible` y las excepciones con los mismos mensajes que `src/ordenes/gasto-anotar.ts`.
4. Calcular los saldos (U1) y la liquidación (U2). Con lista vacía, `exito("Las cuentas están a cero.")`. Si no, unir con saltos de línea las líneas `<quien paga> paga <formatearImporte> a <quien recibe>`.
5. No llamar a `guardarGrupo` ni a nada que escriba.
6. Uso en la ayuda: `liquidar "<grupo>"`, con una descripción corta en español, por ejemplo «propone los pagos que dejan las cuentas a cero».

**Patterns to follow:** `src/ordenes/gasto-anotar.ts` (estructura, `falloDeUso`, manejo de `leerGrupo`), `tests/gasto-anotar.test.ts` (carpeta temporal en `CUENTAS_DIR`, función `cuentas(...)`, `texto()` para comparar el fichero antes y después), `tests/cli.test.ts` (test de la ayuda).

**Test scenarios:**
- Covers AE1. Crear "Cena" con Ana, Bea y Carlos y anotar 10,00 € que paga Ana. `liquidar "Cena"` da `{ codigo: 0, salida: "Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana" }`.
- Covers AE2. Con los tres gastos de un solo participante del ejemplo, la salida son exactamente las tres líneas en el orden del ejemplo.
- Covers AE7. Ana paga 2,00 € por Bea y 5,00 € por Carlos: la línea de Carlos sale antes que la de Bea.
- Covers AE3. Un grupo recién creado da `{ codigo: 0, salida: "Las cuentas están a cero." }`.
- Covers AE3. Dos gastos que se compensan dan la misma salida.
- Covers AE4. El contenido del fichero del grupo es idéntico antes y después de dos `liquidar` seguidos, y las dos salidas son iguales.
- Covers AE5. `liquidar "Viaje"` sin ese grupo da código 1 y el mensaje de que no existe.
- El nombre del grupo con otras mayúsculas o tildes (`liquidar "cena"`) encuentra el grupo.
- Un fichero legado sin `gastos` da «Las cuentas están a cero.».
- Un fichero con JSON roto da código 1 y el mensaje de que no se puede leer.
- Sin argumentos da código 1, «Falta el nombre del grupo.» y la línea `Uso:`.
- Con dos posicionales da código 1 y el mensaje de que sobra un argumento.
- Con `--importe 3` da código 1 y el mensaje de opción desconocida.
- La ayuda contiene `liquidar "<grupo>"`.

**Verification:** las salidas coinciden carácter a carácter con R6 y R7, y el fichero del grupo no cambia. AE6 no se prueba aquí: depende de poder registrar pagos y queda para esa orden (KTD5). El oráculo de U2 comprueba ya que aplicar los pagos propuestos deja los saldos a cero.

### U4. Documentación de la arquitectura

**Goal:** que `ARCHITECTURE.md` refleje los dos módulos de dominio nuevos.

**Requirements:** ninguno de producto. Mantiene al día el mapa de capas que `AGENTS.md` manda leer.

**Dependencies:** U1, U2.

**Files:**
- `ARCHITECTURE.md`

**Approach:** en el árbol de capas, añadir `saldo.ts` (saldos, regla 8) y `liquidacion.ts` (liquidación, regla 10) a la lista de `src/dominio/`.

**Test expectation:** none -- solo documentación.

**Verification:** el árbol de capas nombra todos los ficheros de `src/dominio/`.

---

## Verification Contract

| Comprobación | Comando | Cuándo |
|---|---|---|
| Tipos estrictos | `pnpm typecheck` | Tras cada unidad |
| Tests (vitest) | `pnpm test` | Tras cada unidad. Los 114 tests que ya hay siguen pasando |
| Prueba a mano | `CUENTAS_DIR=<carpeta temporal> pnpm cuentas liquidar "<grupo>"` | Tras U3, nunca contra la `.cuentas/` del repo |

---

## Definition of Done

- U1–U4 hechos y con sus test scenarios escritos y pasando.
- `pnpm typecheck` y `pnpm test` pasan sin errores.
- `pnpm cuentas ayuda` muestra `liquidar "<grupo>"`.
- Ningún cambio en el formato del fichero de grupo ni dependencias nuevas en `package.json`.
- Nada escribe en disco durante `liquidar` (AE4).
- Sin código de intentos abandonados ni helpers sin uso en el diff.
