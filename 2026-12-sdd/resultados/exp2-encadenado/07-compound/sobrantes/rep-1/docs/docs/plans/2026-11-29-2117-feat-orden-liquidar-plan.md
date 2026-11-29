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

- **Objetivo:** un miembro puede pedir cómo dejar a cero las cuentas de su grupo y recibe la lista más corta de pagos propuestos, lista para hacerlos.
- **Medio:** una función pura de dominio busca la liquidación mínima y elige entre las mínimas con una regla fija (KTD1, KTD2). Una orden `liquidar` nueva la muestra (KTD4).
- **Autoridad:** mandan los requisitos R1–R10 y las reglas de `docs/domain-model.md`, sobre todo la 10. Por debajo, las KTD mandan sobre el mecanismo y las convenciones de `AGENTS.md` y `ARCHITECTURE.md` sobre la forma del código.
- **Perfil de ejecución:** un solo PR con U1, U2 y U3, en ese orden.
- **Condiciones de parada:** parar y preguntar si alguna regla de `docs/domain-model.md` contradice R1–R10, si hiciera falta cambiar el formato del fichero de datos o si sacar la lectura común (U2) cambiara algún mensaje de `gasto anotar` o de `saldos`.
- **Quién termina:** `ce-work` o una persona implementa, verifica con el Verification Contract y entrega el PR.

---

## Product Contract

### Summary

Se añade la orden `pnpm cuentas liquidar "<grupo>"`. Parte de los mismos saldos que enseña `saldos` y propone el menor número de pagos que los deja todos a cero. Escribe un pago propuesto por línea, por ejemplo `Bea paga 3,33 € a Ana`. Si no hace falta ningún pago, responde `Las cuentas están a cero.`.

### Problem Frame

`saldos` dice cuánto debe cada miembro y cuánto le deben, pero no cómo saldarlo. El grupo tiene que inventarse los pagos a mano, y lo normal es que haga más de los necesarios o que se equivoque en algún importe. La regla 10 y el glosario de `CONTEXT.md` ya definen la liquidación y el pago propuesto, pero ninguna orden los calcula.

### Requirements

**Cálculo**

- R1. La liquidación sale de los saldos del grupo, que se calculan igual que en la orden `saldos` y siempre en céntimos enteros.
- R2. La liquidación tiene el menor número de pagos propuestos posible (regla 10). Es el mínimo exacto: no vale una aproximación que a veces añade un pago de más.
- R3. Si se registran todos los pagos propuestos, todos los saldos quedan a cero. Cada pago propuesto va de un miembro con saldo negativo a otro con saldo positivo, por un importe mayor que cero.
- R4. Si hay varias liquidaciones igual de cortas, se elige la que hace que el mayor deudor pague al mayor acreedor. Cuando los saldos empatan, se desempata por orden alfabético según la regla 13. La misma entrada da siempre la misma salida.

**Salida**

- R5. Hay una línea por pago propuesto con la forma `<quien paga> paga <importe> a <quien recibe>`, por ejemplo `Bea paga 3,33 € a Ana`. Los nombres salen como están guardados. El importe va sin signo, con coma decimal y `€`, como en el resto de la CLI.
- R6. Las líneas van de mayor a menor importe. Si dos importes son iguales, se ordenan alfabéticamente por quien paga y, si también coincide quien paga, por quien recibe, siempre según la regla 13.
- R7. Si no hace falta ningún pago, la salida es exactamente `Las cuentas están a cero.` y el código es 0.
- R8. La salida contiene solo las líneas de los pagos propuestos, sin cabecera ni total.

**Errores, ayuda y efectos**

- R9. El grupo se busca por su nombre igual que en `saldos`, sin distinguir mayúsculas ni tildes. Si falta el grupo, sobra un argumento, llega una opción desconocida, o el grupo no existe o no se puede leer, la orden termina con código 1 y el mismo tipo de mensaje que `saldos`. La orden aparece en `pnpm cuentas ayuda`.
- R10. Calcular la liquidación no cambia nada: el fichero del grupo queda igual (regla 10).

### Acceptance Examples

- AE1. **Covers R3, R5, R6.** **Given** la cena del dominio: Ana paga 10,00 € a repartir entre Ana, Bea y Carlos (saldos Ana +6,66 €, Bea -3,33 €, Carlos -3,33 €). **When** se ejecuta `liquidar`. **Then** la salida es exactamente `Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana`. Los dos importes son iguales, así que Bea va antes por orden alfabético.
- AE2. **Covers R7.** **Given** un grupo recién creado, sin gastos. **When** se ejecuta `liquidar`. **Then** la salida es `Las cuentas están a cero.` y el código es 0.
- AE3. **Covers R2, R4.** **Given** los saldos Ana +5,00 €, Bea +5,00 €, Carlos -5,00 € y Dani -5,00 €. **When** se ejecuta `liquidar`. **Then** salen dos pagos, `Carlos paga 5,00 € a Ana` y `Dani paga 5,00 € a Bea`, en ese orden.
- AE4. **Covers R6.** **Given** una liquidación con pagos de importes distintos. **When** se ejecuta `liquidar`. **Then** el pago de mayor importe sale el primero, aunque quien paga vaya después en el orden alfabético.
- AE5. **Covers R2, R3, R4.** **Given** los saldos Ana +7,00 €, Bea +5,00 €, Carlos -5,00 €, Dani -4,00 € y Eva -3,00 €. Si se emparejara siempre al mayor deudor con el mayor acreedor saldrían 4 pagos. **When** se ejecuta `liquidar`. **Then** salen 3 pagos, `Carlos paga 5,00 € a Bea`, `Dani paga 4,00 € a Ana` y `Eva paga 3,00 € a Ana`, y al aplicarlos todos los saldos quedan a cero.
- AE6. **Covers R10.** **Given** un grupo con gastos. **When** se ejecuta `liquidar`. **Then** el fichero del grupo tiene el mismo contenido antes y después.

### Key Decisions

- **Si no hace falta ningún pago, una frase fija con código 0.** Gobierna R7. (session-settled: user-directed — chosen over una salida vacía y otras frases más largas: una salida en blanco parece un fallo, y que no haya pagos no es un error)
- **Orden por importe del pago, de mayor a menor, con desempate alfabético por quien paga.** Gobierna R6. (session-settled: user-directed — chosen over ordenar por quien paga, de mayor a menor deuda, y el orden alfabético puro: los pagos más grandes son los que más importan)
- **Desempate final por quien recibe.** Gobierna R6. Hace falta cuando un mismo miembro paga el mismo importe a dos miembros distintos, y sin él la salida no sería determinista.
- **Entre liquidaciones igual de cortas, el mayor deudor paga al mayor acreedor.** Gobierna R4. Es la propuesta más natural para quien la lee, y cuando los saldos son iguales coincide con emparejar por orden alfabético.
- **El mínimo es exacto, aunque cueste más calcularlo.** Gobierna R2. La regla 10 pide el menor número de pagos propuestos, y los grupos de este producto (un piso, un viaje, una cena) tienen pocos miembros. No se pone un límite de miembros.
- **Por ahora la liquidación sale solo de los gastos.** Gobierna R1. Los pagos registrados todavía no existen. Cuando existan, entrarán en el saldo (regla 8) y `liquidar` los tendrá en cuenta sin cambiar ningún requisito.

### Scope Boundaries

- Registrar un pago propuesto como pago, con una orden del tipo `pago registrar`, se deja para la feature de pagos.
- No se añaden opciones a `liquidar`, como elegir un miembro o limitar el número de pagos.
- No se pone un límite de miembros para el cálculo exacto. Habría que revisarlo solo si algún grupo real tardara demasiado (ver Risks).

### Sources / Research

- `docs/domain-model.md`: reglas 8, 9, 10 y 13, y el escenario «Liquidar y pagar».
- `CONTEXT.md`: los términos Liquidación y Pago propuesto, y por qué no se usa «pago» dentro de una liquidación.
- `src/dominio/saldo.ts`: `calcularSaldos`, que hoy solo cuenta los gastos.
- `src/dominio/dinero.ts`: `formatearImporte`, que da el importe sin signo.
- `src/ordenes/saldos.ts`: la orden de referencia para leer argumentos y el grupo, y para los mensajes de error.
- `docs/plans/2026-11-29-1658-feat-orden-saldos-plan.md`: sus Scope Boundaries y su KTD3 dejaron para la tercera orden que lee grupos la extracción de esa lectura.

---

## Planning Contract

**Product Contract preservation:** reestructurado, sin cambio de alcance. Las tres preguntas «Deferred to Planning» se resuelven aquí: el algoritmo y el desempate en KTD1 y KTD2, los datos de AE5 en el propio AE5 y la extracción de la lectura en KTD3. AE5 lleva ahora saldos concretos y cubre también R4.

### Key Technical Decisions

- KTD1. **El mínimo se calcula con la agrupación en grupos de suma cero.** Solo cuentan los miembros con saldo distinto de cero. Si se pueden repartir en `g` grupos cuyos saldos suman cero, bastan `m − g` pagos y no se puede hacer con menos. El máximo `g` se busca con programación dinámica sobre los subconjuntos de esos miembros (suma de cada subconjunto y número máximo de grupos), en céntimos enteros. Cubre R2. Coste: unos `2^m · m` pasos, inmediato para los grupos del producto.
- KTD2. **Cada pago se elige con el voraz «mayor deudor con mayor acreedor», pero solo si mantiene el mínimo.** En cada paso se ordenan los deudores de más a menos deuda y los acreedores de más a menos saldo, desempatando con `compararNombres` (regla 13). Se recorre primero cada deudor y, para cada uno, cada acreedor. Se acepta la primera pareja que pueda estar en un mismo grupo de suma cero de alguna agrupación óptima (KTD1). El importe es el menor de los dos valores absolutos. Después se aplica el pago y se repite. Así cada pago baja en uno los pagos que faltan y la lista final es mínima (R2), va de deudor a acreedor (R3) y es determinista (R4). Ese desempate entre agrupaciones lo pedía el brainstorm. La regla de producto que instancia es la Key Decision «el mayor deudor paga al mayor acreedor» (R4), elegida por el agente cuando el usuario delegó la decisión.
- KTD3. **La lectura del grupo y sus tres mensajes de error pasan a un módulo común de `src/ordenes/`.** La usan `gasto anotar`, `saldos` y `liquidar`. Devuelve el grupo leído o el `Resultado` de fallo ya redactado, con los mismos textos que hoy. La validación de argumentos se queda en cada orden, porque cada una tiene posicionales y opciones distintas. El plan de `saldos` dejó esta extracción para la tercera orden que leyera grupos.
- KTD4. **El dominio devuelve los pagos propuestos ya ordenados y la orden solo los redacta.** `liquidar` recibe la lista de `Saldo` que da `calcularSaldos`, no el grupo. Así se prueba con saldos escritos a mano, como AE3 y AE5, y cuando lleguen los pagos registrados solo cambiará `calcularSaldos` (R1). El orden de R6 se aplica en el dominio porque es una regla de producto, igual que el orden de `saldos`. La frase de R7 y el formato de R5 los pone la orden, con `formatearImporte`.

### High-Level Technical Design

Boceto orientativo del cálculo de KTD1 y KTD2. No es la implementación:

```text
liquidar(saldos):
  pendientes ← miembros con saldo ≠ 0
  pagos ← []
  mientras pendientes no esté vacío:
    óptimo ← máximo de grupos de suma cero de pendientes        (KTD1)
    deudores ← pendientes < 0, de más deuda a menos, desempate regla 13
    acreedores ← pendientes > 0, de más saldo a menos, desempate regla 13
    para cada d en deudores, para cada a en acreedores:
      si existe un subconjunto S de pendientes con d y a, suma(S) = 0
         y 1 + gruposMáximos(pendientes − S) = óptimo:          (KTD2)
        importe ← min(|d|, a)
        añadir «d paga importe a a»; restar importe de los dos saldos
        quitar de pendientes a quien quede a cero
        volver al mientras
  devolver pagos ordenados por importe desc, quien paga, quien recibe (R6)
```

Siempre hay al menos una pareja válida: dentro de cualquier grupo de una agrupación óptima, su mayor deudor y su mayor acreedor lo son. Así que el bucle termina con `m − g` pagos.

### Risks

- **Coste exponencial con muchos miembros.** El cálculo crece como `2^m`, donde `m` es el número de miembros con saldo distinto de cero, y se repite en cada pago. Hasta unos 15 miembros es inmediato y en torno a 20 puede tardar segundos. El brainstorm decidió no poner límite, y los grupos del producto son pequeños. Si un grupo real tardara, la señal sería que la orden se nota lenta, y entonces se revisaría la decisión.

### Sequencing

U1 crea el cálculo. U2 extrae la lectura común sin cambiar comportamiento. U3 conecta la orden y depende de U1 y U2.

---

## Implementation Units

### U1. Liquidación mínima en el dominio

- **Goal:** una función pura que, dados los saldos de un grupo, devuelve los pagos propuestos de la liquidación mínima, ya elegidos y ordenados.
- **Requirements:** R2, R3, R4, R6, y la parte de cálculo de R1. AE3 y AE5.
- **Dependencies:** ninguna.
- **Files:**
  - crear `src/dominio/liquidacion.ts`
  - crear `tests/liquidacion.test.ts`
- **Approach:**
  1. Exporta el tipo del pago propuesto (`paga`, `recibe`, `centimos`) y la función que recibe `Saldo[]` (KTD4).
  2. Implementa el máximo de grupos de suma cero (KTD1) y la elección de cada pago (KTD2), según el boceto de High-Level Technical Design.
  3. Ordena el resultado según R6 con `compararNombres`.
  4. La cabecera del fichero cita las reglas 10 y 13, como hacen los demás ficheros de `src/dominio/`.
- **Patterns to follow:** `src/dominio/saldo.ts` (función pura, orden con `compararNombres`) y su test `tests/saldo.test.ts`.
- **Test scenarios:**
  - Covers AE1. Saldos Ana +666, Bea -333 y Carlos -333 dan Bea→Ana 333 y Carlos→Ana 333, en ese orden.
  - Saldos todos a cero, o lista vacía: no sale ningún pago.
  - Covers AE3. Ana +500, Bea +500, Carlos -500 y Dani -500 dan Carlos→Ana 500 y luego Dani→Bea 500.
  - Covers AE5. Ana +700, Bea +500, Carlos -500, Dani -400 y Eva -300 dan exactamente Carlos→Bea 500, Dani→Ana 400 y Eva→Ana 300.
  - Covers AE4. Ana +1000, Bea -300 y Carlos -700 dan primero Carlos→Ana 700 y luego Bea→Ana 300.
  - Un deudor que paga el mismo importe a dos acreedores: las dos líneas se ordenan por quien recibe (R6).
  - Nombres con tildes y mayúsculas (`Ángel`, `bea`, `Carlos`) en un empate: el desempate sigue la regla 13, no el orden de los códigos de caracteres.
  - Propiedad sobre muchos saldos pequeños generados con una semilla fija, de 2 a 7 miembros que suman cero. Comprueba que aplicar los pagos deja todo a cero, que cada pago va de un saldo negativo a uno positivo con importe mayor que cero, y que el número de pagos coincide con el de una búsqueda exhaustiva escrita en el propio test. Esa búsqueda tiene que ser independiente de la programación dinámica, por ejemplo una vuelta atrás que salda un miembro en cada paso.
  - La misma entrada dos veces da exactamente la misma lista (R4).
- **Verification:** los tests de dominio pasan sin tocar ficheros y `pnpm typecheck` no da errores.

Estos tests encuentran fallos de mínimo, de elección y de orden. No encuentran fallos al leer el grupo ni al redactar las líneas: eso lo cubre U3.

### U2. Lectura común del grupo para las órdenes

- **Goal:** `gasto anotar`, `saldos` y `liquidar` leen el grupo y redactan sus errores con un único módulo, sin cambiar ningún mensaje (KTD3).
- **Requirements:** prepara R9.
- **Dependencies:** ninguna.
- **Files:**
  - crear `src/ordenes/lectura-de-grupo.ts`
  - modificar `src/ordenes/saldos.ts`
  - modificar `src/ordenes/gasto-anotar.ts`
- **Approach:**
  1. Mueve al módulo nuevo el bloque que hoy está repetido en las dos órdenes: la llamada a `leerGrupo` dentro de `try` y los mensajes de error por excepción, por `no-existe` y por `ilegible`, con los mismos textos.
  2. Mueve también `detalle(error)`. `gasto anotar` lo sigue usando para el error de guardado.
  3. Las dos órdenes llaman al módulo y devuelven tal cual el fallo que reciben.
- **Patterns to follow:** `src/ordenes/texto.ts`, que ya es un módulo compartido por las órdenes.
- **Test expectation:** ninguno nuevo. Es una refactorización sin cambio de comportamiento, y los tests de `tests/gasto-anotar.test.ts` y `tests/saldos.test.ts`, que comprueban esos mensajes, tienen que pasar sin tocarlos.
- **Verification:** `pnpm test` pasa sin modificar ningún test existente y `pnpm typecheck` no da errores.

### U3. Orden `liquidar` en la CLI

- **Goal:** `pnpm cuentas liquidar "<grupo>"` muestra la liquidación según R5–R10.
- **Requirements:** R5, R7, R8, R9, R10, y R1–R6 de punta a punta. AE1, AE2, AE4 y AE6.
- **Dependencies:** U1, U2.
- **Files:**
  - crear `src/ordenes/liquidar.ts`
  - modificar `src/cli.ts`
  - modificar `ARCHITECTURE.md`
  - crear `tests/liquidar.test.ts`
  - modificar `tests/cli.test.ts`
- **Approach:**
  1. La orden copia la validación de argumentos de `src/ordenes/saldos.ts`: ninguna opción permitida y un solo posicional. Lee el grupo con el módulo de U2.
  2. Calcula `calcularSaldos` y la liquidación de U1. Si no hay pagos, devuelve la frase de R7. Si los hay, une con saltos de línea las líneas de R5, con `formatearImporte`.
  3. Añade una fila a `ORDENES` en `src/cli.ts` con las palabras `["liquidar"]`, el uso `liquidar "<grupo>"` y una descripción corta, por ejemplo «propone los pagos que dejan las cuentas a cero».
  4. En `ARCHITECTURE.md`, añade `liquidacion.ts` a la lista de ficheros de `src/dominio/` y el módulo de lectura común al árbol de `src/ordenes/`.
- **Patterns to follow:** `src/ordenes/saldos.ts` y `tests/saldos.test.ts`, que usan una carpeta temporal en `CUENTAS_DIR` y crean los grupos y los gastos con `ejecutar`.
- **Test scenarios:**
  - Covers AE1. Crear «Piso Lavapiés» con Ana, Bea y Carlos y anotar la cena de 10,00 € que paga Ana. `liquidar "Piso Lavapiés"` da código 0 y la salida exacta `Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana`.
  - Covers AE2. Un grupo recién creado da código 0 y la salida exacta `Las cuentas están a cero.`.
  - Dos gastos que se compensan y dejan todos los saldos a cero: también `Las cuentas están a cero.`.
  - Covers AE4. Gastos con `--participantes` que dejan importes distintos (Ana paga 7,00 € por Carlos y 3,00 € por Bea): sale primero `Carlos paga 7,00 € a Ana` y luego `Bea paga 3,00 € a Ana`.
  - Un gasto con `--partes` que deja céntimos sobrantes: los importes de las líneas coinciden con los saldos que da `saldos` para el mismo grupo.
  - El grupo escrito como `piso lavapies` encuentra el grupo, y los nombres salen como están guardados (R9).
  - Errores con código 1: falta el nombre del grupo, sobra un segundo argumento, llega una opción como `--miembros` o el grupo no existe. Los mensajes son del mismo tipo que en `saldos` y, cuando es un error de uso, incluyen `Uso: pnpm cuentas liquidar "<grupo>"`.
  - Un fichero del grupo con JSON roto da código 1 y un mensaje que dice que el grupo no se puede leer.
  - Covers AE6. `liquidar` no cambia el fichero del grupo: el contenido es el mismo antes y después.
  - En `tests/cli.test.ts`, la ayuda incluye `liquidar "<grupo>"`.
- **Verification:** los tests de la orden pasan a través de `ejecutar` y `pnpm cuentas ayuda` muestra la orden. Una prueba a mano con `CUENTAS_DIR` en una carpeta temporal muestra la liquidación de la cena.

Estos tests encuentran fallos de argumentos, de lectura del fichero y de formato y orden de las líneas. No pasan por `src/main.ts`, que es la única capa sin tests según `ARCHITECTURE.md`.

---

## Verification Contract

| Comprobación | Cuándo | Qué demuestra |
|---|---|---|
| `pnpm typecheck` | Después de cada unidad | El tipado estricto se mantiene |
| `pnpm test` | Después de cada unidad | R1–R10, y que U2 no cambia `gasto anotar` ni `saldos` |
| `pnpm cuentas ayuda` y `pnpm cuentas liquidar "<grupo>"` con `CUENTAS_DIR` en una carpeta temporal | Al terminar U3 | La orden funciona de punta a punta sin tocar la `.cuentas/` del repo |

---

## Definition of Done

- R1–R10 y AE1–AE6 están cubiertos por los tests de U1 y U3, y `pnpm typecheck` y `pnpm test` pasan.
- Los tests que ya existían pasan sin cambios, también después de U2.
- No se añaden dependencias de ejecución. Los identificadores, los mensajes y los documentos están en español y usan el glosario de `CONTEXT.md`: Liquidación, Pago propuesto, Saldo y Miembro.
- `ARCHITECTURE.md` recoge `liquidacion.ts` y el módulo de lectura común.
- El fichero de datos del grupo no cambia de formato.
- En el diff no queda código de intentos descartados ni ficheros de prueba sueltos.
