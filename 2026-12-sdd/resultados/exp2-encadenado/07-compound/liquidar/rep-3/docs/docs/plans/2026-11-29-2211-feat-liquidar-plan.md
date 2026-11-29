---
title: Liquidar las cuentas de un grupo - Plan
type: feat
date: 2026-11-29
topic: liquidar
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Liquidar las cuentas de un grupo - Plan

## Goal Capsule

- **Objetivo:** un grupo sabe, con una sola orden, quién tiene que pagar a quién y cuánto para dejar todos los saldos a cero con el menor número de pagos posible.
- **Medio:** una función pura de dominio calcula la Liquidación mínima y determinista a partir de los saldos (KTD1, KTD2, KTD3), y una orden nueva la escribe siguiendo el patrón de `saldos` (KTD4).
- **Autoridad:** el Product Contract manda sobre el comportamiento. Los KTD del Planning Contract mandan sobre el mecanismo dentro de lo que dicen sus R. La regla 10 de `docs/domain-model.md` define qué es una liquidación. `AGENTS.md`, `ARCHITECTURE.md` y `CONTEXT.md` fijan las convenciones del repositorio y el vocabulario.
- **Perfil de ejecución:** un solo PR desde la rama de trabajo, con las unidades en el orden U1 → U2 → U3.
- **Condiciones de parada:** parar y preguntar en dos casos:
  - la comparación con fuerza bruta de U1 encuentra un caso en que la lista no es la más corta y no se explica por un error del propio test;
  - cumplir AE1–AE6 obliga a cambiar el resultado de algún test existente.
- **Quién termina:** el ejecutor de `ce-work` implementa y verifica. El commit, el push y el PR los decide el usuario.
- **Bloqueos abiertos:** ninguno.

---

## Product Contract

Product Contract preservation: añadido AE6 para fijar R3, cuya elección delegó el usuario en la planificación. Las dos Outstanding Questions quedan resueltas en KTD2 y U3, y se ha añadido el límite de tamaño conocido a Dependencies / Assumptions. No cambia ninguna R.

### Summary

Nueva orden `liquidar "<grupo>"` que calcula la Liquidación del grupo a partir de los saldos y escribe un Pago propuesto por línea, por ejemplo `Bea paga 3,33 € a Ana`.
La lista es siempre la más corta posible, sale en un orden fijo y no cambia nada en disco.

### Problem Frame

La orden `saldos` ya dice cuánto pone o debe cada Miembro frente al grupo.
Pero no dice quién le tiene que dar dinero a quién, y con más de tres o cuatro miembros resolverlo a mano es lento y suele acabar en más pagos de los necesarios.
La regla 10 ya define la Liquidación, pero ninguna orden la calcula.

### Key Decisions

- **Mínimo exacto, no aproximado.** El reparto habitual (el que más debe paga al que más se le debe) a veces propone un Pago de más (AE2), y la regla 10 pide el menor número. Governs R2.
- **Lista determinista cuando hay varias igual de cortas.** El usuario dejó la elección al criterio del agente. Se elige la que pone a pagar primero, dentro de cada subgrupo que se salda entre sí, a quien más debe hacia quien más se le debe, y los empates se resuelven por orden alfabético (regla 13). Governs R3.
- **Orden de las líneas por importe.** Governs R5. (session-settled: user-directed — chosen over ordenar por orden alfabético de quien paga y luego de quien recibe: el usuario prefiere ver primero los pagos más grandes)
- **Texto exacto cuando no hay nada que pagar.** Governs R6. (session-settled: user-directed — chosen over `Las cuentas ya están a cero.`: el usuario fijó el texto `Las cuentas están a cero.`)

### Requirements

**Cálculo de la liquidación**

- R1. La Liquidación se calcula a partir de los saldos del grupo tal como los calcula hoy `saldos` (regla 8), y calcularla no escribe ni cambia ningún fichero (regla 10).
- R2. La lista tiene el menor número de Pagos propuestos que deja todos los saldos a cero.
- R3. Con los mismos saldos, la orden devuelve siempre la misma lista, aunque haya varias igual de cortas.
- R4. Cada Pago propuesto va de un Miembro con saldo negativo a otro con saldo positivo, tiene un importe mayor que cero en céntimos enteros (reglas 1 y 2), y un Miembro con saldo cero no aparece en ningún Pago propuesto.

**Salida de la orden**

- R5. La orden escribe una línea por Pago propuesto con la forma `<quien paga> paga <importe> a <quien recibe>`, con el importe en el formato de la CLI (`3,33 €`), ordenadas de mayor a menor importe; con el mismo importe, por orden alfabético de quien paga, y con el mismo importe y el mismo pagador, por orden alfabético de quien recibe (regla 13).
- R6. Si la Liquidación sale vacía, la orden escribe exactamente `Las cuentas están a cero.` y termina con código 0.
- R7. Los nombres salen tal como se guardaron en el grupo.

**Errores y ayuda**

- R8. La orden recibe exactamente un argumento, el nombre del grupo, y se comporta como `saldos` ante los errores: falta el grupo, sobra un argumento, opción desconocida, el grupo no existe o su fichero no se puede leer. En todos estos casos termina con código 1 y un mensaje claro.
- R9. `pnpm cuentas ayuda` muestra la orden `liquidar "<grupo>"` con una descripción corta.

### Acceptance Examples

- AE1. Cena del escenario de `docs/domain-model.md`
  - **Covers R2, R5.**
  - **Given:** el grupo Ana, Bea y Carlos, con una cena de 10,00 € que paga Ana entre los tres (saldos: Ana +6,66 €, Bea -3,33 € y Carlos -3,33 €).
  - **When:** se ejecuta `liquidar`.
  - **Then:** salen dos líneas, en este orden: `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`.
- AE2. El reparto habitual no basta
  - **Covers R2, R5.**
  - **Given:** el grupo Ana, Bea, Carlos, Dani, Elena y Fede, con un gasto de 6,00 € que paga Ana entre Carlos y Dani y otro de 4,00 € que paga Bea entre Elena y Fede (saldos: Ana +6,00 €, Bea +4,00 €, Carlos -3,00 €, Dani -3,00 €, Elena -2,00 € y Fede -2,00 €).
  - **When:** se ejecuta `liquidar`.
  - **Then:** salen cuatro líneas, en este orden: `Carlos paga 3,00 € a Ana`, `Dani paga 3,00 € a Ana`, `Elena paga 2,00 € a Bea` y `Fede paga 2,00 € a Bea`. El reparto habitual, con los empates por orden alfabético, da cinco: Carlos paga a Ana, y Dani ya paga a Bea porque a ella se le debe más que lo que le queda a Ana.
- AE3. Mismo importe y mismo pagador
  - **Covers R5.**
  - **Given:** el grupo Ana, Bea y Carlos, con un gasto de 1,00 € que paga Ana solo para Carlos y otro de 1,00 € que paga Bea solo para Carlos.
  - **When:** se ejecuta `liquidar`.
  - **Then:** salen `Carlos paga 1,00 € a Ana` y luego `Carlos paga 1,00 € a Bea`.
- AE4. Nada que pagar
  - **Covers R6.**
  - **Given:** un grupo sin gastos, u otro cuyo único gasto lo paga un Miembro solo para sí mismo.
  - **When:** se ejecuta `liquidar`.
  - **Then:** la salida es exactamente `Las cuentas están a cero.` y el código es 0.
- AE5. Calcular no cambia nada
  - **Covers R1, R3.**
  - **Given:** el grupo de AE2.
  - **When:** se ejecuta `liquidar` dos veces seguidas.
  - **Then:** las dos salidas son idénticas y el fichero del grupo no ha cambiado.
- AE6. Varias listas igual de cortas
  - **Covers R3, R5.**
  - **Given:** el grupo Ana, Bea, Carlos, Dani y Elena, con saldos Ana +2,00 €, Bea +2,00 €, Carlos -1,00 €, Dani -1,00 € y Elena -2,00 €. Hay dos listas de tres Pagos: una con Elena pagando a Ana y otra con Elena pagando a Bea.
  - **When:** se ejecuta `liquidar`.
  - **Then:** salen tres líneas, en este orden: `Elena paga 2,00 € a Ana`, `Carlos paga 1,00 € a Bea` y `Dani paga 1,00 € a Bea`.

### Scope Boundaries

- Registrar Pagos queda fuera. Cuando exista, los Pagos registrados contarán a través del saldo (regla 8) y esta orden no tendrá que cambiar su comportamiento. El escenario "liquidar y pagar" de `docs/domain-model.md` se podrá probar entonces.
- No se ofrece registrar de golpe los Pagos propuestos ni guardar la Liquidación.
- No hay opciones de formato (JSON, tabla) ni de redondeo: la orden no tiene opciones.
- Se consideró y no se construye un límite de tamaño, ni un cálculo aproximado para grupos grandes. Los grupos reales son pequeños (ver Dependencies / Assumptions). Cambiaría la decisión que alguien use grupos de más de 20 Miembros con saldo distinto de cero.

### Dependencies / Assumptions

- Los grupos son pequeños (un piso, un viaje, una cena), hasta unas 15–20 personas. El cálculo exacto (KTD1) es instantáneo hasta unos 20 Miembros con saldo distinto de cero y tarda alrededor de un segundo con 25. A partir de 28 puede tardar varios segundos o quedarse sin memoria. `grupo crear` no limita el número de miembros, y se acepta ese límite sin ponerle tope.
- `calcularSaldos` (`src/dominio/saldo.ts`) devuelve un saldo por Miembro en céntimos y los saldos suman cero (regla 9). Hoy solo cuenta Gastos, porque aún no hay Pagos registrados.

### Sources / Research

- `docs/domain-model.md`: reglas 1, 2, 8, 9, 10 y 13, y el escenario "Liquidar y pagar".
- `CONTEXT.md`: términos Liquidación y Pago propuesto.
- `src/ordenes/saldos.ts`: modelo de lectura de argumentos, apertura del grupo y mensajes de error que R8 reutiliza.
- `src/dominio/saldo.ts`: `calcularSaldos`, entrada de la Liquidación, y su forma de ordenar (`b.centimos - a.centimos || compararNombres(...)`).
- `src/dominio/dinero.ts`: `formatearImporte` (333 → `3,33 €`). No sirve `formatearSaldo`, que añade `+`.
- `src/dominio/gasto.ts`: `compararNombres`, orden alfabético de la regla 13.
- `tests/saldos.test.ts` y `tests/saldo.test.ts`: forma de probar una orden con `ejecutar` y una carpeta temporal en `CUENTAS_DIR`, y un dominio puro con un `grupo()` local.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Mínimo por el mayor número de subgrupos de saldo cero, calculado sobre subconjuntos.** El número mínimo de Pagos es igual a los Miembros con saldo distinto de cero menos el mayor número de subgrupos disjuntos cuyos saldos suman cero. Ese máximo se calcula con una tabla sobre todos los subconjuntos de esos Miembros, en tiempo proporcional a 2ⁿ·n. Enumerar las particiones sería mucho más lento: se cuelga hacia 12–15 Miembros, frente a unos 24 ms con 20 en la tabla, según la medición del análisis de casos. Implementa R2, R4.
- KTD2. **Partición canónica: el primer Miembro alfabético va en el subgrupo más pequeño posible.** Se toman los Miembros con saldo distinto de cero por orden alfabético (`compararNombres`). Mientras queden Miembros, el primero se salda dentro del subgrupo de saldo cero más pequeño que lo contenga y que deje el resto con el máximo de subgrupos (KTD1). Si hay varios del mismo tamaño, gana el primero comparando sus nombres en orden alfabético. Un subgrupo elegido así ya no se puede dividir en otros de saldo cero. Implementa R3 y es lo que fija AE6.
- KTD3. **Dentro de cada subgrupo, quien más debe paga a quien más se le debe.** El importe de cada Pago es lo menor de las dos cantidades, y los empates de importe se deciden por orden alfabético. Como el subgrupo no se puede dividir, salen exactamente sus miembros menos uno. Implementa la Key Decision "Lista determinista" (Governs R3) y R4.
- KTD4. **El dominio devuelve la lista ya ordenada y la orden solo la escribe.** La función de dominio devuelve los Pagos propuestos (quien paga, quien recibe, céntimos) en el orden de R5, y no depende del orden en que vengan los saldos. `src/ordenes/liquidar.ts` redacta las líneas y el texto de R6, porque los mensajes van en la capa de órdenes según `ARCHITECTURE.md`. Implementa R5, R6, R7.

### High-Level Technical Design

Pseudocódigo orientativo del cálculo, no una especificación de implementación:

```text
liquidar(saldos):
  miembros = saldos con centimos != 0, por orden alfabético (regla 13)
  si no hay miembros: devolver []
  suma[S]  = suma de centimos de los miembros de S, para cada subconjunto S
  max[S]   = mayor número de subgrupos de saldo cero en que se parte S
             (max[S] = mayor max[S sin i] para i en S, +1 si suma[S] == 0)
  restantes = todos
  mientras restantes no esté vacío:
    m = primer miembro alfabético de restantes
    G = subconjunto de restantes que contiene m, con suma[G] == 0
        y max[restantes - G] == max[restantes] - 1;
        el más pequeño y, si empatan, el primero por nombres (KTD2)
    pagos += saldar(G)          # quien más debe → quien más se le debe (KTD3)
    restantes = restantes - G
  devolver pagos ordenados por importe desc, quien paga, quien recibe (R5)
```

### Assumptions

- Ningún grupo válido tiene dos Miembros con la misma clave de nombre (regla 3, que valida `leerGrupo`). Por eso `compararNombres` nunca empata entre dos Miembros, y el orden de R5 y las elecciones de KTD2 y KTD3 son totales.

---

## Implementation Units

### U1. Liquidación mínima en el dominio

- **Goal:** una función pura que, dados los saldos de un grupo, devuelve la Liquidación mínima, determinista y ordenada.
- **Requirements:** R2, R3, R4, R5 (orden), AE1, AE2, AE3, AE6. KTD1, KTD2, KTD3, KTD4.
- **Dependencies:** ninguna.
- **Files:**
  - crear `src/dominio/liquidacion.ts`;
  - crear `tests/liquidacion.test.ts`.
  - Los tests de dominio comprueban el cálculo y el orden sin pasar por la CLI. No ven el formato de las líneas.
- **Approach:**
  1. Recibir la lista de `Saldo` que devuelve `calcularSaldos`, y descartar los que valen cero.
  2. Ordenar los Miembros con `compararNombres` antes de calcular, para que el resultado no dependa del orden de entrada.
  3. Calcular la tabla de KTD1, elegir la partición con KTD2 y saldar cada subgrupo con KTD3.
  4. Ordenar el resultado según R5 (KTD4), con un comparador del estilo del de `calcularSaldos`.
  5. Usar solo enteros. No importar módulos de Node ni de otras capas.
- **Execution note:** implementar el dominio con los tests primero. La comparación con fuerza bruta es la prueba de que la lista es mínima.
- **Patterns to follow:** `src/dominio/saldo.ts` (función pura, comentario de cabecera con las reglas que implementa, comparador); `tests/saldo.test.ts` (constructor `grupo()` local).
- **Test scenarios:**
  - Covers AE1. Saldos Ana +666, Bea -333 y Carlos -333 dan Bea→Ana 333 y Carlos→Ana 333, en ese orden.
  - Covers AE2. Saldos Ana +600, Bea +400, Carlos -300, Dani -300, Elena -200 y Fede -200 dan cuatro Pagos: Carlos→Ana 300, Dani→Ana 300, Elena→Bea 200 y Fede→Bea 200.
  - Covers AE3. Saldos Ana +100, Bea +100 y Carlos -200 dan Carlos→Ana 100 y luego Carlos→Bea 100.
  - Covers AE6. Saldos Ana +200, Bea +200, Carlos -100, Dani -100 y Elena -200 dan Elena→Ana 200, Carlos→Bea 100 y Dani→Bea 100.
  - Todos los saldos a cero, o una lista vacía, dan una lista vacía.
  - Un Miembro con saldo cero mezclado (Ana +100, Bea 0, Carlos -100) no aparece: sale solo Carlos→Ana 100.
  - Un saldo de un céntimo (Ana +1, Bea -1) da Bea→Ana 1.
  - Los mismos saldos en otro orden de entrada (al revés, y barajados) dan exactamente la misma lista.
  - Nombres con tildes y mayúsculas siguen la regla 13: con saldos Ángel +100, bea +100 y Carlos -200, Carlos paga primero a Ángel y luego a bea.
  - Comparación con fuerza bruta: con varios cientos de grupos aleatorios de 2 a 7 Miembros, el número de Pagos coincide con el mínimo exhaustivo. Los grupos salen de un generador con semilla fija y sin dependencias, y sus saldos suman cero. El mínimo exhaustivo es n menos el mayor número de bloques de saldo cero, recorriendo todas las particiones.
  - Para esos mismos grupos aleatorios, cada Pago va de saldo negativo a positivo con importe mayor que cero, y aplicar todos los Pagos deja todos los saldos a cero (R4).
  - Un grupo de 20 Miembros con saldo distinto de cero termina dentro del tiempo por defecto de un test.
- **Verification:** todos los escenarios pasan y la comparación con fuerza bruta no encuentra ninguna diferencia.

### U2. Orden `liquidar` en la CLI

- **Goal:** la orden `liquidar "<grupo>"` abre el grupo, calcula la Liquidación con U1 y escribe las líneas o el texto de cuentas a cero.
- **Requirements:** R1, R5, R6, R7, R8, R9, AE1–AE6. KTD4. Las Key Decisions "Orden de las líneas por importe" y "Texto exacto" (Governs R5, R6) son session-settled.
- **Dependencies:** U1.
- **Files:**
  - crear `src/ordenes/liquidar.ts`;
  - modificar `src/cli.ts`;
  - crear `tests/liquidar.test.ts`.
  - Los tests pasan por `ejecutar` con un `CUENTAS_DIR` temporal: ven la orden de punta a punta, incluidas la lectura del fichero y la ayuda, pero no el proceso de Node.
- **Approach:**
  1. Copiar la estructura de `src/ordenes/saldos.ts`: la constante `USO_LIQUIDAR = 'liquidar "<grupo>"'`, `leerArgumentos(args, [])`, los mensajes de grupo que falta y de argumento que sobra, `abrirGrupo` y un `falloDeUso` propio.
  2. Pasar los saldos de `calcularSaldos(apertura.grupo)` a la función de U1.
  3. Escribir cada Pago como `${pagador} paga ${formatearImporte(centimos)} a ${receptor}`, unidos por saltos de línea. Si la lista está vacía, devolver `exito("Las cuentas están a cero.")`.
  4. Añadir la fila `["liquidar"]` a `ORDENES` en `src/cli.ts`, después de `saldos`, con una descripción como "propone los pagos que dejan las cuentas a cero".
- **Patterns to follow:** `src/ordenes/saldos.ts` y `tests/saldos.test.ts` (con sus `cuentas`, `crearPiso`, `fichero` y `texto` locales, y los casos de error y de fichero intacto).
- **Test scenarios:**
  - Covers AE1. Grupo Ana, Bea y Carlos, gasto de 10,00 € de Ana entre los tres: la salida es `Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana`, con código 0.
  - Covers AE2. Seis Miembros y los dos gastos de AE2 (`--participantes Carlos,Dani` y `Elena,Fede`): salen las cuatro líneas en el orden de AE2.
  - Covers AE3. Dos gastos de 1,00 € para Carlos, de Ana y de Bea: salen `Carlos paga 1,00 € a Ana` y luego `Carlos paga 1,00 € a Bea`.
  - Covers AE6. Construir los saldos de AE6 con gastos: Ana paga 1,00 € solo para Carlos, Ana paga 1,00 € solo para Elena, Bea paga 1,00 € solo para Dani y Bea paga 1,00 € solo para Elena. Salen las tres líneas de AE6.
  - Covers AE4. Un grupo recién creado da exactamente `Las cuentas están a cero.` con código 0.
  - Covers AE4. Un grupo cuyo único gasto paga Ana solo para Ana da el mismo texto.
  - Covers AE5. Dos ejecuciones seguidas dan la misma salida, y el contenido del fichero del grupo es idéntico antes y después.
  - Los nombres salen como se escribieron al crear el grupo, aunque la orden se ejecute con el nombre del grupo en otra grafía (`piso lavapies`).
  - Error: sin argumentos, código 1 con "Falta el nombre del grupo." y el uso.
  - Error: con dos posicionales, código 1 con "Sobra el argumento" y el uso.
  - Error: con una opción desconocida (`--formato json`), código 1 con el mensaje de `leerArgumentos` y el uso.
  - Error: con un grupo que no existe, código 1 con el mensaje de `abrirGrupo`.
  - Error: con un fichero de grupo dañado, código 1 con el mensaje de `abrirGrupo`.
  - `ayuda` contiene la fila `liquidar "<grupo>"` con su descripción.
- **Verification:** todos los escenarios pasan, y `pnpm cuentas ayuda` con un `CUENTAS_DIR` temporal muestra la orden.

### U3. Documentación de la capa de dominio

- **Goal:** `ARCHITECTURE.md` nombra el fichero nuevo de dominio.
- **Requirements:** sin R propia. Resuelve la pregunta del brainstorm sobre la documentación.
- **Dependencies:** U1.
- **Files:** modificar `ARCHITECTURE.md`.
- **Approach:** añadir `liquidacion.ts (liquidación mínima a partir de los saldos)` a la lista de ficheros de `src/dominio/` del diagrama de capas. `docs/domain-model.md` ya define la Liquidación en la regla 10 y no cambia.
- **Test expectation:** none -- solo documentación.
- **Verification:** la lista de ficheros de `src/dominio/` de `ARCHITECTURE.md` coincide con los ficheros que existen.

---

## Verification Contract

| Comprobación | Qué prueba | Cuándo |
|---|---|---|
| `pnpm typecheck` | TypeScript estricto sin errores | después de U1 y de U2 |
| `pnpm test` | los tests nuevos de U1 y U2 y todos los existentes | después de U1 y de U2 |
| `pnpm cuentas ayuda` con `CUENTAS_DIR` apuntando a una carpeta temporal | R9 a mano | al terminar U2 |
| `pnpm cuentas liquidar "<grupo>"` sobre un grupo de prueba en esa carpeta temporal, nunca en la `.cuentas/` del repo | AE1 y AE4 a mano | al terminar U2 |

---

## Definition of Done

- U1, U2 y U3 están hechas, y sus escenarios de test existen y pasan.
- `pnpm typecheck` y `pnpm test` pasan sin errores.
- AE1–AE6 se cumplen a través de `ejecutar`.
- La comparación con fuerza bruta de U1 no encuentra ninguna lista más larga que el mínimo.
- No queda en el diff código de intentos abandonados, como un cálculo aproximado o una enumeración de particiones descartada.
- No se ha escrito nada en la `.cuentas/` del repo.
