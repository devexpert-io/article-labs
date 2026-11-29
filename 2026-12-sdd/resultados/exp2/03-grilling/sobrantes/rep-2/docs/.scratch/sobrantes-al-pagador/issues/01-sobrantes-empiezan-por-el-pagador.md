Status: resolved

# 01: Los céntimos sobrantes empiezan por el pagador

**What to build:** Si un gasto no se divide exacto, el primer céntimo sobrante se suma a la parte del pagador cuando es uno de los participantes. Los céntimos que queden van de uno en uno al resto de participantes, por orden alfabético y sin distinguir mayúsculas ni tildes. Si el pagador no participa, los céntimos sobrantes van por orden alfabético entre los participantes, como hasta ahora. Nadie recibe más de un céntimo de más y las partes suman exactamente el importe. La regla vale también para los gastos ya anotados, porque las partes se recalculan cada vez, y no hay migración de datos. Al anotar un gasto, la línea "Partes:" muestra las cantidades con la regla nueva, en orden alfabético. Spec completa: `.scratch/sobrantes-al-pagador/spec.md`.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] `gasto anotar` muestra en "Partes:" las cantidades de los cinco ejemplos aprobados, probados a través de `ejecutar` con una carpeta temporal en `CUENTAS_DIR`:
  - 10,00 € que paga Carlos entre Ana, Bea y Carlos: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.
  - 10,02 € que paga Dani entre Ángel, Bea, carlos y Dani: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.
  - 0,03 € que paga Carlos entre Ana, Bea, Carlos y Dani: Ana 0,01 €, Bea 0,01 €, Carlos 0,01 € y Dani 0,00 €.
  - 10,00 € que paga Dani, que no participa, entre Ana, Bea y Carlos: Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €.
  - 0,01 € que paga Bea entre Ana, Bea y Carlos: Ana 0,00 €, Bea 0,01 € y Carlos 0,00 €.
- [x] Los escenarios actuales de la CLI que cambian de resultado (Carlos pagando 10,00 € y el peaje de 10,02 € que paga Dani) se actualizan a las cantidades nuevas.
- [x] La función pura de reparto del dominio recibe también el pagador y sus tests cubren los cinco ejemplos.
- [x] El test de propiedad comprueba, con el pagador dentro y fuera de los participantes, que las partes suman el importe y que nadie recibe más de un céntimo de más.
- [x] Otro test de propiedad comprueba que, si el pagador participa y sobra al menos un céntimo, su parte es la base más uno.
- [x] El formato de los ficheros del grupo no cambia.
- [x] `docs/domain-model.md`:
  - La regla 4 dice: "Si sobran céntimos, el primero va al pagador si es participante. Los demás van de uno en uno al resto de participantes por orden alfabético." Su ejemplo pasa a ser el de Carlos pagando 10,00 €.
  - El escenario de la cena explica que Ana tiene 3,34 € por ser la pagadora y añade el caso en que paga Carlos.
  - Hay un edge case nuevo: el pagador no participa, así que los céntimos sobrantes van por orden alfabético.
- [x] `GLOSSARY.md` no cambia.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

Resuelto en la rama `sobrantes-al-pagador`:

- db07409: implementación test-first.
- c6be34c: correcciones de la revisión de código. El reparto es más directo, los tests de propiedad comparten un generador y los ejemplos de la CLI comprueban el mensaje completo.

No se cambió a propósito:

- La comparación exacta del pagador, porque la spec la fija así.
- La firma de la función de reparto (importe, pagador y participantes).

`pnpm typecheck` y `pnpm test` pasan: 120 tests.
