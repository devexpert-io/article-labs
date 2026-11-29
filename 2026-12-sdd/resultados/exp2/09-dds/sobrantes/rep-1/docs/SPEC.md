# SPEC: céntimos sobrantes para el pagador

## Objetivo

Cuando un gasto se reparte a partes iguales y el importe no se divide exacto entre los participantes, los céntimos sobrantes van a la parte del **pagador**, que es quien ha adelantado el dinero.

Antes, los céntimos sobrantes se repartían de uno en uno entre los participantes por orden alfabético, sin tener en cuenta quién pagaba.

## Términos

Se usan los de `CONTEXT.md`: **Gasto**, **Importe**, **Pagador**, **Participantes**, **Parte**, **Céntimos sobrantes** y **Miembro** (nunca "usuario").

## Comportamiento

Entradas: el importe del gasto en céntimos enteros (`importeCentimos > 0`), la lista de participantes (uno o más miembros distintos) y el pagador (un miembro del grupo).

1. `base = floor(importeCentimos / n)`, donde `n` es el número de participantes.
2. `sobrantes = importeCentimos % n`. Siempre se cumple `0 ≤ sobrantes < n`.
3. **Si el pagador está entre los participantes y sobra al menos un céntimo**, el pagador recibe uno: su parte es `base + 1`. Los `sobrantes - 1` céntimos que quedan van de uno en uno, por orden alfabético, al resto de participantes (sin contar al pagador): reciben `base + 1` los primeros `sobrantes - 1` y `base` los demás.
4. **Si el pagador no está entre los participantes**, no tiene parte. Entonces los sobrantes se reparten como antes: de uno en uno a los primeros `sobrantes` participantes en orden alfabético.
5. El orden alfabético no distingue mayúsculas, tildes, espacios ni signos (se compara con `claveDeNombre`).
6. Nadie recibe más de un céntimo de más: cada parte es `base` o `base + 1`, y hay exactamente `sobrantes` partes de `base + 1`.
7. Las partes se devuelven siempre en orden alfabético (el mismo orden de la regla anterior), sea cual sea el caso.
8. Las partes suman exactamente `importeCentimos` (regla 5 del dominio).

Todo se calcula con céntimos enteros, nunca con decimales.

### Ejemplos

| Importe | Participantes | Pagador | Partes |
|---|---|---|---|
| 10,00 € | Ana, Bea, Carlos | Carlos | Ana 3,33 €, Bea 3,33 €, Carlos 3,34 € |
| 10,02 € | Ángel, Bea, carlos, Dani | Dani | Ángel 2,51 €, Bea 2,50 €, carlos 2,50 €, Dani 2,51 € |
| 10,03 € | Ángel, Bea, carlos, Dani | Dani | Ángel 2,51 €, Bea 2,51 €, carlos 2,50 €, Dani 2,51 € |
| 10,02 € | Ángel, Bea, carlos, Dani | Ángel | Ángel 2,51 €, Bea 2,51 €, carlos 2,50 €, Dani 2,50 € |
| 0,01 € | Ana, Bea, Carlos | Bea | Ana 0,00 €, Bea 0,01 €, Carlos 0,00 € |
| 10,00 € | Ana, Bea, Carlos | Dani (no participa) | Ana 3,34 €, Bea 3,33 €, Carlos 3,33 € |
| 10,02 € | Ángel, Bea, carlos, Dani | Eva (no participa) | Ángel 2,51 €, Bea 2,51 €, carlos 2,50 €, Dani 2,50 € |
| 20,00 € | Bea, Carlos | Ana (no participa) | Bea 10,00 €, Carlos 10,00 € |
| 9,99 € | Bea | Bea o cualquier otro | Bea 9,99 € |

Escenario de saldos: una cena de 10,00 € que paga Carlos entre Ana, Bea y Carlos deja estos saldos: Ana -3,33 €, Bea -3,33 € y Carlos +6,66 €. Suman cero.

## Decisiones tomadas

1. **El pagador se lleva un solo céntimo sobrante, no todos.** Si sobra más de uno, los demás van de uno en uno, por orden alfabético, al resto de participantes. Así se mantiene la garantía de que nadie recibe más de un céntimo de más, tampoco el pagador. Se descartó darle todos los sobrantes, porque su parte podría superar a las demás en hasta `n - 1` céntimos.
2. **Si el pagador no participa, se usa el orden alfabético de antes.** Se descartó darle una parte hecha solo de los sobrantes, porque el pagador que no participa no tiene parte (por ejemplo, cuando invita a los demás).
3. **Las partes no se guardan, se recalculan.** El fichero del grupo guarda cada gasto con `id`, `concepto`, `importeCentimos`, `pagador` y `participantes`, y las partes se recalculan siempre con `repartirIgual`. Por eso la regla nueva se aplica también a los gastos que ya estaban guardados: no hay migración ni distinción por fecha. Hoy solo cambia lo que se muestra al anotar, pero cuando existan saldos, los de los grupos que ya existen pueden moverse unos céntimos.
4. **El pagador se identifica por su nombre exacto.** `anotarGasto` resuelve el pagador y los participantes al nombre del miembro tal como está guardado en el grupo, y `leerGrupo` valida que lo sean. Por eso basta con comparar con `===`.

## Diseño

- Dominio (`src/dominio/gasto.ts`): una función pura
  `repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]`,
  donde `Parte = { miembro: string; centimos: number }`. No importa nada de Node ni de otras capas.
- Orden `gasto anotar` (`src/ordenes/gasto-anotar.ts`): después de guardar, calcula las partes con `repartirIgual(gasto.importeCentimos, gasto.participantes, gasto.pagador)` y las muestra en el mensaje:
  `Gasto <id> anotado en "<grupo>": "<concepto>", <importe>, pagado por <pagador>. Partes: <A x,xx €>, <B y,yy €> y <C z,zz €>.`
  Los importes se formatean con `formatearImporte` y la lista se enumera con `enumerar`.
- No cambian ni el formato del fichero, ni las opciones de la CLI, ni la validación.

## Documentación que debe reflejarlo

- `docs/domain-model.md`:
  - Regla 4: el primer céntimo sobrante va al pagador y los demás, de uno en uno por orden alfabético, al resto de participantes. Si no participa, todos van por orden alfabético. Lleva ejemplos con uno y con dos sobrantes, y con el pagador fuera.
  - Regla 13: el orden alfabético no distingue mayúsculas ni tildes, en los dos casos.
  - Escenario de la cena: la paga Carlos y el céntimo que sobra va a Carlos.
  - Casos límite: nadie recibe más de un céntimo de más, tampoco el pagador, y el pagador que no participa hace que se use el orden alfabético para todos los sobrantes.
- `CONTEXT.md`, entrada "Céntimos sobrantes": si el pagador participa, se lleva uno y los demás van de uno en uno por orden alfabético al resto de participantes; si no participa, todos van así.

## Casos límite

- El importe se divide exacto (`sobrantes = 0`): todos reciben `base`, también el pagador.
- Hay un solo participante: se lleva todo el importe, participe o no el pagador.
- Sobra un solo céntimo: va al pagador si participa.
- Sobra más de un céntimo: el pagador recibe uno y los demás van por orden alfabético al resto, aunque el pagador vaya después de ellos en el alfabeto (10,02 € que paga Dani: Ángel y Dani reciben el céntimo de más; Bea y carlos no). Si el pagador va primero en el alfabeto, el siguiente céntimo es para quien va después de él.
- El importe es menor que el número de participantes (por ejemplo, 1 céntimo entre tres): `base = 0`, así que el pagador que participa recibe ese céntimo y los demás 0. Con 2 céntimos entre tres que paga Carlos: Ana 0,01 €, Bea 0,00 €, Carlos 0,01 €.
- Nunca hay una parte con más de un céntimo por encima de otra.
- El pagador no participa: no aparece en las partes, y los sobrantes van por orden alfabético sin mayúsculas ni tildes ("Ángel" va antes que "Bea" y "carlos" va después).
- Los participantes llegan en cualquier orden: el resultado sale siempre en orden alfabético.

## Cómo se prueba

Con Vitest. `pnpm typecheck` y `pnpm test` tienen que pasar.

Pruebas unitarias del dominio (`tests/gasto.test.ts`, `repartirIgual`):
- 10,00 € entre Carlos, Bea y Ana, con Carlos de pagador, da `[Ana 333, Bea 333, Carlos 334]`.
- 10,02 € entre Bea, carlos, Ángel y Dani, con Dani de pagador, da `[Ángel 251, Bea 250, carlos 250, Dani 251]`.
- 10,03 € entre los mismos, con Dani de pagador, da `[Ángel 251, Bea 251, carlos 250, Dani 251]`.
- 10,02 € entre los mismos, con Ángel de pagador, da `[Ángel 251, Bea 251, carlos 250, Dani 250]`.
- 1 céntimo entre Bea, Ana y Carlos, con Bea de pagadora, da `[0, 1, 0]`.
- Si el pagador no participa: 1002 entre los cuatro anteriores con Eva de pagadora da `[251, 251, 250, 250]`, y 1000 entre Ana, Bea y Carlos con Dani de pagador da `[Ana 334, Bea 333, Carlos 333]`.
- Prueba de propiedades: importes de 1 a 2000 en saltos de 7, de 1 a 6 participantes y cada participante como pagador, además de un pagador ajeno. Siempre:
  - las partes suman el importe;
  - cada parte es `base` o `base + 1`, y hay exactamente `sobrantes` partes de `base + 1`;
  - si el pagador participa y sobra algo, su parte es `base + 1` y los demás céntimos de más son para los primeros `sobrantes - 1` del resto, en orden alfabético;
  - si no participa, los céntimos de más son para los primeros `sobrantes` en orden alfabético.
- Con un solo participante se lleva el importe entero, tanto si es el pagador como si no.

Pruebas de la CLI (`tests/gasto-anotar.test.ts`), a través de `ejecutar` con una carpeta temporal en `CUENTAS_DIR`:
- Grupo "Piso Lavapiés" con Ana, Bea y Carlos. Cena de 10,00 € que paga Carlos, sin indicar participantes: `Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`
- Grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani. Peaje de 10,02 € que paga Dani: `Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`
- Grupo "Viaje a Oporto" con Bea, carlos, Ángel, Dani y Eva. Peaje de 10,02 € que paga Eva, con `--participantes Bea,carlos,Ángel,Dani`: `Partes: Ángel 2,51 €, Bea 2,51 €, carlos 2,50 € y Dani 2,50 €.`
- Taxi de 20,00 € que paga Ana entre Bea y Carlos: `Partes: Bea 10,00 € y Carlos 10,00 €.`

Prueba a mano: con `CUENTAS_DIR` apuntando a una carpeta temporal, ejecutar `pnpm cuentas grupo crear "Piso" --miembros Ana,Bea,Carlos` y después `pnpm cuentas gasto anotar "Piso" "Cena" --importe 10,00 --pagador Carlos`.
