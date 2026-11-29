---
title: Céntimos sobrantes para el pagador - Plan
type: feat
date: 2026-11-29
topic: sobrantes-al-pagador
artifact_contract: ce-unified-plan/v1
product_contract_source: ce-brainstorm
execution: code
---

# Céntimos sobrantes para el pagador - Plan

## Goal Capsule

- **Objetivo:** cuando un gasto a partes iguales no se divide exacto, el céntimo de más lo pone quien pagó el gasto y no quien va primero por orden alfabético. Los saldos de todos los grupos lo reflejan.
- **Medio:** el reparto a partes iguales recibe el pagador y lo pone primero al desempatar los céntimos sobrantes (KTD1, KTD2).
- **Autoridad:** el Product Contract manda sobre el comportamiento. Los KTD del Planning Contract mandan sobre el mecanismo dentro de lo que dicen sus R. `docs/domain-model.md` (que esta misma obra actualiza, R8), `CONTEXT.md`, `AGENTS.md` y `ARCHITECTURE.md` fijan las convenciones del repositorio y el vocabulario.
- **Perfil de ejecución:** un solo PR desde la rama de trabajo, con las unidades en el orden U1 → U2 → U3.
- **Condiciones de parada:** parar y preguntar en dos casos:
  - cumplir AE1–AE6 obliga a cambiar el resultado esperado de algún test que no aparece en Dependencies / Assumptions ni entre los de `tests/gasto.test.ts` que U1 reescribe;
  - algún fichero de grupo ya guardado deja de leerse o tiene que cambiar (contradiría R6).
- **Quién termina:** el ejecutor de `ce-work` implementa y verifica. El commit, el push y el PR los decide el usuario.
- **Bloqueos abiertos:** ninguno.

---

## Product Contract

Product Contract preservation: Product Contract unchanged. La Outstanding Question diferida (cómo llega el pagador al reparto) queda resuelta en KTD1.

### Summary

En un reparto a partes iguales, si el pagador participa en el gasto, se lleva el primer céntimo sobrante. Los demás céntimos sobrantes van de uno en uno, por orden alfabético, entre el resto de participantes.
Si el pagador no participa, y en los repartos por porcentajes o por partes, la regla no cambia. La regla nueva vale para todos los gastos, también para los ya anotados.

### Problem Frame

Hoy los céntimos que sobran de un reparto a partes iguales van por orden alfabético (regla 4 de `docs/domain-model.md`). En una cena de 10,00 € que paga Carlos entre Ana, Bea y Carlos, Ana pone 3,34 € solo porque su nombre va primero.
El pagador es quien ya ha adelantado el dinero, así que lo natural es que el céntimo de más lo ponga él y que los demás le deban la parte redondeada hacia abajo.

### Key Decisions

- **Solo cambia el reparto a partes iguales.** Es lo que se pidió. En porcentajes y partes ya hay un criterio con sentido: quien más pierde al redondear. Governs R5.
- **El pagador se lleva como mucho un céntimo.** Se mantiene que nadie recibe más de un céntimo de más. Governs R1, R2, R4. (session-settled: user-directed — chosen over dar al pagador todos los céntimos sobrantes: nadie debe recibir más de un céntimo de más)
- **Si el pagador no participa, no se lleva nada.** Governs R3. (session-settled: user-directed — chosen over darle al pagador una parte de 0,01 € aunque no participe: si no participa, no tiene parte)
- **La regla nueva vale también para los gastos ya anotados.** Las partes no se guardan, así que basta con recalcularlas. Governs R6. (session-settled: user-directed — chosen over aplicarla solo a los gastos nuevos: eso obligaría a guardar en cada gasto con qué regla se repartió)

### Requirements

**Reparto a partes iguales**

- R1. Si el pagador está entre los participantes y sobra al menos un céntimo, el pagador recibe un céntimo sobrante.
- R2. Los céntimos sobrantes que quedan después de R1 van de uno en uno a los demás participantes, por orden alfabético (regla 13).
- R3. Si el pagador no está entre los participantes, los céntimos sobrantes van de uno en uno a los participantes por orden alfabético (regla 13), como hasta ahora.
- R4. Ningún participante recibe más de un céntimo de más, y las partes suman exactamente el importe (regla 5).

**Lo que no cambia**

- R5. Los repartos por porcentajes y por partes reparten los céntimos sobrantes como hasta ahora: a quien más pierde al redondear y, si empatan, por orden alfabético. El pagador no cuenta.

**Gastos ya anotados**

- R6. Las partes y los saldos de los gastos ya anotados se calculan con la regla nueva, igual que los de los gastos nuevos. No hay aviso ni migración, y los ficheros de grupo que ya existen se siguen leyendo sin cambios. Las órdenes `gasto anotar`, `saldos` y `liquidar` muestran las cifras de la regla nueva.

**Documentación**

- R7. La entrada "Céntimos sobrantes" de `CONTEXT.md` describe la regla nueva.
- R8. `docs/domain-model.md` describe la regla nueva en la regla 4 y sus ejemplos, en los escenarios y en los casos límite. Esto incluye el caso de 0,01 € entre dos, en el que el pagador, si participa, es quien paga 0,01 €.

### Acceptance Examples

- AE1. El pagador participa y sobra un céntimo
  - **Covers R1, R6.**
  - **Given:** el grupo Ana, Bea y Carlos.
  - **When:** se anota una cena de 10,00 € que paga Carlos entre los tres.
  - **Then:** las partes son Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €, y los saldos son Carlos +6,66 €, Ana -3,33 € y Bea -3,33 €.
- AE2. Sobra más de un céntimo
  - **Covers R1, R2, R4.**
  - **Given:** el grupo Bea, carlos, Ángel y Dani.
  - **When:** se anota un peaje de 10,02 € que paga Dani entre los cuatro.
  - **Then:** las partes son Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €. Dani se lleva un céntimo y el otro va a Ángel por orden alfabético.
- AE3. El pagador no participa
  - **Covers R3.**
  - **Given:** el grupo Ana, Bea, Carlos y Dani.
  - **When:** se anota un gasto de 10,00 € que paga Ana entre Bea, Carlos y Dani.
  - **Then:** las partes son Bea 3,34 €, Carlos 3,33 € y Dani 3,33 €, y Ana no tiene parte.
- AE4. Importe muy pequeño
  - **Covers R1, R4.**
  - **Given:** el grupo Ana y Bea.
  - **When:** se anota un gasto de 0,01 € que paga Bea entre las dos.
  - **Then:** las partes son Ana 0,00 € y Bea 0,01 €, y ningún saldo cambia.
- AE5. Reparto por partes
  - **Covers R5.**
  - **Given:** el grupo Ana y Bea.
  - **When:** se anota un gasto de 1,00 € que paga Ana con partes Ana=1 y Bea=2.
  - **Then:** las partes son Ana 0,33 € y Bea 0,67 €, como hoy: el céntimo va a Bea, que es quien más pierde al redondear, aunque haya pagado Ana.
- AE6. Gasto anotado antes del cambio
  - **Covers R6.**
  - **Given:** un grupo guardado antes del cambio con la cena de AE1. Hoy sus saldos salen Carlos +6,67 €, Ana -3,34 € y Bea -3,33 €.
  - **When:** se ejecuta `saldos` después del cambio, sin tocar el fichero.
  - **Then:** los saldos salen como en AE1 y el fichero del grupo sigue igual.

### Scope Boundaries

- No cambian los repartos por porcentajes ni por partes (R5).
- No se guarda en cada gasto con qué regla se repartió, y no hay opción para volver a la regla antigua.
- No se avisa de que han cambiado los saldos de los grupos que ya existen.

### Dependencies / Assumptions

- Las partes no se guardan: se recalculan a partir del gasto cada vez que hacen falta para el mensaje de `gasto anotar` y para los saldos. Por eso la regla nueva llega sola a los gastos ya anotados (R6).
- Todavía no hay órdenes para registrar pagos ni para borrar gastos. Si existieran pagos registrados con las cifras antiguas, la liquidación propondría pagos de unos céntimos para cuadrar. Se acepta ese efecto.
- Algunos tests cambian a propósito su resultado esperado: los escenarios 1 y 2 de `tests/gasto-anotar.test.ts` y "mezcla gastos a partes iguales y con pesos" de `tests/saldo.test.ts`. Allí Carlos pasa de +6,66 € a +6,65 € y Ana de -3,37 € a -3,36 €. Que cambie cualquier otro test sería una señal de alarma.

### Sources / Research

- `docs/domain-model.md`: reglas 4, 5 y 13, el escenario de la cena y los casos límite.
- `CONTEXT.md`: entradas "Céntimos sobrantes" y "Pagador".
- `src/dominio/gasto.ts`: `repartirIgual` delega en `repartirPorPesos` con todos los pesos a 1, y `partesDelGasto` recalcula las partes de un gasto guardado.
- `src/dominio/saldo.ts`: `calcularSaldos` resta `partesDelGasto` a cada participante de cada gasto.
- `docs/plans/2026-11-29-2155-feat-reparto-desigual-plan.md`: plan que unificó el reparto a partes iguales con el reparto por pesos.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **El pagador es un argumento obligatorio del reparto a partes iguales.** `repartirIgual` pasa a recibir el pagador además del importe y los participantes, y `partesDelGasto` le pasa `gasto.pagador`. Es obligatorio para que ninguna llamada se quede con la regla antigua por olvido. Un pagador que no está entre los participantes da el reparto de R3. Implementa R1, R3 y R6.
- KTD2. **El pagador se pone primero al desempatar, no en un paso aparte.** En un reparto a partes iguales todos los participantes pierden lo mismo al redondear, así que hoy los sobrantes los decide solo el orden alfabético. Basta con que el orden de desempate ponga primero al pagador si participa y después al resto por orden alfabético (regla 13). El reparto por pesos se queda con el desempate solo alfabético (R5), así que esa preferencia es un parámetro interno que solo usa el reparto a partes iguales y no se expone en `repartirPorPesos`. R4 se cumple solo, porque cada participante premiado recibe un único céntimo. Implementa R1, R2 y R4.
- KTD3. **No cambia nada de lo que se guarda.** Ni `anotarGasto` ni el formato del fichero de grupo cambian: las partes se siguen calculando al leer, y así la regla nueva llega sola a los gastos ya anotados. Implementa R6.

### High-Level Technical Design

Pseudocódigo orientativo del desempate, no una especificación de implementación:

```text
repartirIgual(importe, participantes, pagador):
  base de cada uno = importe / n, redondeado hacia abajo
  sobrantes = importe - base * n          # siempre menos que n
  orden = [pagador si participa] + resto de participantes por orden alfabético
  los primeros `sobrantes` de `orden` reciben base + 1
  devolver las partes por orden alfabético, como hoy
```

---

## Implementation Units

### U1. Regla de dominio: el pagador desempata primero

- **Goal:** el reparto a partes iguales da el primer céntimo sobrante al pagador cuando participa.
- **Requirements:** R1, R2, R3, R4, R5, R6. Los Key Decisions "El pagador se lleva como mucho un céntimo", "Si el pagador no participa, no se lleva nada" y "La regla nueva vale también para los gastos ya anotados" gobiernan estas R.
- **Dependencies:** ninguna.
- **Files:**
  - `src/dominio/gasto.ts`
  - `tests/gasto.test.ts`
- **Approach:**
  1. Añadir el pagador a `repartirIgual` (KTD1) y el desempate con el pagador primero (KTD2) en el cálculo común que ya usa `repartirPorPesos`, sin cambiar la firma pública de `repartirPorPesos`.
  2. `partesDelGasto` pasa `gasto.pagador` en el caso sin pesos.
  3. Actualizar el comentario de cabecera del reparto en `gasto.ts`, que hoy describe solo la regla alfabética.
  4. Actualizar las llamadas a `repartirIgual` en `tests/gasto.test.ts` y los títulos que dicen "el céntimo que sobra es para Ana".
- **Execution note:** escribir primero los tests de la regla nueva y verlos fallar.
- **Patterns to follow:** el bloque `describe("repartirIgual")` de `tests/gasto.test.ts`, incluido su test que recorre importes y número de participantes.
- **Test scenarios:**
  - Covers AE1. 1000 céntimos entre Ana, Bea y Carlos con pagador Carlos: Ana 333, Bea 333, Carlos 334.
  - Covers AE2. 1002 céntimos entre Bea, carlos, Ángel y Dani con pagador Dani: Ángel 251, Bea 250, carlos 250, Dani 251.
  - Covers AE3. 1000 céntimos entre Bea, Carlos y Dani con pagador Ana: Bea 334, Carlos 333, Dani 333.
  - Covers AE4. 1 céntimo entre Ana y Bea con pagador Bea: Ana 0, Bea 1.
  - 1 céntimo entre Ana, Bea y Carlos con pagador Carlos: Carlos 1 y los demás 0.
  - Un solo participante que es el pagador: se lleva todo el importe.
  - Recorrido de importes de 1 a 2000 y de 1 a 6 participantes, con cada participante como pagador y con un pagador que no participa:
    - las partes suman el importe;
    - la diferencia entre la mayor y la menor es como mucho 1;
    - si el pagador participa y sobra algo, su parte es la mayor.
  - Covers AE5. `repartirPorPesos(100, ["Ana", "Bea"], [1, 2])` sigue dando Ana 33 y Bea 67. Este test ya existe y tiene que seguir pasando sin cambios.
  - El test que compara `repartirPorPesos` con pesos iguales y `repartirIgual` pasa a usar un pagador que no participa, y sigue dando el mismo resultado.
  - `partesDelGasto` de un gasto sin pesos pagado por Carlos entre Ana, Bea y Carlos da Carlos 334.
- **Verification:** los tests de `tests/gasto.test.ts` pasan y `pnpm typecheck` no da errores.

### U2. Saldos y órdenes con la regla nueva

- **Goal:** los tests de las órdenes y de los saldos reflejan la regla nueva, también para un grupo guardado antes del cambio.
- **Requirements:** R1, R2, R6.
- **Dependencies:** U1.
- **Files:**
  - `tests/gasto-anotar.test.ts`
  - `tests/saldo.test.ts`
  - `tests/saldos.test.ts`
- **Approach:**
  1. Cambiar los resultados esperados que la regla nueva cambia a propósito (ver Dependencies / Assumptions), con sus títulos y el comentario de `tests/saldo.test.ts` que hace las cuentas a mano.
  2. Añadir el test de AE6 en `tests/saldos.test.ts`.
- **Patterns to follow:** el test "usa el peso de cada participante en los gastos que lo tienen" de `tests/saldos.test.ts`, que escribe el fichero del grupo con `writeFileSync` antes de ejecutar `saldos`.
- **Test scenarios:**
  - Covers AE1. `gasto anotar` de la cena de 10,00 € que paga Carlos entre todos: el mensaje dice `Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.` y el gasto guardado no cambia de forma.
  - Covers AE2. `gasto anotar` del peaje de 10,02 € que paga Dani: `Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`
  - El test de `tests/saldo.test.ts` que mezcla la cena que paga Carlos y un gasto con porcentajes da Carlos +665, Bea -329 y Ana -336, y sigue sumando cero.
  - Covers AE6. Un fichero de grupo escrito a mano con la cena de AE1, sin pesos, da con `saldos` `Carlos +6,66 €`, `Ana -3,33 €` y `Bea -3,33 €`, y el fichero no cambia después de ejecutar la orden.
- **Verification:** `pnpm test` pasa, y ningún test fuera de los citados en Dependencies / Assumptions y de los de `tests/gasto.test.ts` que U1 reescribe ha cambiado su resultado esperado.

### U3. Documentación del dominio

- **Goal:** el glosario y el modelo de dominio describen la regla nueva.
- **Requirements:** R7, R8.
- **Dependencies:** U1.
- **Files:**
  - `CONTEXT.md`
  - `docs/domain-model.md`
- **Approach:**
  1. `CONTEXT.md`, entrada "Céntimos sobrantes": en un reparto a partes iguales, el primero va al pagador si participa y el resto va por orden alfabético. En porcentajes y partes van a quien más pierde al redondear.
  2. `docs/domain-model.md`, regla 4: añadir la regla del pagador para el reparto a partes iguales. El primer ejemplo pasa a tener pagador, por ejemplo la cena que paga Carlos de AE1.
  3. `docs/domain-model.md`, casos límite: en el caso de 0,01 € entre dos, quien paga 0,01 € es el pagador si participa. En el caso del pagador que no participa, decir que los sobrantes van por orden alfabético.
  4. El escenario de la cena que paga Ana no cambia de cifras, porque Ana es a la vez pagadora y primera por orden alfabético. Revisar que su texto no atribuya el céntimo al orden alfabético.
- **Test expectation:** none -- es documentación. Las reglas que describe las prueban U1 y U2.
- **Verification:** ninguna frase de `CONTEXT.md` ni de `docs/domain-model.md` dice que en un reparto a partes iguales los sobrantes van solo por orden alfabético cuando el pagador participa.

---

## Verification Contract

| Comprobación | Cuándo | Qué demuestra |
|---|---|---|
| `pnpm typecheck` | después de U1 y al final | la firma nueva de `repartirIgual` está bien usada en `src/` y en `tests/` |
| `pnpm test` | después de cada unidad | R1–R6 a través de AE1–AE6 |
| `pnpm cuentas gasto anotar` y `pnpm cuentas saldos` a mano, con `CUENTAS_DIR` en una carpeta temporal | al final | AE1 de punta a punta en la CLI real |

---

## Definition of Done

- U1, U2 y U3 terminadas, cada una con su verificación cumplida.
- `pnpm typecheck` y `pnpm test` pasan.
- Solo han cambiado su resultado esperado los tests citados en Dependencies / Assumptions y los de `tests/gasto.test.ts` que U1 reescribe: el bloque `describe("repartirIgual")`, la comparación con `repartirPorPesos` a pesos iguales y `partesDelGasto` sin pesos.
- Ningún fichero de grupo ni el formato guardado ha cambiado (R6).
- No queda en el diff código de intentos abandonados ni comentarios que describan la regla antigua.
