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

- **Objetivo:** un grupo puede pedir a la CLI la lista más corta de pagos propuestos que deja todos los saldos a cero, y la lee como frases del tipo `Bea paga 3,33 € a Ana`.
- **Medio:** dos funciones puras de dominio, una para los saldos y otra para la liquidación exacta (KTD1, KTD2), y una orden nueva que las une (KTD4).
- **Autoridad:** primero este Product Contract y la regla 10 de `docs/domain-model.md`; después los KTD del Planning Contract; después `AGENTS.md` y `ARCHITECTURE.md`. Las órdenes `saldo` y `pago registrar` no forman parte de este trabajo.
- **Perfil de ejecución:** un solo PR con U1, U2 y U3 en ese orden.
- **Condiciones de parada:** parar y preguntar si cumplir un requisito obliga a cambiar el formato del fichero del grupo o `leerGrupo`, o si el mínimo exacto no se puede calcular en un tiempo razonable para un grupo de 20 Miembros con saldo.
- **Quién termina:** `ce-work` implementa y verifica; el usuario decide cuándo se hace commit y PR.
- **Bloqueos abiertos:** ninguno.

---

## Product Contract

Preservación del Product Contract: sin cambios de alcance. La pregunta "qué lista elige la orden cuando varias son igual de cortas" se ha resuelto en planificación (KTD3) y sale de Outstanding Questions.

### Summary

Nueva orden `liquidar "<grupo>"`, que solo lee y no guarda nada. Calcula el saldo de cada Miembro a partir de los gastos del grupo y escribe la liquidación: el menor número exacto de pagos propuestos, uno por línea. Si las cuentas ya están a cero, lo dice con un mensaje fijo.

### Problem Frame

Con `gasto anotar` el grupo deja apuntado quién adelantó qué, pero la CLI no dice cómo saldar las cuentas. Hoy alguien tiene que calcular los saldos a mano y decidir quién paga a quién. Al hacerlo así suelen salir más transferencias de las necesarias, porque el método intuitivo (el que más debe paga al que más se le debe) no siempre da el mínimo.

### Key Decisions

- **Mínimo exacto, no el método intuitivo.** La regla 10 exige el menor número de pagos, y el método intuitivo a veces propone uno de más (AE1). Governs R4.
- **Solo `liquidar`; los pagos registrados llegan después.** Cada pieza sirve por sí sola y añadir pagos supone un dato guardado nuevo. (session-settled: user-directed — chosen over incluir `pago registrar` o `saldo` en este trabajo: liquidar ya sirve solo con los gastos y mantiene el alcance pequeño) Governs R3, R9.
- **Salida reproducible.** Con los mismos datos, la liquidación sale siempre igual, aunque haya varias listas igual de cortas. Así se puede probar y comparar. Governs R6.
- **Pagos de mayor a menor importe.** Lo primero que se lee es el pago más grande. (session-settled: user-directed — chosen over ordenar por quien paga y luego por quien recibe: el usuario corrigió esa propuesta) Governs R6.
- **Mensaje de cuentas a cero sin el nombre del grupo.** (session-settled: user-directed — chosen over un mensaje que incluía el nombre del grupo: el usuario fijó el texto exacto) Governs R3.
- **Sin límite de tamaño del grupo.** Los grupos de casa, viaje o cena son pequeños, así que el coste del mínimo exacto no es un problema en la práctica. Governs R4.

### Requirements

**Orden y salida**

- R1. La CLI ofrece la orden `liquidar "<grupo>"`, que aparece en `pnpm cuentas ayuda` con su uso y una descripción.
- R2. Cada pago propuesto ocupa una línea con el formato `<quien paga> paga <importe> a <quien recibe>`. El importe va en euros con dos decimales y coma, como `3,33 €`, y los nombres se escriben como están guardados en el grupo. No hay cabecera ni otras líneas.
- R3. Si todos los saldos son cero, incluido un grupo sin gastos, la orden escribe exactamente `Las cuentas están a cero.` y termina con código 0.

**Cálculo**

- R4. La liquidación tiene el menor número posible de pagos propuestos que deja todos los saldos a cero (regla 10). Todos los importes son céntimos enteros mayores que cero (reglas 1 y 2).
- R5. El saldo de cada Miembro sigue la regla 8. Hoy solo cuentan los gastos, porque el grupo aún no guarda pagos. El cálculo admite pagos registrados para que `pago registrar` lo use sin rehacerlo.
- R6. Con los mismos datos, la salida es siempre idéntica. Las líneas van de mayor a menor importe. Si hay empate de importe, van por orden alfabético de quien paga (regla 13). Si además coincide quien paga, van por orden alfabético de quien recibe.
- R7. Calcular la liquidación no cambia los datos del grupo: el fichero queda igual que antes de ejecutar la orden.

**Errores**

- R8. Los errores del usuario terminan con código 1 y un mensaje claro en español, sin excepción, igual que en `gasto anotar`: falta el nombre del grupo, sobran argumentos, se pasa una opción que la orden no conoce, el grupo no existe o su fichero no se puede leer.

**Compatibilidad**

- R9. La orden funciona con ficheros creados antes de que existieran los gastos (sin campo `gastos`), y en ellos la liquidación sale vacía (R3).

### Acceptance Examples

- AE1. El mínimo exacto gana al método intuitivo
  - **Covers R4, R6.**
  - **Given:** saldos Ana +5,00 €, Bea +4,00 €, Carlos −4,00 €, Dani −3,00 € y Eva −2,00 €. El método intuitivo propondría 4 pagos.
  - **Then:** salen 3 líneas, en este orden: `Carlos paga 4,00 € a Bea`, `Dani paga 3,00 € a Ana`, `Eva paga 2,00 € a Ana`.
- AE2. Cena con céntimos sobrantes
  - **Covers R2, R4, R5, R6.**
  - **Given:** el escenario de `docs/domain-model.md`: Ana paga una cena de 10,00 € entre Ana, Bea y Carlos.
  - **Then:** `Bea paga 3,33 € a Ana` y después `Carlos paga 3,33 € a Ana`: mismo importe, así que manda el orden alfabético de quien paga.
- AE3. Cuentas a cero
  - **Covers R3, R9.**
  - **Given:** un grupo recién creado, sin gastos.
  - **Then:** la salida es exactamente `Las cuentas están a cero.` y el código es 0.
- AE4. El importe manda sobre el orden alfabético
  - **Covers R6.**
  - **Given:** saldos Ana +5,00 €, Bea −2,00 € y Carlos −3,00 €.
  - **Then:** primero `Carlos paga 3,00 € a Ana` y después `Bea paga 2,00 € a Ana`.
- AE5. Grupo inexistente
  - **Covers R8.**
  - **When:** se ejecuta `liquidar "Nadie"` y ese grupo no existe.
  - **Then:** código 1, con un mensaje que dice que no existe el grupo.
- AE6. Liquidar no guarda nada
  - **Covers R7.**
  - **When:** se ejecuta `liquidar` dos veces sobre el mismo grupo.
  - **Then:** el fichero del grupo no cambia y las dos salidas son idénticas.

### Scope Boundaries

- Fuera: la orden `saldo`, que mostraría el saldo de cada Miembro.
- Fuera: registrar automáticamente los pagos propuestos. Según la regla 10, solo cuentan cuando se registran.
- Considerado y no construido: un límite de tamaño o un aviso para grupos grandes. Con unos 20 Miembros con saldo distinto de cero el cálculo es inmediato. A partir de 25 o 30 puede tardar mucho, pero eso se nota en el acto. Cambiaría si aparecen grupos reales de ese tamaño.
- Considerado y no construido: protección contra sumas que desborden en ficheros editados a mano con importes enormes. `leerGrupo` ya exige enteros seguros por gasto, y llegar al límite exige miles de billones de euros.

#### Deferred to Follow-Up Work

- La orden `pago registrar`. Decidirá cómo se guardan los pagos en el fichero del grupo. Tendrá que cambiar `leerGrupo` (`src/almacen.ts`), que hoy descarta los campos que no conoce, y `guardarGrupo`, para que `gasto anotar` no borre los pagos. Le pasará esos pagos al cálculo de saldos de U1.
- Probar el escenario "Liquidar y pagar" de `docs/domain-model.md`, en el que se registran los pagos propuestos y la liquidación nueva sale vacía. Depende de `pago registrar`.
- Extraer a un módulo común la lectura del grupo con sus mensajes de error, que U3 copia de `src/ordenes/gasto-anotar.ts`.

### Outstanding Questions

**Deferred to Planning**

- El texto exacto de los errores de R8. Se resuelve en U3 siguiendo el estilo de `src/ordenes/gasto-anotar.ts`.

### Sources / Research

- `docs/domain-model.md`: reglas 1, 2, 8, 9, 10 y 13, y el escenario "Liquidar y pagar".
- `src/dominio/dinero.ts`: `formatearImporte` ya escribe importes como `3,33 €`.
- `src/dominio/gasto.ts`: `repartirIgual` calcula las partes de cada gasto y `compararNombres` aplica el orden de la regla 13.
- `src/ordenes/gasto-anotar.ts`: modelo de lectura del grupo y de los mensajes de error con código 1.
- `src/almacen.ts`: `leerGrupo` lee los ficheros sin `gastos` con la lista vacía. Hoy no hay ningún campo de pagos.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Saldos en un módulo de dominio propio, con los pagos como entrada opcional.** `src/dominio/saldo.ts` recibe los miembros, los gastos y una lista de pagos registrados que hoy siempre llega vacía. Un pago registrado en dominio solo tiene quien paga, quien recibe y el importe en céntimos. Es un tipo de dominio, no un formato guardado, así que `pago registrar` puede definir el fichero sin tocar este cálculo. Implementa R5.
- KTD2. **Mínimo exacto por partición en subgrupos de suma cero.** Si los saldos distintos de cero se reparten en *k* subgrupos que suman cero cada uno, la liquidación necesita *n − k* pagos, y ese es el mínimo. El cálculo busca el mayor *k* con programación dinámica sobre subconjuntos de los Miembros con saldo distinto de cero: unos 2ⁿ·n pasos, inmediato con n = 20. Los Miembros con saldo cero se quitan antes y nunca aparecen en una línea. Se descartó el método intuitivo (el que más debe paga al que más se le debe) porque incumple R4, como muestra AE1. Implementa R4 y la Key Decision "Sin límite de tamaño del grupo".
- KTD3. **Construcción fija cuando hay varias listas igual de cortas.** Antes del cálculo, los Miembros se ordenan con `compararNombres`, de modo que el orden de `miembros` y de `gastos` en el fichero no influye. La partición se reconstruye recorriendo la programación dinámica hacia atrás: en cada paso se quita el Miembro más tardío en orden alfabético que conserve el óptimo, y los subgrupos se cortan donde la suma acumulada vuelve a cero. Dentro de cada subgrupo, el que más debe paga al que más se le debe por el menor de los dos importes, y los empates se rompen con `compararNombres`. Así un subgrupo de *m* Miembros se salda con *m − 1* pagos, cada pago va de un saldo negativo a uno positivo y ninguna pareja se repite. Al final las líneas se ordenan según R6. Por ejemplo, con Ana +2, Bea +2, Carlos −2 y Dani −2 salen `Carlos paga 2,00 € a Ana` y `Dani paga 2,00 € a Bea`. Implementa R6.
- KTD4. **La orden copia el patrón de `gasto anotar`.** `src/ordenes/liquidar.ts` lee las opciones con `leerArgumentos(args, [])` y lee el grupo con el mismo bloque de errores. Los errores de uso terminan con la línea `Uso: pnpm cuentas …`; los de grupo inexistente o ilegible no la llevan. La orden y la función de dominio llevan nombres distintos para que no choquen al importar. Implementa R1, R7, R8 y R9.

### High-Level Technical Design

Flujo de una ejecución:

```mermaid
flowchart TB
  A[ejecutar en src/cli.ts] --> B[orden liquidar: leerArgumentos y leerGrupo]
  B -->|error de uso o de grupo| E[codigo 1 con mensaje]
  B --> C[saldo.ts: saldos por Miembro, regla 8]
  C --> D[liquidacion.ts: pagos propuestos mínimos y ordenados]
  D -->|lista vacía| Z["Las cuentas están a cero."]
  D --> L[una línea por pago con formatearImporte]
```

Esquema del cálculo de la liquidación. Es orientativo, no una especificación:

```text
entrada: saldos por Miembro (céntimos, suman cero)
1. quitar los saldos cero; ordenar los Miembros con compararNombres → n Miembros
2. para cada subconjunto S (máscara de bits): suma(S) y mejor(S) =
     max sobre i en S de mejor(S sin i), + 1 si suma(S) = 0
   → k = mejor(todos), pagos mínimos = n − k
3. reconstruir los k subgrupos recorriendo mejor() hacia atrás: en cada paso quitar el Miembro
   más tardío en orden alfabético que conserve el óptimo; cortar donde la suma acumulada es cero
   (KTD3). O(n²) pasos, sin enumerar subconjuntos de subconjuntos
4. en cada subgrupo: mientras queden saldos, el que más debe paga al que más se le debe
   min(deuda, crédito); empates por compararNombres
5. ordenar las líneas: importe desc, quien paga, quien recibe (R6)
```

### Assumptions

- Los grupos reales tienen como mucho unos 20 Miembros con saldo distinto de cero (Key Decision "Sin límite de tamaño del grupo"; riesgo abajo).
- `leerGrupo` garantiza que pagador y participantes coinciden exactamente con nombres de `miembros`, así que los saldos se pueden indexar por el nombre guardado.

### Risks

- **Grupos grandes.** El coste crece como 2ⁿ. Con más de unos 25 Miembros con saldo, la orden puede tardar mucho; hacia 30 puede agotar la memoria y terminar con una excepción en vez de un mensaje con código 1. Es una orden de solo lectura, así que no daña datos. Hoy se acepta (Scope Boundaries). Si se convierte en un problema real, el arreglo es un límite con un error claro, no cambiar en silencio al método intuitivo, porque eso incumpliría R4.

---

## Implementation Units

### U1. Saldos de un grupo

- **Goal:** función pura que devuelve el saldo en céntimos de cada Miembro a partir de los gastos y de los pagos registrados.
- **Requirements:** R5 (KTD1).
- **Dependencies:** ninguna.
- **Files:** crear `src/dominio/saldo.ts`; crear `tests/saldo.test.ts`.
- **Approach:**
  1. Para cada gasto: sumar el importe al pagador y restar a cada participante la parte que le da `repartirIgual`.
  2. Para cada pago registrado: sumar el importe a quien paga y restarlo a quien recibe (regla 8).
  3. Devolver un saldo por cada Miembro del grupo, también los que tienen cero.
- **Patterns to follow:** el comentario de cabecera que cita las reglas y las funciones puras sin importar de Node de `src/dominio/gasto.ts`.
- **Test scenarios:**
  - Covers AE2. Cena de 10,00 € que paga Ana entre Ana, Bea y Carlos: Ana +666, Bea −333, Carlos −333.
  - Taxi de 20,00 € que paga Bea entre Bea y Carlos: el saldo de Ana es 0.
  - Grupo sin gastos ni pagos: todos los saldos son 0.
  - Pagador que no participa: recibe todo el importe a su favor y no tiene parte.
  - Gasto con un solo participante que es el pagador: ningún saldo cambia.
  - Un pago registrado de Bea a Ana por 333 tras la cena: Ana +333, Bea 0, Carlos −333.
  - Pago mayor que la deuda: los dos saldos cambian de signo.
  - En todos los casos los saldos suman cero (regla 9).
- **Verification:** los tests de `tests/saldo.test.ts` pasan y el módulo no importa nada de Node ni de otras capas.

### U2. Liquidación exacta y ordenada

- **Goal:** función pura que, a partir de los saldos, devuelve la lista mínima de pagos propuestos ya ordenada.
- **Requirements:** R4, R6 (KTD2, KTD3).
- **Dependencies:** ninguna para el código; los tests construyen los saldos a mano.
- **Files:** crear `src/dominio/liquidacion.ts`; crear `tests/liquidacion.test.ts`.
- **Approach:**
  1. Aplicar el esquema del High-Level Technical Design.
  2. Cada pago propuesto lleva quien paga, quien recibe y el importe en céntimos.
  3. Usar `compararNombres` de `src/dominio/gasto.ts` para todos los desempates.
- **Execution note:** escribir primero los tests de AE1 y de los empates, que fijan el comportamiento que el código debe reproducir.
- **Patterns to follow:** `src/dominio/gasto.ts` (funciones puras, orden alfabético con `compararNombres`).
- **Test scenarios:**
  - Covers AE1. Ana +500, Bea +400, Carlos −400, Dani −300, Eva −200 → 3 pagos: Carlos→Bea 400, Dani→Ana 300, Eva→Ana 200, en ese orden.
  - Covers AE4. Ana +500, Bea −200, Carlos −300 → Carlos→Ana 300 y después Bea→Ana 200.
  - Empate entre particiones: Ana +200, Bea +200, Carlos −200, Dani −200 → Carlos→Ana 200 y Dani→Bea 200.
  - Subgrupo sin partición posible: Ana +500, Bea +300, Carlos −400, Dani −400 → 3 pagos: Carlos→Ana 400, Dani→Bea 300 y Dani→Ana 100.
  - Mismo deudor con dos pagos del mismo importe: Ana +100, Bea +100, Carlos −200 → Carlos→Ana 100 y después Carlos→Bea 100 (desempate por quien recibe).
  - Todos los saldos cero, o lista vacía → lista vacía.
  - Miembros con saldo cero entre otros con saldo: nunca aparecen en un pago.
  - Mismos saldos con los Miembros en otro orden de entrada → resultado idéntico.
  - Nombres con tildes y mayúsculas (`Ángel`, `bea`, `Carlos`): el orden sigue la regla 13.
  - Propiedad: para varios conjuntos de saldos, aplicar los pagos propuestos deja todos los saldos a cero, cada importe es mayor que cero y el número de pagos es *n − k*, con *k* comprobado por fuerza bruta en grupos de hasta 7 Miembros.
  - Grupo de 20 Miembros con saldos distintos de cero y sin subgrupos de suma cero → 19 pagos, y el test termina dentro del tiempo por defecto de vitest. Por ejemplo, 19 Miembros con saldos +1, +2, +4, … +2¹⁸ céntimos y un vigésimo con la suma en negativo.
- **Verification:** los tests de `tests/liquidacion.test.ts` pasan, sin importar nada de Node.

### U3. Orden `liquidar` y documentación

- **Goal:** la orden `liquidar "<grupo>"` disponible en la CLI y en la ayuda, con la salida de R2 y R3 y los errores de R8.
- **Requirements:** R1, R2, R3, R7, R8, R9 (KTD4). AE1 a AE6 de principio a fin.
- **Dependencies:** U1, U2.
- **Files:** crear `src/ordenes/liquidar.ts`; modificar `src/cli.ts`, añadiendo una fila a la tabla de órdenes; modificar `ARCHITECTURE.md`, añadiendo `saldo.ts` y `liquidacion.ts` a la lista de `src/dominio/`; crear `tests/liquidar.test.ts`; modificar `tests/cli.test.ts` para comprobar la ayuda.
- **Approach:**
  1. Leer los argumentos sin opciones permitidas y exigir exactamente un posicional.
  2. Leer el grupo con el mismo bloque y los mismos mensajes que `src/ordenes/gasto-anotar.ts`, incluido el `try/catch` alrededor de `leerGrupo`.
  3. Calcular los saldos (U1, sin pagos) y la liquidación (U2).
  4. Si la lista está vacía, devolver `Las cuentas están a cero.`; si no, una línea por pago unida con saltos de línea, con `formatearImporte`.
  5. No llamar nunca a `guardarGrupo`.
- **Patterns to follow:** `src/ordenes/gasto-anotar.ts` (`falloDeUso`, `detalle`, mensajes de grupo); los ayudantes `cuentas`, `texto` y carpeta temporal de `tests/gasto-anotar.test.ts`.
- **Test scenarios:**
  - Covers AE1. Se anotan gastos de un solo participante: Ana paga 3,00 € por Dani, Ana paga 2,00 € por Eva y Bea paga 4,00 € por Carlos. Salida exacta: `Carlos paga 4,00 € a Bea\nDani paga 3,00 € a Ana\nEva paga 2,00 € a Ana`, con código 0.
  - Covers AE2. Cena de 10,00 € que paga Ana entre todos → `Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana`.
  - Covers AE3. Grupo recién creado → salida exacta `Las cuentas están a cero.`, código 0.
  - Grupo cuyos gastos se compensan (Ana paga 5,00 € por Bea y Bea paga 5,00 € por Ana) → `Las cuentas están a cero.`
  - Fichero sin campo `gastos` escrito a mano → `Las cuentas están a cero.` (R9).
  - Covers AE5. `liquidar "Nadie"` → código 1, mensaje de que no existe el grupo, sin línea `Uso:`.
  - Sin nombre de grupo → código 1, mensaje de que falta el nombre y la línea `Uso: pnpm cuentas liquidar "<grupo>"`.
  - Dos posicionales → código 1, mensaje de que sobra el argumento y la línea `Uso:`.
  - Una opción como `--importe 3` → código 1, `Opción desconocida: --importe` y la línea `Uso:`.
  - Fichero con JSON roto → código 1, mensaje de que el grupo no se puede leer.
  - El nombre del grupo escrito con otras mayúsculas o sin tildes (`piso lavapies`) encuentra el grupo.
  - Covers AE6. Dos ejecuciones seguidas: el texto del fichero es idéntico antes y después, y las dos salidas coinciden.
  - La ayuda incluye el uso `liquidar "<grupo>"` y su descripción.
- **Verification:** `pnpm cuentas liquidar "<grupo>"`, probado a mano con `CUENTAS_DIR` en una carpeta temporal, da las salidas de AE1 a AE3. `ARCHITECTURE.md` nombra los dos módulos nuevos.

---

## Verification Contract

| Comprobación | Comando | Cuándo |
|---|---|---|
| Tipos | `pnpm typecheck` | después de cada unidad |
| Tests | `pnpm test` | después de cada unidad; al final pasan todos, también los que ya existían |
| Prueba a mano | `CUENTAS_DIR=<carpeta temporal> pnpm cuentas liquidar "<grupo>"` y `pnpm cuentas ayuda` | al terminar U3, nunca con la `.cuentas/` del repo |

---

## Definition of Done

- U1, U2 y U3 cumplen su Verification, y `pnpm typecheck` y `pnpm test` pasan sin errores.
- Cada AE del Product Contract tiene al menos un test que lo cubre.
- `src/dominio/saldo.ts` y `src/dominio/liquidacion.ts` no importan módulos de Node ni de otras capas, y todos los importes se calculan en céntimos enteros.
- Ningún test ni prueba a mano ha usado la `.cuentas/` del repo.
- Identificadores, mensajes y documentación en español, con los términos de `CONTEXT.md` (`Miembro`, `Pago propuesto`, `Liquidación`).
- No queda código de intentos descartados ni ayudantes sin usar en el diff.
