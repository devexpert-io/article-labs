---
title: Reparto desigual de gastos - Plan
type: feat
date: 2026-11-29
topic: reparto-desigual
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Reparto desigual de gastos - Plan

## Goal Capsule

- **Objetivo:** un grupo puede anotar un gasto en el que a cada participante le toca una parte distinta, por porcentajes o por partes, y los saldos del grupo lo reflejan al céntimo.
- **Medio:** cada gasto guarda los pesos de sus participantes y una única función de reparto por pesos calcula las partes para el mensaje y para los saldos (KTD1, KTD2).
- **Autoridad:** el Product Contract manda sobre el comportamiento; los KTD del Planning Contract mandan sobre el mecanismo dentro de lo que dicen sus R; `AGENTS.md`, `ARCHITECTURE.md` y `docs/domain-model.md` fijan las convenciones del repositorio.
- **Perfil de ejecución:** un solo PR desde la rama de trabajo, con las unidades en el orden U1 → U6.
- **Condiciones de parada:** parar y preguntar si algún test existente de reparto a partes iguales tiene que cambiar su resultado esperado (contradiría R8) o si un fichero de grupo ya guardado deja de leerse (contradiría R12).
- **Quién termina:** el ejecutor de `ce-work` implementa y verifica; el commit, el push y el PR los decide el usuario.
- **Bloqueos abiertos:** ninguno.

---

## Product Contract

### Summary

`gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20` y `--partes Ana=2,Bea=1` como alternativas a `--participantes`. La lista dice quién participa y con qué peso. El importe se reparte en proporción a esos pesos con una regla de céntimos sobrantes que incluye la regla 4 actual como caso de pesos iguales.

### Problem Frame

Hoy todo gasto se reparte a partes iguales entre sus participantes (regla 4 de `docs/domain-model.md`). Cuando a un miembro le toca más que a otro, por ejemplo una habitación más grande o alguien que pidió el doble en una cena, el grupo no tiene forma de anotarlo y los saldos salen mal o hay que compensarlos a mano con otros gastos.

### Key Decisions

- **Céntimos sobrantes por mayor resto, con empate alfabético.** Cada participante recibe su parte redondeada hacia abajo y el sobrante va a quien más perdió al redondear. Con pesos iguales da lo mismo que la regla 4, así que hay una sola regla de reparto. Governs R7, R8. (session-settled: user-directed — chosen over repartir el sobrante por orden alfabético como en la regla 4: daría el céntimo a quien menos le toca)
- **Solo pesos enteros positivos.** Los porcentajes no admiten decimales y un 0 es un error: quien no paga no aparece en la lista. Governs R3, R4. (session-settled: user-directed — chosen over porcentajes con decimales o admitir el 0: complican la lectura y chocan con la coma que separa los miembros)
- **Una sola forma de reparto por gasto.** `--participantes`, `--porcentajes` y `--partes` se excluyen entre sí. Governs R2. (session-settled: user-directed — chosen over permitir `--participantes` junto a una lista de pesos si coinciden: redundante y obliga a definir qué pasa si no coinciden)

### Requirements

**Opciones de `gasto anotar`**

- R1. `gasto anotar` acepta `--porcentajes` y `--partes` con una lista `Nombre=entero` separada por comas, y los participantes del gasto son exactamente los miembros de esa lista.
- R2. Si aparecen dos o más de `--participantes`, `--porcentajes` y `--partes`, la orden falla con código 1 y un mensaje que pide elegir una.
- R3. Cada peso es un entero mayor que cero; un 0, un negativo, un decimal (`33,5`) o una entrada sin la forma `Nombre=entero` hacen fallar la orden con código 1.
- R4. Los valores de `--porcentajes` suman exactamente 100; si no, la orden falla con código 1.
- R5. Los nombres de la lista se validan igual que en `--participantes`: tienen que ser miembros del grupo, no pueden estar vacíos ni repetidos, y se comparan sin mayúsculas, tildes ni signos (regla 3).
- R6. El pagador puede no estar en la lista, igual que con `--participantes`.

**Regla de reparto**

- R7. Cada participante recibe su parte exacta (importe × peso / suma de pesos) redondeada hacia abajo al céntimo; los céntimos que sobran van de uno en uno a los participantes con mayor resto, y si empatan, por orden alfabético (regla 13).
- R8. El reparto a partes iguales es el caso de pesos iguales de R7, y sus resultados no cambian para ningún gasto existente.
- R9. Las partes de un gasto con reparto desigual suman exactamente su importe (regla 5) y una parte de 0,00 € es válida cuando el importe es muy pequeño.
- R10. La regla de R7 sustituye a la regla 4 en `docs/domain-model.md`, con los ejemplos de AE1 y AE2, y se prueba con tests.

**Saldos, datos y mensajes**

- R11. Los saldos del grupo usan el reparto de cada gasto, igual o desigual.
- R12. Los gastos y los ficheros de grupo anotados antes de esta feature se siguen leyendo y cuentan como reparto a partes iguales.
- R13. El mensaje de confirmación tiene el mismo formato que con el reparto a partes iguales: `Partes:` seguido de cada participante y su importe, por orden alfabético, sin mostrar porcentajes ni pesos.
- R14. La ayuda y el uso de `gasto anotar` mencionan las dos opciones nuevas.

### Acceptance Examples

- AE1. **Covers R7, R13.** **Given** un grupo con Ana y Bea, **when** Ana anota 10,00 € con `--partes Ana=2,Bea=1`, **then** las partes son Ana 6,67 € y Bea 3,33 €.
- AE2. **Covers R7.** **Given** un grupo con Ana y Bea, **when** se anota 1,00 € con `--partes Ana=1,Bea=2`, **then** las partes son Ana 0,33 € y Bea 0,67 €: el céntimo sobrante va a Bea, que tiene mayor resto (0,67 frente a 0,33).
- AE3. **Covers R1, R7.** **Given** un grupo con Ana, Bea y Carlos, **when** se anota 10,00 € con `--porcentajes Ana=50,Bea=30,Carlos=20`, **then** las partes son Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.
- AE4. **Covers R7.** **Given** el mismo grupo, **when** se anota 0,05 € con `--porcentajes Ana=50,Bea=30,Carlos=20`, **then** las partes son Ana 0,03 €, Bea 0,01 € y Carlos 0,01 €: Ana y Bea empatan en resto y gana Ana por orden alfabético.
- AE5. **Covers R8.** **Given** el mismo grupo, **when** se anota 10,00 € con `--partes Ana=1,Bea=1,Carlos=1`, **then** las partes son las mismas que a partes iguales: Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €.
- AE6. **Covers R2.** **When** se pasan `--participantes Ana,Bea` y `--partes Ana=2,Bea=1` en la misma orden, **then** falla con código 1 y no se anota nada.
- AE7. **Covers R3, R4.** **When** se pasa `--porcentajes Ana=50,Bea=30` (suma 80), `--partes Ana=0,Bea=1` o `--porcentajes Ana=33,5,Bea=66,5`, **then** cada orden falla con código 1 y no se anota nada.
- AE8. **Covers R11.** **Given** el gasto de AE1 pagado por Ana, **when** se consultan los saldos, **then** Ana tiene +3,33 € y Bea -3,33 €.

### Scope Boundaries

- Editar el reparto de un gasto ya anotado: un gasto no se edita (ciclo de vida del gasto en `docs/domain-model.md`).
- Repartir por importes fijos (`Ana=12,50`).
- Porcentajes o partes con decimales.
- Mostrar los porcentajes o los pesos en el mensaje de confirmación o en los saldos.

### Sources

- `src/dominio/gasto.ts`: `repartirIgual` y `anotarGasto`, la regla de reparto y la validación de participantes actuales.
- `src/dominio/saldo.ts`: `calcularSaldos` recalcula las partes de cada gasto con `repartirIgual`.
- `src/ordenes/gasto-anotar.ts`: lectura de opciones y mensaje de confirmación (`Partes: ...`).
- `tests/gasto-anotar.test.ts`: el formato actual del mensaje de confirmación.
- `ARCHITECTURE.md`, sección Datos: las features que añaden datos al grupo aceptan los ficheros anteriores.

Product Contract preservation: restructured, no scope change: las dos preguntas de `Outstanding Questions` (Deferred to Planning) quedan resueltas por KTD1 (cómo se guarda el reparto) y KTD4 (mensajes de error), y la sección se retira.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **El gasto guarda `pesos`, una lista opcional de enteros en el mismo orden que `participantes`; sin `pesos`, el gasto se reparte a partes iguales.** Mantiene la regla de `ARCHITECTURE.md` de no guardar partes sino recalcularlas, y los ficheros anteriores se leen sin migración. Un gasto anotado sin `--porcentajes` ni `--partes` no lleva el campo, así que su JSON queda idéntico al de hoy. No se guarda si los pesos vinieron como porcentajes o como partes: para repartir es lo mismo. Covers R11, R12.
- KTD2. **Una sola función pura de reparto por pesos en `src/dominio/gasto.ts`, y `repartirIgual` pasa a ser ese reparto con todos los pesos a 1.** Una función `partesDelGasto(gasto)` elige pesos o partes iguales, y la usan tanto `calcularSaldos` como el mensaje de `gasto anotar`. Así el mensaje y los saldos no pueden divergir. Devuelve las partes por orden alfabético (regla 13), como `repartirIgual` hoy. Implementa la Key Decision de céntimos sobrantes; cita R7, R8, R13.
- KTD3. **La función de reparto calcula productos y restos con `BigInt` y devuelve céntimos como `number`.** `importeCentimos × peso` puede pasar de `Number.MAX_SAFE_INTEGER` con pesos grandes, y la regla 1 prohíbe calcular con decimales. Cada parte es como mucho el importe, así que cabe en un `number`. Cita R7, R9.
- KTD4. **La lectura y validación de cada entrada `Nombre=entero` va en el dominio; la orden solo comprueba que no se combinen opciones y separa la lista por comas.** Es el mismo reparto de trabajo que hoy con `--participantes`: la orden hace `split(",")` y `anotarGasto` valida los nombres. El dominio recibe la forma (`porcentajes` o `partes`) y las entradas en texto. Cada entrada se parte por el último `=`. Una entrada sin `=` da un error que dice que cada entrada tiene la forma `Nombre=entero`, sin decimales; así `Ana=33,5` (que se separa en `Ana=33` y `5`) se explica sola. Cita R2, R3, R4, R5.
- KTD5. **`leerGrupo` valida `pesos` cuando existe: una lista de enteros positivos seguros con la misma longitud que `participantes`; si no, el grupo es `ilegible`.** Sigue el patrón de `problemaDelGasto` en `src/almacen.ts`. No comprueba que los porcentajes sumen 100, porque no se guarda la forma (KTD1). Cita R12.

### High-Level Technical Design

Reparto por pesos con mayor resto. Pseudocódigo orientativo, no es la implementación:

```text
repartir(importe, participantes, pesos):
  total = suma(pesos)
  para cada participante i:
    exacto_i = importe * peso_i            (entero grande)
    base_i   = exacto_i div total          (redondeo hacia abajo)
    resto_i  = exacto_i mod total          (todos sobre el mismo denominador: se comparan directamente)
  sobrantes = importe - suma(base_i)       (siempre < número de participantes)
  orden = participantes por resto_i descendente; empate -> orden alfabético (regla 13)
  los `sobrantes` primeros de `orden` reciben base_i + 1
  devolver partes por orden alfabético
```

Con todos los pesos a 1 todos los restos empatan y el sobrante va por orden alfabético: es exactamente la regla 4 actual (R8).

```mermaid
flowchart TB
  A[gasto anotar: --participantes / --porcentajes / --partes] -->|U5: exclusión y split| B[anotarGasto: valida nombres y pesos]
  B -->|U2| C[Gasto con pesos opcionales]
  C -->|U3| D[(fichero del grupo)]
  C --> E[partesDelGasto]
  D -->|leerGrupo valida pesos| F[calcularSaldos]
  F --> E
  E -->|U1| G[repartir por pesos]
  E --> H[mensaje Partes: ...]
```

### Considered and Not Built

- Guardar la forma del reparto (porcentajes o partes) junto a los pesos: nada de lo pedido la muestra ni la necesita (R13, Scope Boundaries). Cambiaría si se pide mostrar los porcentajes; entonces haría falta un campo nuevo y los gastos anteriores no lo tendrían.
- Tope a los valores de `--partes`: con KTD3 no hay desbordamiento y R3 no pide límite. Cambiaría si aparece un caso real de pesos absurdos.

---

## Implementation Units

### U1. Regla de reparto por pesos

- **Goal:** las partes de un gasto se calculan en proporción a sus pesos con el reparto por mayor resto, y el reparto a partes iguales sale igual que hoy.
- **Requirements:** R7, R8, R9, R10; AE1–AE5. Implementa la Key Decision de céntimos sobrantes (Governs R7, R8).
- **Dependencies:** ninguna.
- **Files:** `src/dominio/gasto.ts`, `tests/gasto.test.ts`, `docs/domain-model.md`.
- **Approach:**
  1. Añadir la función de reparto por pesos (KTD2, KTD3) según el High-Level Technical Design.
  2. Reescribir `repartirIgual` como el caso de pesos 1, sin cambiar su firma, para que el resto del código siga igual hasta U4.
  3. En `docs/domain-model.md`, sustituir la regla 4 por la regla de R7 con los ejemplos de AE1 y AE2. Ajustar el caso límite "siempre sobran menos céntimos que participantes", que sigue siendo cierto, y la línea "Un gasto se reparte a partes iguales" de Relationships o Core Concepts si la hay.
- **Execution note:** escribir primero los tests de la regla con los ejemplos de los AE.
- **Patterns to follow:** `repartirIgual` y sus tests en `tests/gasto.test.ts` (incluido el test de propiedad que comprueba que las partes suman el importe).
- **Test scenarios:**
  - Covers AE1. 1000 céntimos, Ana peso 2 y Bea peso 1 → Ana 667, Bea 333.
  - Covers AE2. 100 céntimos, Ana peso 1 y Bea peso 2 → Ana 33, Bea 67.
  - Covers AE3. 1000 céntimos, pesos 50/30/20 → 500, 300, 200.
  - Covers AE4. 5 céntimos, pesos 50/30/20 para Ana, Bea, Carlos → Ana 3, Bea 1, Carlos 1 (empate de restos entre Ana y Bea, gana Ana).
  - Covers AE5. 1000 céntimos, pesos 1/1/1 → 334, 333, 333, igual que `repartirIgual`.
  - El empate por orden alfabético no distingue mayúsculas ni tildes: "Ángel" va antes que "Bea" con el mismo resto.
  - Las partes salen por orden alfabético aunque los participantes y pesos lleguen en otro orden.
  - 1 céntimo con pesos 1 y 1 → una parte de 1 y otra de 0 (R9).
  - Pesos enormes (por ejemplo 10^15 y 1) con un importe grande: las partes suman exactamente el importe y no hay pérdida de precisión.
  - Propiedad: para varios importes y combinaciones de pesos, las partes suman el importe y ninguna se aleja más de un céntimo de su parte exacta.
  - Los tests existentes de `repartirIgual` siguen pasando sin cambios.
- **Verification:** los tests de `tests/gasto.test.ts` pasan y `docs/domain-model.md` describe la regla nueva con sus ejemplos.

### U2. Anotar un gasto con porcentajes o partes

- **Goal:** `anotarGasto` acepta un reparto por porcentajes o por partes, valida las entradas y devuelve el gasto con sus pesos.
- **Requirements:** R1, R3, R4, R5, R6; AE7. Implementa la Key Decision de pesos enteros positivos (Governs R3, R4).
- **Dependencies:** U1.
- **Files:** `src/dominio/gasto.ts`, `tests/gasto.test.ts`.
- **Approach:**
  1. Añadir `pesos?: number[]` al tipo `Gasto` (KTD1).
  2. Añadir a `DatosDelGasto` un reparto opcional con su forma y sus entradas en texto (KTD4). Si recibe a la vez `participantes` y reparto, devuelve el mismo error que R2. La orden ya lo impide antes (U5), pero así el dominio no depende de ello.
  3. Añadir `partesDelGasto(gasto)` (KTD2): reparte por `pesos` si el gasto los tiene y a partes iguales si no.
  4. Leer cada entrada partiendo por el último `=`. Normalizar y resolver el nombre reutilizando la lógica de `resolverParticipantes` (nombre vacío, no miembro, repetido), y leer el peso como entero positivo seguro escrito solo con dígitos.
  5. Con forma `porcentajes`, comprobar que la suma es 100.
  6. Guardar `participantes` resueltos y `pesos` en el mismo orden.
- **Patterns to follow:** `resolverParticipantes` y `buscarMiembro` en `src/dominio/gasto.ts`, los mensajes de error en español, y `parsearImporte` en `src/dominio/dinero.ts` para leer números sin decimales.
- **Test scenarios:**
  - Partes `Ana=2`, `Bea=1` → gasto con participantes `["Ana","Bea"]` y pesos `[2,1]`.
  - Los nombres se resuelven como los del grupo: `ana=1`, `béa=1` → `Ana` y `Bea`.
  - El pagador no está en la lista → se anota sin error (R6).
  - Porcentajes 50+30 → error que dice que suman 80 y tienen que sumar 100.
  - Porcentajes 50+60 → mismo error con 110.
  - Peso 0 → error.
  - Peso negativo (`Ana=-1`) → error.
  - Peso decimal `Ana=33.5` → error de peso no entero.
  - Entradas `Ana=33` y `5` (de `Ana=33,5`) → error que explica la forma `Nombre=entero` sin decimales.
  - Entrada `Ana=` y entrada `=2` → error.
  - Miembro que no es del grupo → mismo mensaje que con `--participantes`.
  - Miembro repetido (`Ana=1`, `ana=2`) → mismo mensaje que con `--participantes`.
  - Una sola entrada con porcentaje 100 → gasto válido con un participante.
  - Sin reparto ni participantes → sigue repartiéndose entre todos y sin `pesos` (regla 6).
  - `partesDelGasto` de un gasto sin `pesos` da lo mismo que `repartirIgual`, y de un gasto con `pesos` da el reparto de U1.
- **Verification:** los tests de `anotarGasto` pasan, también los de antes.

### U3. Guardar y leer los pesos

- **Goal:** los pesos se guardan con el gasto y se validan al leer el fichero, y los ficheros anteriores se siguen leyendo igual.
- **Requirements:** R12.
- **Dependencies:** U2.
- **Files:** `src/almacen.ts`, `tests/gasto-anotar.test.ts`.
- **Approach:** ampliar `problemaDelGasto` con la validación de KTD5. `guardarGrupo` no cambia: escribe lo que trae el gasto, y un gasto sin `pesos` no lleva el campo (KTD1).
- **Patterns to follow:** las comprobaciones de `participantes` en `problemaDelGasto` y los casos del escenario 12 de `tests/gasto-anotar.test.ts`.
- **Test scenarios:**
  - Un fichero con un gasto sin `pesos` se lee y el gasto sigue a partes iguales (escenario 10 ampliado).
  - Fichero con `pesos` de distinta longitud que `participantes` → ilegible.
  - Fichero con un peso 0, negativo, decimal o no numérico → ilegible.
  - Fichero con `pesos` que no es una lista → ilegible.
  - Tras anotar con `--partes`, el fichero guarda `pesos`. Tras anotar sin reparto, el gasto guardado es idéntico al de hoy (el `toEqual` del escenario 1 sigue pasando).
- **Verification:** los tests del escenario 12 y los nuevos pasan sin cambiar los existentes.

### U4. Saldos con el reparto de cada gasto

- **Goal:** los saldos usan las partes de cada gasto, sean iguales o desiguales.
- **Requirements:** R11; AE8.
- **Dependencies:** U1, U2.
- **Files:** `src/dominio/saldo.ts`, `tests/saldo.test.ts`, `tests/saldos.test.ts`.
- **Approach:** `calcularSaldos` llama a `partesDelGasto` en lugar de `repartirIgual` (KTD2).
- **Patterns to follow:** los tests de `calcularSaldos` en `tests/saldo.test.ts` y los de la orden en `tests/saldos.test.ts`.
- **Test scenarios:**
  - Covers AE8. Gasto de 10,00 € pagado por Ana con pesos Ana 2 y Bea 1 → Ana +333, Bea -333.
  - Grupo con un gasto a partes iguales y otro desigual → los saldos suman cero y cada uno coincide con el cálculo a mano.
  - Integración por `ejecutar`: anotar con `--porcentajes` y luego `saldos` muestra los saldos que corresponden.
  - Los tests de saldos existentes pasan sin cambios.
- **Verification:** `tests/saldo.test.ts` y `tests/saldos.test.ts` pasan.

### U5. Opciones de `gasto anotar` y ayuda

- **Goal:** `gasto anotar` acepta `--porcentajes` y `--partes`, rechaza combinarlas y confirma con las partes calculadas.
- **Requirements:** R1, R2, R13, R14; AE6. Implementa la Key Decision de una sola forma de reparto (Governs R2).
- **Dependencies:** U1, U2, U3.
- **Files:** `src/ordenes/gasto-anotar.ts`, `src/cli.ts`, `tests/gasto-anotar.test.ts`, `tests/cli.test.ts`.
- **Approach:**
  1. Añadir `porcentajes` y `partes` a las opciones permitidas de `leerArgumentos`.
  2. Si llegan dos o más de las tres opciones, devolver un error de uso con código 1 antes de abrir el grupo.
  3. Separar la lista por comas y pasarla al dominio con su forma (KTD4).
  4. Construir el mensaje con `partesDelGasto` en lugar de `repartirIgual`; el formato no cambia (R13).
  5. Actualizar `USO_GASTO_ANOTAR` con las opciones nuevas y cambiar en `src/cli.ts` la descripción "anota un gasto repartido a partes iguales" por una que no diga solo "a partes iguales".
- **Patterns to follow:** el escenario 9 y los errores de uso de `tests/gasto-anotar.test.ts`; `falloDeUso` en `src/ordenes/gasto-anotar.ts`.
- **Test scenarios:**
  - Covers AE1. `--partes Ana=2,Bea=1` con importe 10,00 → salida `... Partes: Ana 6,67 € y Bea 3,33 €.` y código 0.
  - Covers AE3. `--porcentajes Ana=50,Bea=30,Carlos=20` con 10,00 → `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`
  - Covers AE6. `--participantes Ana,Bea --partes Ana=2,Bea=1` → código 1, mensaje que pide elegir una, y el fichero no cambia.
  - `--porcentajes` y `--partes` juntos → código 1.
  - Covers AE7. `--porcentajes Ana=50,Bea=30`, `--partes Ana=0,Bea=1` y `--porcentajes Ana=33,5,Bea=66,5` → código 1 cada uno y no se guarda nada.
  - `--partes` escrito dos veces → el error actual de opción repetida.
  - La ayuda incluye `--porcentajes` y `--partes` en el uso de `gasto anotar` (`tests/cli.test.ts`).
  - Los escenarios existentes de `tests/gasto-anotar.test.ts` pasan sin cambios.
- **Verification:** los tests de la CLI pasan y `pnpm cuentas ayuda` muestra las opciones nuevas.

### U6. Documentación del repositorio

- **Goal:** la documentación describe los datos y el vocabulario nuevos.
- **Requirements:** R10, R12.
- **Dependencies:** U3.
- **Files:** `ARCHITECTURE.md`, `CONTEXT.md`.
- **Approach:**
  1. En `ARCHITECTURE.md` (sección Datos), añadir `pesos` opcional a la lista de campos del gasto, decir que sin `pesos` el reparto es a partes iguales y cambiar la referencia a `repartirIgual` por la función de reparto de KTD2.
  2. En `CONTEXT.md`, añadir la entrada **Peso** (lo que cuenta cada participante en un reparto desigual, escrito como porcentaje o como parte) y ajustar **Parte** y **Céntimos sobrantes** si hablan solo de partes iguales.
- **Test expectation:** none -- solo documentación.
- **Verification:** los documentos usan los términos de `CONTEXT.md` y no contradicen `docs/domain-model.md`.

---

## Verification Contract

| Comprobación | Cuándo | Qué demuestra |
|---|---|---|
| `pnpm typecheck` | tras cada unidad y al final | TypeScript estricto sin errores |
| `pnpm test` | tras cada unidad y al final | las reglas de reparto, la validación, el almacén y la CLI, con los tests de antes sin cambios |
| `CUENTAS_DIR=<carpeta temporal> pnpm cuentas gasto anotar ... --partes Ana=2,Bea=1` y `pnpm cuentas saldos ...` | al final | el recorrido real de la CLI, siempre con una carpeta temporal y nunca con la `.cuentas/` del repo |
| `pnpm cuentas ayuda` | al final | R14 |

## Definition of Done

- Cada unidad U1–U6 cumple su **Verification**.
- R1–R14 tienen al menos un test o, en el caso de R10 y R14, el documento o la ayuda que los cumple; AE1–AE8 tienen su test.
- Ningún test existente cambia su resultado esperado (condición de parada del Goal Capsule).
- `pnpm typecheck` y `pnpm test` pasan.
- No queda código de intentos abandonados ni funciones sin uso; `repartirIgual` se queda solo si sigue teniendo usos.
- No se ha añadido ninguna dependencia de ejecución.
