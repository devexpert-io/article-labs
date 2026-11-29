# SPEC: céntimos sobrantes para el pagador

## Objetivo

Cuando un gasto se reparte a partes iguales y el importe no se divide exacto entre los participantes, el primer céntimo que sobra va a la parte del **pagador**, que es quien ha adelantado el dinero. Los demás sobrantes van de uno en uno al resto de participantes por orden alfabético. Antes todos iban por orden alfabético, sin dar prioridad al pagador.

Términos según `CONTEXT.md`: Gasto, Pagador, Participantes, Parte, Céntimos sobrantes.

## Comportamiento

Con un importe `I` en céntimos enteros y `n` participantes:

- `base = floor(I / n)` y `sobrantes = I % n`. Siempre se cumple `0 ≤ sobrantes < n`.
- **El pagador está entre los participantes:** el turno de reparto es el pagador primero y, detrás, los demás participantes por orden alfabético sin distinguir mayúsculas ni tildes (`compararNombres` / `claveDeNombre`). Los `sobrantes` primeros del turno reciben `base + 1` y el resto recibe `base`. Si `sobrantes > 0`, el pagador siempre recibe su céntimo.
- **El pagador no está entre los participantes:** no tiene parte, así que no puede quedarse los sobrantes. Se aplica la regla anterior: los participantes se ordenan alfabéticamente sin distinguir mayúsculas ni tildes (`compararNombres` / `claveDeNombre`) y cada uno de los `sobrantes` primeros recibe `base + 1`. El resto recibe `base`.
- En los dos casos, las partes se devuelven y se muestran **por orden alfabético** (regla 13). El orden de salida no depende de quién pague.
- Las partes siempre suman exactamente `I` (regla 5). Todo el cálculo se hace con enteros, sin decimales.
- **Nadie recibe más de un céntimo de más:** cada parte es `base` o `base + 1`.

## Decisiones tomadas

1. **El pagador se lleva un solo céntimo sobrante, no todos.** Los demás sobrantes van de uno en uno al resto de participantes por orden alfabético. Con 10,02 € que paga Dani entre Ángel, Bea, carlos y Dani, Dani y Ángel pagan 2,51 € y Bea y carlos 2,50 €. Se mantiene la garantía de que nadie recibe más de un céntimo de más.
2. **Si el pagador no participa, se vuelve al orden alfabético**, de uno en uno.
3. **Las partes no se guardan:** se recalculan siempre con `repartirIgual`. El formato del fichero no cambia (`id`, `concepto`, `importeCentimos`, `pagador`, `participantes`). Por eso los gastos que ya estaban guardados también se reparten con la regla nueva. Se acepta así porque cada diferencia es de céntimos y no hay migración.

## Interfaz

En `src/dominio/gasto.ts`, como función pura:

```ts
repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]
```

- El pagador es un parámetro obligatorio.
- El pagador y los participantes llegan ya resueltos a los nombres tal como están guardados en el grupo, porque `anotarGasto` ya lo ha hecho. Para saber si el pagador participa basta con una comparación exacta (`participantes.includes(pagador)`).
- En `src/ordenes/gasto-anotar.ts`, la orden `gasto anotar` llama a `repartirIgual(gasto.importeCentimos, gasto.participantes, gasto.pagador)` para escribir el mensaje. El formato del mensaje no cambia:
  `Gasto <id> anotado en "<grupo>": "<concepto>", <importe>, pagado por <pagador>. Partes: <Miembro importe>, … y <Miembro importe>.`

## Documentación que hay que mantener al día

- `docs/domain-model.md`:
  - Regla 4: incluye la regla nueva (un céntimo para el pagador y el resto por orden alfabético), los ejemplos de 10,00 € y de 10,02 € con pagador participante y el ejemplo del pagador que no participa.
  - Regla 13: el orden alfabético de la regla 4 no distingue mayúsculas ni tildes.
  - Escenario de la cena: Ana paga y se queda el céntimo, con partes 3,34 / 3,33 / 3,33 y saldos +6,66 / −3,33 / −3,33.
  - Caso límite de importe no exacto: nadie recibe más de un céntimo de más y, si el pagador participa, siempre es uno de los que lo reciben.
- `CONTEXT.md`, entrada "Céntimos sobrantes": se reparten de uno en uno, el primero al pagador si participa y los demás al resto por orden alfabético.

## Ejemplos y casos límite

| Importe | Participantes | Pagador | Partes (orden alfabético) |
|---|---|---|---|
| 10,00 € | Ana, Bea, Carlos | Carlos | Ana 3,33 · Bea 3,33 · Carlos 3,34 |
| 10,00 € | Ana, Bea, Carlos | Ana | Ana 3,34 · Bea 3,33 · Carlos 3,33 |
| 10,02 € | Ángel, Bea, carlos, Dani | Dani | Ángel 2,51 · Bea 2,50 · carlos 2,50 · Dani 2,51 |
| 10,03 € | Ángel, Bea, carlos, Dani | Bea | Ángel 2,51 · Bea 2,51 · carlos 2,51 · Dani 2,50 |
| 10,02 € | Ángel, Bea, carlos, Dani | Eva (no participa) | Ángel 2,51 · Bea 2,51 · carlos 2,50 · Dani 2,50 |
| 10,00 € | Ángel, Bea, carlos | Dani (no participa) | Ángel 3,34 · Bea 3,33 · carlos 3,33 |
| 0,01 € | Ana, Bea, Carlos | Carlos | Ana 0,00 · Bea 0,00 · Carlos 0,01 |
| 20,00 € | Bea, Carlos | Ana (no participa) | Bea 10,00 · Carlos 10,00 (división exacta) |
| 9,99 € | Bea | cualquiera | Bea 9,99 (único participante: todo el importe) |

Casos límite:
- **División exacta:** no hay sobrantes y nadie recibe nada de más, pague quien pague.
- **Un solo sobrante con pagador participante:** es para el pagador, aunque no sea el primero por orden alfabético.
- **Varios sobrantes con pagador participante:** el pagador cuenta como ya servido y el orden alfabético continúa saltándoselo. Por ejemplo, con pagadora Bea y 3 sobrantes, reciben céntimo Bea, Ángel y carlos.
- **Un solo participante:** se lleva todo el importe, sea o no el pagador.
- **Orden alfabético** sin distinguir mayúsculas ni tildes: "Ángel" va antes que "Bea" y "carlos" va después de "Bea".

## Cómo se prueba

Con Vitest (`pnpm test`) y `pnpm typecheck`. La CLI se prueba a través de `ejecutar` (`src/cli.ts`), con `CUENTAS_DIR` apuntando a una carpeta temporal y nunca a la `.cuentas/` del repo.

En `tests/gasto.test.ts`, pruebas unitarias de `repartirIgual`:
- 10,00 € que paga Carlos entre `["Carlos", "Bea", "Ana"]`: comprueba que el resultado sale ordenado aunque la entrada no lo esté y que el céntimo es de Carlos.
- Varios sobrantes: uno al pagador y el resto por orden alfabético a los demás (10,03 € con pagadora Bea → Ángel, Bea y carlos 2,51 € y Dani 2,50 €; 10,02 € con pagador Dani → Ángel y Dani 2,51 €, Bea y carlos 2,50 €).
- Pagador que no participa: sobrantes por orden alfabético sin mayúsculas ni tildes (10,02 € con pagadora Eva).
- 1 céntimo entre tres va entero al pagador: `[0, 0, 1]`.
- Propiedad: importes de 1 a 2000 céntimos en pasos de 7, de 1 a 6 participantes y cada pagador posible, participe o no. Las partes suman el importe. Cada parte está entre `base` y `base + 1`. Si el pagador participa y hay sobrantes, su parte es `base + 1`.
- Un solo participante se lleva todo el importe.

En `tests/gasto-anotar.test.ts`, escenarios por la CLI:
- `gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Carlos` en un grupo con Ana, Bea y Carlos. Salida: `… Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.` El fichero guarda el gasto sin partes.
- Grupo "Viaje a Oporto" con `Bea,carlos,Ángel,Dani`, 10,02 € que paga Dani. Salida: `Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`
- Mismo grupo, 10,00 € que paga Dani con `--participantes Bea,carlos,Ángel`. Salida: `Partes: Ángel 3,34 €, Bea 3,33 € y carlos 3,33 €.`
- Pagador que no participa con división exacta (taxi de 20,00 € que paga Ana entre Bea y Carlos): 10,00 € cada uno.

Prueba a mano:

```sh
export CUENTAS_DIR=$(mktemp -d)
pnpm cuentas grupo crear Piso --miembros Ana,Bea,Carlos
pnpm cuentas gasto anotar Piso Cena --importe 10,00 --pagador Carlos
# → Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.
```
