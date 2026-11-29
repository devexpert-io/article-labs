Status: resolved

# 01: Los céntimos sobrantes van primero al pagador

**Qué construir:** cuando un miembro anota un gasto que no se divide exacto entre los participantes, la CLI muestra las partes con el primer céntimo sobrante en la parte del pagador. Si sobra más de un céntimo, los demás van de uno en uno, por orden alfabético (sin mayúsculas ni tildes), al resto de participantes. Si el pagador no participa, todos los sobrantes van por orden alfabético a los participantes, como hasta ahora. Nadie recibe más de un céntimo de más y las partes suman exactamente el importe. La regla también se aplica a los gastos ya anotados, porque las partes se recalculan cada vez. Es la regla 4 de `docs/domain-model.md`. Spec: `.scratch/sobrantes-al-pagador/spec.md`.

**Blocked by:** None (can start immediately)

- [x] El reparto a partes iguales recibe el pagador del gasto, además del importe y los participantes, y sigue devolviendo las partes por orden alfabético.
- [x] 10,00 € que paga Carlos entre Ana, Bea y Carlos: `gasto anotar` muestra "Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €".
- [x] 10,02 € que paga Dani entre Ángel, Bea, carlos y Dani: "Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €".
- [x] 10,01 € que paga Ana solo entre Bea y Carlos: "Bea 5,01 € y Carlos 5,00 €".
- [x] Un gasto que se divide exacto y un gasto con un solo participante se reparten igual que antes.
- [x] No cambia el formato del fichero del grupo ni el de la salida de `gasto anotar`.
- [x] `pnpm typecheck` y `pnpm test` pasan sin cambiar los tests ya actualizados para la regla 4.

## Comments

- El test de `repartirIgual` con pagador que no participa se corrigió en el commit 68e9025. Pedía 10,02 € entre tres, que se divide exacto e incumplía la regla 4; ahora es 10,01 € → 334, 334 y 333.
- Resuelto en la rama `integracion/sobrantes-al-pagador`: `repartirIgual` recibe el pagador y `gasto anotar` se lo pasa. `pnpm typecheck` y `pnpm test` (117 tests) en verde. Revisión de código hecha y sus correcciones fusionadas.
