# SPEC: el pagador se lleva un céntimo sobrante

## Objetivo

Cuando el importe de un gasto no se divide exacto entre sus participantes, sobran céntimos. Si el pagador participa en el gasto, el primero de esos céntimos es para él, que es quien ha adelantado el dinero. El resto de céntimos se reparten de uno en uno, por orden alfabético, entre los demás participantes. Antes, todos los sobrantes se repartían por orden alfabético entre todos los participantes, y el pagador no tenía preferencia.

Términos según `CONTEXT.md`: gasto, importe, pagador, participantes, parte, céntimos sobrantes, saldo.

## Comportamiento

Datos de entrada: el importe en céntimos enteros (mayor que cero), los participantes (uno o más, sin repetidos) y el pagador.

1. `base = floor(importe / n)` y `sobrantes = importe % n`, donde `n` es el número de participantes. Todo se calcula con enteros, nunca con decimales.
2. Se forma una lista de prioridad:
   - **El pagador participa:** primero el pagador y después el resto de participantes por orden alfabético.
   - **El pagador no participa:** todos los participantes por orden alfabético.
3. Los `sobrantes` primeros de la lista de prioridad reciben `base + 1`. Los demás reciben `base`.
4. Consecuencias:
   - Nadie recibe más de un céntimo de más.
   - Si sobra al menos un céntimo y el pagador participa, el pagador siempre recibe uno, y solo uno.
5. El orden alfabético no distingue mayúsculas ni tildes (regla 13). "Ángel" va antes que "Bea" y "carlos" va después. Se compara con `claveDeNombre` (`compararNombres`).
6. Las partes siempre se devuelven en orden alfabético, participe el pagador o no. El pagador **no** pasa al principio de la lista de partes: la prioridad solo decide quién recibe los céntimos sobrantes.
7. Las partes suman siempre exactamente el importe (regla 5).

### Ejemplos de referencia

| Importe | Participantes | Pagador | Partes |
|---|---|---|---|
| 10,00 € | Ana, Bea, Carlos | Carlos | Ana 3,33 €, Bea 3,33 €, Carlos 3,34 € |
| 10,00 € | Ana, Bea, Carlos | Ana | Ana 3,34 €, Bea 3,33 €, Carlos 3,33 € |
| 10,02 € | Ángel, Bea, carlos, Dani | Dani | Ángel 2,51 €, Bea 2,50 €, carlos 2,50 €, Dani 2,51 € |
| 10,03 € | Ángel, Bea, carlos, Dani | carlos | Ángel 2,51 €, Bea 2,51 €, carlos 2,51 €, Dani 2,50 € |
| 10,02 € | Ángel, Bea, carlos, Dani | Eva (no participa) | Ángel 2,51 €, Bea 2,51 €, carlos 2,50 €, Dani 2,50 € |
| 10,00 € | Ángel, Bea, carlos | Dani (no participa) | Ángel 3,34 €, Bea 3,33 €, carlos 3,33 € |
| 0,01 € | Ana, Bea, Carlos | Bea | Ana 0,00 €, Bea 0,01 €, Carlos 0,00 € |
| 9,99 € | Bea | Ana (no participa) | Bea 9,99 € |
| 20,00 € | Bea, Carlos | Ana (no participa) | Bea 10,00 €, Carlos 10,00 € |

## Decisiones tomadas

- **El pagador se lleva un solo céntimo sobrante, no todos.** Si sobra más de uno, los demás van de uno en uno, por orden alfabético, al resto de participantes, y el pagador queda fuera de ese reparto. Así nadie recibe más de un céntimo de más, tampoco el pagador.
- **Si el pagador no participa, se mantiene el reparto alfabético de uno en uno entre todos los participantes.** El pagador no tiene parte que pueda recibir el céntimo, y dárselo supondría que pagase una parte de un gasto en el que no participa.
- **Las partes no se guardan.** Se siguen recalculando con `repartirIgual` cada vez que hacen falta (`ARCHITECTURE.md`). Consecuencia aceptada: los gastos ya anotados también se reparten con la regla nueva, y algún saldo puede moverse un céntimo. No hay migración ni cambio de formato en los ficheros de `.cuentas/`.
- **Se compara el pagador con igualdad exacta de cadenas.** `anotarGasto` ya resuelve el pagador y los participantes al nombre del miembro tal como está guardado en el grupo (`buscarMiembro`), así que no hace falta normalizar otra vez.
- No hay opción ni flag para elegir la regla anterior.

## Implementación

- `src/dominio/gasto.ts`:
  - La firma es `repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]`. Es una función pura y el pagador es un parámetro obligatorio.
  - La función ordena los participantes alfabéticamente y construye la lista de prioridad: `[pagador, ...resto]` si el pagador participa, y los participantes ordenados si no participa. Da `+1` a los `sobrantes` primeros de esa lista y devuelve las partes en orden alfabético.
  - El comentario de la función describe la regla.
- `src/ordenes/gasto-anotar.ts`: llama a `repartirIgual(gasto.importeCentimos, gasto.participantes, gasto.pagador)`.
- Cualquier código nuevo que calcule partes (saldos, liquidación…) tiene que pasar el pagador del gasto.
- `docs/domain-model.md`:
  - **Regla 4:** los sobrantes van de uno en uno. El primero es para el pagador si participa, y los demás van por orden alfabético al resto. Ejemplo: 10,03 € que paga Carlos entre Ángel, Bea, Carlos y Dani son 2,51 € para Carlos, Ángel y Bea, y 2,50 € para Dani. Si el pagador no participa, todo va por orden alfabético: 10,00 € que paga Ana entre Bea, Carlos y Dani son 3,34 € para Bea y 3,33 € para Carlos y Dani.
  - **Regla 13:** se aplica al orden alfabético de la regla 4 en los dos casos.
  - **Caso límite** "Importe que no se divide exacto": nadie recibe más de un céntimo de más, y si el pagador participa siempre recibe uno.
  - **Escenarios importantes:** "la misma cena, pero la paga Carlos", con Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.

## Salida de la CLI

`pnpm cuentas gasto anotar` no cambia de formato. Las partes salen en orden alfabético con la regla nueva:

```
Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.
```

## Casos límite

- **Importe exacto:** no hay sobrantes y todos reciben `base`, participe el pagador o no.
- **Un solo participante:** se lleva todo el importe, sea o no el pagador.
- **Un solo céntimo sobrante y el pagador participa:** es para el pagador.
- **Varios céntimos sobrantes y el pagador participa:** el pagador recibe uno, y los demás van por orden alfabético al resto de participantes, saltando al pagador aunque vaya antes en el alfabeto. Ejemplo: con 10,03 € que paga carlos, los céntimos son para carlos, Ángel y Bea, y Dani se queda sin ninguno.
- **El pagador es el primero por orden alfabético:** el resultado coincide con el reparto alfabético puro.
- **Importe menor que el número de participantes** (por ejemplo, 1 céntimo entre 3): si el pagador participa, se lo lleva él y los demás tienen 0,00 €.
- **El pagador no participa:** reparto alfabético de uno en uno entre todos los participantes.
- **En todos los casos:** nadie recibe más de un céntimo de más. La diferencia entre la parte mayor y la menor es como mucho de 1 céntimo.
- **Nombres con mayúsculas y tildes:** no afectan a si el pagador recibe su céntimo. Solo afectan al orden de la lista y al reparto del resto de céntimos.
- **Gastos anotados antes del cambio:** se recalculan con la regla nueva (ver Decisiones).

## Cómo se prueba

Con `pnpm typecheck` y `pnpm test` (vitest). Los tests de CLI usan `ejecutar` (`src/cli.ts`) con una carpeta temporal en `CUENTAS_DIR`, nunca la `.cuentas/` del repo.

`tests/gasto.test.ts`, en `describe("repartirIgual")`:
- 10,00 € que paga Carlos entre Carlos, Bea y Ana (desordenados): Ana 333, Bea 333 y Carlos 334, en ese orden.
- 10,03 € que paga carlos entre Bea, carlos, Ángel y Dani: Ángel 251, Bea 251, carlos 251 y Dani 250. Prueba que el pagador recibe uno y que el resto va por orden alfabético sin mayúsculas ni tildes.
- 10,02 € que paga Dani entre Bea, carlos, Ángel y Dani: Ángel 251, Bea 250, carlos 250 y Dani 251. Prueba que el pagador no recibe dos céntimos. Distingue esta regla de las otras dos posibles: con "todos al pagador" saldría Dani 252, y con "alfabético puro" saldrían Ángel 251, Bea 251 y Dani 250.
- 1 céntimo entre Bea, Ana y Carlos, que paga Bea: `[0, 1, 0]`.
- 10,02 € entre Bea, carlos, Ángel y Dani, que paga Eva (no participa): Ángel 251, Bea 251, carlos 250 y Dani 250.
- Propiedad, para importes de 1 a 2000 en pasos de 7, de 1 a 6 participantes, y con cada participante como pagador y además un pagador que no participa:
  - Las partes suman el importe.
  - Cada parte es `base` o `base + 1`.
  - Si el pagador participa y hay sobrantes, la parte del pagador es `base + 1`.
- Un solo participante que no es el pagador: se lleva los 999 céntimos.

`tests/gasto-anotar.test.ts` (CLI):
- **Escenario 1:** grupo Ana, Bea y Carlos, 10,00 € que paga Carlos y sin `--participantes`. La salida es "Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €." y en el fichero se guarda el gasto sin partes.
- **Escenario 2:** grupo Bea, carlos, Ángel y Dani, 10,03 € que paga carlos. La salida es "Partes: Ángel 2,51 €, Bea 2,51 €, carlos 2,51 € y Dani 2,50 €."
- **Escenario 3:** 20,00 € que paga Ana entre Bea y Carlos. La salida es "Bea 10,00 € y Carlos 10,00 €".
- **Escenario 3b:** el mismo grupo que el escenario 2, 10,00 € que paga Dani con `--participantes Bea,carlos,Ángel`. La salida es "Partes: Ángel 3,34 €, Bea 3,33 € y carlos 3,33 €." Elige un importe que no se divida exacto, para que de verdad se pruebe el reparto alfabético.
