---
title: Orden liquidar - Plan
type: feat
date: 2026-11-29
topic: orden-liquidar
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Orden liquidar - Plan

## Goal Capsule

- **Objective:** quien comparte gastos en un grupo sabe, con una sola orden, quién tiene que pagar a quién y cuánto para dejar las cuentas a cero, con el menor número posible de pagos.
- **Means:** una orden de solo lectura `liquidar "<grupo>"` sobre una función pura de dominio que calcula la liquidación mínima exacta a partir de los saldos (KTD1, KTD2, KTD3).
- **Authority:** Product Contract (R-IDs) sobre Planning Contract; `docs/domain-model.md`, `CONTEXT.md`, `ARCHITECTURE.md` y `AGENTS.md` sobre este plan cuando choquen.
- **Execution profile:** un solo PR. Lightweight: dos unidades en orden U1 → U2.
- **Stop conditions:** parar y preguntar si cumplir un requisito obliga a cambiar el formato de los ficheros de datos, a añadir dependencias de ejecución, a tocar `calcularSaldos` o a renunciar al mínimo exacto (R2).
- **Who finishes:** `ce-work` implementa y verifica. El commit y el PR los decide el usuario.
- **Open blockers:** ninguno.

---

## Product Contract

### Summary

Añadir la orden `pnpm cuentas liquidar "<grupo>"`. Muestra la liquidación del grupo con una línea por pago propuesto, por ejemplo `Bea paga 3,33 € a Ana`. Propone siempre el menor número de pagos posible y no cambia nada.

### Problem Frame

Con `saldos` ya se ve cuánto debe o cuánto le deben a cada miembro, pero no cómo cuadrar las cuentas. Los miembros tienen que decidir a mano quién paga a quién, y lo fácil es acabar con más pagos de los necesarios. Con varios deudores y acreedores, encontrar el reparto con menos pagos no es evidente. La regla 10 ya define la respuesta (la liquidación, que no se guarda), pero no hay forma de verla.

### Key Decisions

- **Mínimo exacto, no aproximado.** La liquidación tiene que tener de verdad el menor número de pagos, aunque haya que probar combinaciones de miembros. Governs R2. (session-settled: user-directed — chosen over el algoritmo voraz, que da como mucho n − 1 pagos pero no siempre el mínimo: el usuario quiere cumplir la regla 10 tal como está escrita)
- **Sin tope de miembros ni alternativa aproximada.** Los grupos son pequeños y probar combinaciones es asumible. Governs R2. (session-settled: user-approved — chosen over un tope con aviso o con paso al voraz por encima de él: el usuario dijo que los grupos son pequeños)
- **De mayor a menor importe; si empatan, por quien paga.** Governs R7. (session-settled: user-directed — chosen over el orden alfabético de quien paga: el usuario prefirió ver primero los pagos grandes, como `saldos` muestra primero a quien más tiene a favor)
- **Último desempate por quien recibe.** Governs R7. (session-settled: user-approved — chosen over dejar sin definir el orden de dos pagos con el mismo importe y el mismo pagador: la salida tiene que ser siempre la misma)
- **Un mensaje cuando no hay nada que pagar.** Governs R8. (session-settled: user-approved — chosen over una salida vacía: una salida vacía parece un fallo)
- **Mismos errores y la misma forma de uso que `saldos`.** Governs R9, R10, R11. (session-settled: user-approved — chosen over mensajes propios: un mismo problema debe leerse igual en todas las órdenes)
- **La liquidación usa los saldos que hay hoy, que solo cuentan gastos.** Governs R1. (session-settled: user-approved — chosen over esperar a la feature de pagos: todavía no se pueden registrar pagos)

### Requirements

**Cálculo**

- R1. La liquidación se calcula a partir de los saldos de los miembros, los mismos que muestra `saldos`, en céntimos enteros (reglas 1 y 8).
- R2. La liquidación tiene el menor número de pagos propuestos que deja todos los saldos a cero (regla 10). Es el mínimo exacto para cualquier tamaño de grupo, nunca una aproximación.
- R3. Cada pago propuesto va de un miembro con saldo negativo a otro con saldo positivo, por un importe mayor que cero (regla 2). Aplicados todos, cada saldo queda exactamente a cero.
- R4. Con los mismos saldos, la orden propone siempre la misma liquidación, aunque haya varias con el mismo número mínimo de pagos.
- R5. Un miembro con saldo cero no aparece en ningún pago propuesto.

**Salida**

- R6. Cada pago propuesto ocupa una línea con la forma `<quien paga> paga <importe> a <quien recibe>`. Los nombres van tal como están guardados y el importe en el formato de los demás importes de la CLI (`3,33 €`). No hay cabecera ni línea de total.
- R7. Las líneas van de mayor a menor importe. Con el mismo importe, por orden alfabético de quien paga, y después por orden alfabético de quien recibe (regla 13).
- R8. Si todos los saldos son cero, la orden muestra una sola línea con el texto exacto `Las cuentas están a cero.` y termina con `codigo: 0`.

**Uso y errores**

- R9. La orden recibe exactamente un argumento posicional, el nombre del grupo, que se resuelve igual que en `saldos`. No admite opciones.
- R10. Si falta el grupo, sobra un argumento o se pasa una opción, la orden falla con `codigo: 1`, un mensaje claro y la línea `Uso: pnpm cuentas liquidar "<grupo>"`, igual que `saldos`.
- R11. Si el grupo no existe o su fichero no se puede leer, la orden falla con los mismos mensajes que `saldos`.
- R12. La orden no escribe ni crea ningún fichero, tampoco la carpeta de datos (regla 10: calcularla no cambia nada).
- R13. La ayuda (`pnpm cuentas ayuda`) incluye la orden con su uso y su descripción.

### Acceptance Examples

- AE1. Cena del modelo de dominio
  - **Covers R1, R6, R7.**
  - **Given:** Ana pagó 10,00 € a repartir entre Ana, Bea y Carlos. Los saldos son Ana +6,66 €, Bea -3,33 € y Carlos -3,33 €.
  - **When:** se ejecuta `liquidar` sobre el grupo.
  - **Then:** salen dos líneas, en este orden: `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`.
- AE2. El mínimo exacto gana al voraz
  - **Covers R2, R3, R7.**
  - **Given:** los saldos son Ana +40,00 €, Bea +30,00 €, Carlos -30,00 €, Dani -20,00 € y Eva -20,00 €.
  - **When:** se ejecuta `liquidar`.
  - **Then:** salen tres pagos: `Carlos paga 30,00 € a Bea`, `Dani paga 20,00 € a Ana` y `Eva paga 20,00 € a Ana`. Emparejar al que más debe con quien más le deben empezaría con «Carlos paga 30,00 € a Ana» y necesitaría cuatro pagos.
- AE3. Mismo importe y mismo pagador
  - **Covers R7.**
  - **Given:** los saldos son Ana -2,00 €, Bea +1,00 € y Carlos +1,00 €.
  - **When:** se ejecuta `liquidar`.
  - **Then:** salen `Ana paga 1,00 € a Bea` y después `Ana paga 1,00 € a Carlos`.
- AE4. Cuentas a cero
  - **Covers R5, R8.**
  - **Given:** un grupo sin gastos, o con todos los saldos a cero.
  - **When:** se ejecuta `liquidar`.
  - **Then:** sale solo `Las cuentas están a cero.` con `codigo: 0`.
- AE5. Miembro con saldo cero
  - **Covers R5.**
  - **Given:** Bea pagó 20,00 € a repartir entre Bea y Carlos, y Ana no participa.
  - **When:** se ejecuta `liquidar`.
  - **Then:** sale solo `Carlos paga 10,00 € a Bea`. Ana no aparece.
- AE6. Errores de uso
  - **Covers R9, R10, R11.**
  - **Given:** `liquidar` sin argumentos, con dos argumentos, con una opción cualquiera o con un grupo que no existe.
  - **When:** se ejecuta la orden.
  - **Then:** falla con `codigo: 1` y el mismo mensaje que daría `saldos` en el mismo caso. En los errores de uso termina con `Uso: pnpm cuentas liquidar "<grupo>"`.

### Scope Boundaries

- Fuera: registrar pagos y que cuenten en los saldos (regla 8). Cuando llegue esa feature, la liquidación los tendrá en cuenta a través de los saldos (R1), sin cambiar esta orden.
- Fuera por ahora: el escenario «Liquidar y pagar» de `docs/domain-model.md` (registrar los pagos propuestos y que una liquidación nueva salga vacía). No se puede probar hasta que existan los pagos.
- Fuera: registrar la liquidación de golpe, guardarla o marcar pagos propuestos como hechos.
- Fuera: un tope de miembros y cualquier alternativa aproximada al mínimo.
- Fuera: salida en otros formatos (JSON, CSV) y opciones de filtrado, por ejemplo ver solo los pagos de un miembro.
- No se cambia el formato de los ficheros de datos.

### Sources

- `docs/domain-model.md`: reglas 1, 2, 8, 9, 10 y 13, y los escenarios «Liquidar y pagar» y «Grupo sin gastos ni pagos».
- `CONTEXT.md`: los términos `Liquidación` y `Pago propuesto` (no «pago» a secas dentro de una liquidación).
- `src/dominio/saldo.ts`: `calcularSaldos`, que de momento solo cuenta gastos, y `ordenarSaldos`, como precedente de orden por importe con desempate alfabético.
- `src/ordenes/saldos.ts` y `src/ordenes/lectura.ts`: la orden análoga, la lectura del grupo y sus mensajes de error.
- `src/dominio/dinero.ts` (`formatearImporte`) y `src/dominio/gasto.ts` (`compararNombres`, regla 13).
- `docs/plans/2026-11-29-1745-feat-orden-saldos-plan.md`: el plan de `saldos`, que dejó fuera pagos y liquidación.

---

## Planning Contract

**Preservación del Product Contract:** reestructurado sin cambio de alcance. Las dos preguntas `Deferred to Planning` quedan resueltas por KTD2 y KTD3 y se retiran del Product Contract. Ningún R-ID ni AE-ID cambia.

### Key Technical Decisions

- KTD1. **La liquidación vive en un módulo nuevo `src/dominio/liquidacion.ts`, como función pura.** Recibe los saldos que devuelve `calcularSaldos` y devuelve la lista de pagos propuestos, ya en el orden de R7. Cada pago propuesto lleva quién paga, quién recibe y los céntimos. Sigue la regla de `ARCHITECTURE.md`: el dominio no importa Node ni otras capas. El orden de las líneas también es dominio, como `ordenarSaldos`, y desempata con `compararNombres` de `src/dominio/gasto.ts` (regla 13). Covers R1, R5, R7.
- KTD2. **Mínimo exacto con programación dinámica sobre subconjuntos de miembros.** Solo cuentan los miembros con saldo distinto de cero. El número mínimo de pagos es esa cantidad de miembros menos el mayor número de subgrupos disjuntos que suman cero en que se pueden repartir. Un subgrupo de *k* miembros que no se puede dividir en otros que sumen cero se salda con *k* − 1 pagos. Para cada subconjunto se calcula el mayor número de subgrupos que suman cero, con la recurrencia de quitar un miembro cada vez y sumar uno cuando el subconjunto suma cero. Son 2ⁿ estados y *n* pasos por estado. Se descarta probar todas las particiones (crece mucho más rápido) y el voraz (no es exacto, según la Key Decision del Product Contract). Covers R2, R3.
- KTD3. **Regla fija para elegir entre liquidaciones igual de cortas.** Los miembros con saldo se ordenan alfabéticamente. Se toma el primero que quede sin asignar y, entre los subgrupos que lo contienen, suman cero y dejan al resto con el mayor número posible de subgrupos, se elige el de menos miembros. Si hay varios, se elige el que va antes al comparar sus nombres por orden alfabético. Se repite hasta asignar a todos. Dentro de cada subgrupo, el que más debe paga al que más le deben el menor de los dos importes, con los nombres desempatando por orden alfabético, hasta dejarlo a cero. Covers R4. (session-settled: user-approved — chosen over dejar la elección al orden en que el algoritmo recorre los subconjuntos: la salida tiene que poder explicarse y fijarse en tests)
- KTD4. **La orden `liquidar` copia el patrón de `saldos` sin refactorizarlo.** Lee el grupo con `leerGrupoExistente` de `src/ordenes/lectura.ts`, valida los argumentos con `leerArgumentos` sin opciones y da el mismo error de uso con su línea `Uso:`. Formatea los importes con `formatearImporte`. Las comprobaciones de argumentos se duplican en vez de sacarse a un módulo común. Covers R6, R8, R9, R10, R11, R12. (session-settled: user-approved — chosen over sacar a un módulo común la validación de argumentos que comparten `saldos` y `liquidar`: esa limpieza no forma parte de esta feature)
- KTD5. **La minimalidad se prueba contra una búsqueda por fuerza bruta.** Los tests del dominio tienen su propia referencia. Prueban todas las particiones de grupos de hasta 7 miembros con saldos generados por un generador pseudoaleatorio con semilla fija y comparan el número de pagos. Así la prueba no depende del algoritmo que comprueba y no añade dependencias. Covers R2. (session-settled: user-approved — chosen over probar solo con ejemplos escritos a mano: los ejemplos no demuestran que sea el mínimo en general)

### High-Level Technical Design

Pseudocódigo orientativo de la función de dominio (U1), no una especificación de implementación:

```text
liquidar(saldos):
  con_saldo = miembros con saldo ≠ 0, por orden alfabético (regla 13)
  si con_saldo está vacío → []
  suma[mask]  = suma de saldos de los miembros de mask
  grupos[mask] = max sobre i en mask de grupos[mask sin i]  +  (1 si suma[mask] = 0)
  pendientes = todos
  mientras pendientes ≠ ∅:
    p = primer miembro de pendientes
    candidatos = subconjuntos S ⊆ pendientes con p ∈ S, suma[S] = 0
                 y 1 + grupos[pendientes \ S] = grupos[pendientes]
    S = el de menos miembros; si empatan, el que va antes por orden alfabético
    saldar S: el que más debe paga al que más le deben min(|deuda|, crédito), hasta que todos estén a cero
    pendientes = pendientes \ S
  ordenar pagos por importe desc, luego quien paga, luego quien recibe (R7)
```

### Risks

- **Grupos grandes.** La memoria y el tiempo crecen con 2ⁿ, donde *n* es el número de miembros con saldo distinto de cero. Hasta unos 20 el cálculo es inmediato. Con bastantes más se vuelve lento y consume mucha memoria. Como no hay tope de miembros (Key Decision del Product Contract), no se construye ninguna protección. Lo que haría cambiar esta decisión es que aparezcan grupos de más de 20 miembros con saldo.

---

## Implementation Units

### U1. Liquidación mínima en el dominio

- **Goal:** función pura que, a partir de los saldos, devuelve la liquidación mínima, siempre la misma y ya ordenada.
- **Requirements:** R1, R2, R3, R4, R5, R7. KTD1, KTD2, KTD3, KTD5.
- **Dependencies:** ninguna.
- **Files:** `src/dominio/liquidacion.ts` (nuevo), `tests/liquidacion.test.ts` (nuevo), `ARCHITECTURE.md` (añadir `liquidacion.ts` a la lista de módulos del dominio).
- **Approach:**
  1. Definir el tipo del pago propuesto con el vocabulario de `CONTEXT.md`.
  2. Filtrar los miembros con saldo cero y ordenar el resto con `compararNombres`.
  3. Calcular `suma` y `grupos` por subconjunto (KTD2) en arrays indexados por máscara de bits. `suma` va en un `Float64Array` o en un array de `number`, nunca en un array de enteros de 32 bits: con importes grandes la suma se desbordaría y un subconjunto podría parecer que suma cero. `grupos` sí cabe en un array de enteros pequeños.
  4. Reconstruir los subgrupos y saldar cada uno según KTD3.
  5. Ordenar según R7 y devolver.
- **Patterns to follow:** `src/dominio/saldo.ts` (`ordenarSaldos`, comentario de cabecera con las reglas que implementa) y `src/dominio/gasto.ts` (`compararNombres`).
- **Test scenarios:**
  - Covers AE1. Saldos Ana +666, Bea -333 y Carlos -333 → Bea paga 333 a Ana y después Carlos paga 333 a Ana.
  - Covers AE2. Saldos Ana +4000, Bea +3000, Carlos -3000, Dani -2000 y Eva -2000 → exactamente tres pagos: Carlos→Bea 3000, Dani→Ana 2000 y Eva→Ana 2000, en ese orden.
  - Covers AE3. Saldos Ana -200, Bea +100 y Carlos +100 → Ana→Bea 100 y después Ana→Carlos 100.
  - Desempate entre liquidaciones igual de cortas (KTD3): saldos Ana +500, Bea +500, Carlos -500 y Dani -500 → Carlos→Ana 500 y Dani→Bea 500.
  - Subgrupo indivisible de tres: Ana +1000, Bea -300 y Carlos -700 → dos pagos, Carlos→Ana 700 y Bea→Ana 300.
  - Todos los saldos a cero, o lista sin miembros con saldo → lista vacía.
  - Covers AE5. Un miembro con saldo cero no aparece en ningún pago.
  - Regla 13 en los nombres: con "Ángel" y "bea" deudores del mismo importe, "Ángel" sale antes que "bea".
  - Mismos saldos con los miembros en otro orden de entrada → misma lista (R4).
  - Importes por encima de 2³¹ céntimos: Ana +3.000.000.000, Bea -1.500.000.000 y Carlos -1.500.000.000 → Bea→Ana 1.500.000.000 y Carlos→Ana 1.500.000.000, sin desbordamiento.
  - Propiedad sobre grupos generados con semilla fija, de 2 a 7 miembros: aplicar los pagos deja cada saldo a cero, todo pago va de saldo negativo a positivo con importe > 0, y el número de pagos coincide con la búsqueda por fuerza bruta (KTD5).
- **Test seam:** `tests/liquidacion.test.ts` prueba el algoritmo y el orden sin ficheros. No detecta errores de lectura del grupo ni de formato de la salida, que cubre U2.
- **Verification:** todos los escenarios pasan y `pnpm typecheck` no da errores. `src/dominio/liquidacion.ts` no importa nada de Node ni de otras capas.

### U2. Orden `liquidar` y ayuda

- **Goal:** `pnpm cuentas liquidar "<grupo>"` muestra la liquidación con una línea por pago propuesto, o el mensaje de cuentas a cero, sin escribir nada.
- **Requirements:** R6, R8, R9, R10, R11, R12, R13. KTD4.
- **Dependencies:** U1.
- **Files:** `src/ordenes/liquidar.ts` (nuevo), `src/cli.ts` (fila nueva en `ORDENES` después de `saldos`), `tests/liquidar.test.ts` (nuevo), `tests/cli.test.ts` (escenario de ayuda).
- **Approach:**
  1. Copiar la validación de argumentos y el `falloDeUso` de `src/ordenes/saldos.ts` con `USO_LIQUIDAR = 'liquidar "<grupo>"'`.
  2. Leer el grupo con `leerGrupoExistente`, calcular los saldos con `calcularSaldos` y la liquidación con U1.
  3. Escribir cada pago según R6 con `formatearImporte`, o el texto exacto de R8 si la lista está vacía.
  4. Añadir la fila a `ORDENES`, con una descripción del estilo de las demás, por ejemplo "propone los pagos para dejar las cuentas a cero".
- **Patterns to follow:** `src/ordenes/saldos.ts` y `tests/saldos.test.ts` (carpeta temporal en `CUENTAS_DIR`, ayudantes `crearPiso` y `anotar`).
- **Test scenarios:**
  - Covers AE1. Grupo Ana, Bea y Carlos y cena de 10,00 € pagada por Ana → salida exacta `Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana` con `codigo: 0`.
  - Covers AE2. Grupo Ana, Bea, Carlos, Dani y Eva. Ana paga 40,00 € entre Dani y Eva y Bea paga 30,00 € solo por Carlos → `Carlos paga 30,00 € a Bea\nDani paga 20,00 € a Ana\nEva paga 20,00 € a Ana`.
  - Covers AE4. Grupo sin gastos → salida exacta `Las cuentas están a cero.` con `codigo: 0`.
  - Covers AE5. Grupo Ana, Bea y Carlos y taxi de 20,00 € pagado por Bea entre Bea y Carlos → solo `Carlos paga 10,00 € a Bea`.
  - Encuentra el grupo sin distinguir mayúsculas, tildes ni espacios.
  - No cambia el fichero del grupo: el contenido es idéntico antes y después.
  - Si el grupo no existe, falla con `No existe un grupo con el nombre "…".` y no crea la carpeta de datos.
  - Con un fichero ilegible, el mensaje es idéntico al que da `saldos` con el mismo fichero.
  - Covers AE6. Sin grupo, con un argumento de más y con una opción → `codigo: 1`, el mensaje correspondiente y `Uso: pnpm cuentas liquidar "<grupo>"`.
  - La ayuda incluye `liquidar "<grupo>"` con su descripción.
- **Test seam:** `tests/liquidar.test.ts` pasa por `ejecutar` con ficheros reales en una carpeta temporal, así que cubre lectura, cálculo y formato juntos. No cubre `src/main.ts`, que solo conecta con la terminal.
- **Verification:** todos los escenarios pasan. `pnpm cuentas ayuda` muestra la orden. Una prueba a mano con `CUENTAS_DIR` apuntando a una carpeta temporal da el mismo resultado que AE1.

---

## Verification Contract

| Comprobación | Cuándo | Qué demuestra |
|---|---|---|
| `pnpm typecheck` | después de U1 y de U2 | TypeScript estricto sin errores |
| `pnpm test` | después de U1 y de U2 | escenarios de U1 y U2 y suite existente sin regresiones |
| `pnpm cuentas ayuda` | después de U2 | la fila de `liquidar` aparece en la ayuda (R13) |
| Prueba a mano con `CUENTAS_DIR` en una carpeta temporal | después de U2 | la salida real coincide con AE1 y AE4; nunca se usa la `.cuentas/` del repo |

---

## Definition of Done

- Todas las R1–R13 se cumplen y cada AE1–AE6 está cubierta por al menos un test.
- `pnpm typecheck` y `pnpm test` pasan sin errores ni tests saltados.
- `src/dominio/liquidacion.ts` es puro y sin dependencias de ejecución. Todos los importes se calculan en céntimos enteros.
- `ARCHITECTURE.md` menciona `liquidacion.ts` en la capa de dominio.
- No queda en el diff código de intentos descartados, ni ficheros de datos, ni cambios en `calcularSaldos` o en el formato de los ficheros.
- Identificadores, mensajes y comentarios en español, con los términos de `CONTEXT.md` (`Liquidación`, `Pago propuesto`, `Miembro`).
