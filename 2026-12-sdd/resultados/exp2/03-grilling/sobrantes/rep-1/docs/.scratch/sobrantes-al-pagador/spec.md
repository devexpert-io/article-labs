Status: ready-for-agent

# Céntimos sobrantes al pagador

## Problema

Cuando el importe de un gasto no se puede dividir exacto entre los participantes, los céntimos sobrantes se reparten de uno en uno por orden alfabético. Por eso el primero del alfabeto paga un céntimo más aunque no haya adelantado nada. Si Carlos paga una cena de 10,00 € entre Ana, Bea y Carlos, a Ana le tocan 3,34 € y a Carlos 3,33 €: Ana pone un céntimo de más por un gasto que adelantó otro. Al grupo le parece más justo que el redondeo lo asuma el pagador, que es quien ha adelantado el dinero.

## Solución

Si sobran céntimos al repartir un gasto a partes iguales, el primero se suma a la parte del pagador. Los demás sobrantes se reparten de uno en uno, por orden alfabético, entre el resto de participantes. Si el pagador no está entre los participantes, todos los sobrantes se reparten por orden alfabético, como hasta ahora. Nadie recibe más de un céntimo de más y las partes siguen sumando exactamente el importe.

La regla vale para todos los gastos del grupo, también para los anotados antes del cambio, porque las partes no se guardan: se recalculan cada vez. Es la regla 4 de `docs/domain-model.md`, ya actualizada.

Ejemplos:

- 10,00 € que paga Carlos entre Ana, Bea y Carlos: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.
- 10,02 € que paga Dani entre Ángel, Bea, carlos y Dani: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.
- 10,03 € que paga carlos entre Ángel, Bea, carlos y Dani: Ángel 2,51 €, Bea 2,51 €, carlos 2,51 € y Dani 2,50 €.
- 10,00 € que paga Dani solo entre Ana, Bea y Carlos: Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €.
- 10,01 € que paga Ana solo entre Bea y Carlos: Bea 5,01 € y Carlos 5,00 €.

## Historias de usuario

1. Como miembro que paga un gasto, quiero que el céntimo que sobra se sume a mi parte, para que nadie pague de más por un dinero que he adelantado yo.
2. Como miembro que no ha pagado un gasto, quiero que no me toque un céntimo de más solo por ir primero en el alfabeto, para que el redondeo no dependa de mi nombre.
3. Como pagador, quiero llevarme como mucho un céntimo de más, para que el redondeo nunca me cueste más que a cualquier otro participante.
4. Como participante, quiero que, si sobra más de un céntimo, los que no asume el pagador se repartan de uno en uno por orden alfabético, para que el reparto sea predecible.
5. Como participante, quiero que en ese orden alfabético no cuenten las mayúsculas ni las tildes, para que "Ángel" vaya antes que "Bea" y "carlos" después, como dice la regla 13.
6. Como miembro que invita a los demás sin participar en el gasto, quiero que los céntimos sobrantes se repartan entre los participantes por orden alfabético, para que yo siga sin parte.
7. Como miembro del grupo, quiero que las partes de un gasto sumen siempre exactamente su importe, para que los saldos del grupo sigan sumando cero.
8. Como miembro del grupo, quiero que un gasto que se divide exacto no cambie, para que el pagador pague lo mismo que los demás cuando no sobra nada.
9. Como pagador que es el único participante, quiero que todo el importe sea mi parte, para que ningún saldo cambie.
10. Como miembro del grupo, quiero que los gastos que ya estaban anotados se repartan con la regla nueva, para que todos los gastos del grupo sigan la misma regla.
11. Como miembro que anota un gasto, quiero que `gasto anotar` me muestre las partes con el céntimo ya en el pagador, para comprobar el reparto al momento.
12. Como miembro que anota un gasto, quiero que las partes se sigan mostrando por orden alfabético, para encontrar mi nombre igual que antes.
13. Como miembro, quiero que los nombres del pagador y de los participantes se resuelvan como hasta ahora (sin mayúsculas, tildes ni espacios), para que escribir "carlos" o "Carlos" dé el mismo reparto.

## Decisiones de implementación

- Solo cambia el dominio del gasto. `repartirIgual` recibe además el pagador, que ya viene resuelto al nombre guardado en el grupo: `repartirIgual(importeCentimos, participantes, pagador)`. Sigue devolviendo las partes por orden alfabético (regla 13).
- Algoritmo: se calculan la base (división entera) y el número de sobrantes. Si hay sobrantes y el pagador está entre los participantes, su parte es base + 1, y los sobrantes que quedan van de uno en uno, por orden alfabético, a los demás participantes. Si el pagador no participa, todos los sobrantes van por orden alfabético a los participantes, como hasta ahora.
- El pagador se identifica por el nombre tal como está guardado en el grupo. `anotarGasto` y `leerGrupo` ya garantizan que pagador y participantes son miembros con su nombre guardado.
- La orden `gasto anotar` pasa el pagador del gasto a `repartirIgual`. El formato de su salida no cambia.
- No cambia el esquema del fichero del grupo ni hay migración de datos: las partes no se guardan, se recalculan.
- `GLOSSARY.md` no cambia. No hace falta ADR: la regla es fácil de cambiar y se entiende sin contexto.

## Decisiones sobre los tests

- Un buen test comprueba comportamiento observable: las partes que devuelve el reparto o el texto que muestra la CLI. No comprueba cómo se calcula por dentro.
- Hay dos puntos de prueba, los dos ya existentes:
  - `ejecutar` (CLI, sin lanzar procesos y con una carpeta temporal en `CUENTAS_DIR`): escenarios de `gasto anotar` cuando paga un participante, cuando sobra más de un céntimo y cuando el pagador no participa. Ya escritos en los tests de `gasto anotar` (escenarios 1, 2 y 3b).
  - `repartirIgual` (función pura): ejemplos de la regla 4 y un test que recorre muchos importes, números de participantes y pagadores (también uno que no participa). En todos, las partes suman el importe y nadie recibe más de un céntimo de más; si el pagador participa y sobran céntimos, su parte es base + 1. Ya escritos en los tests del dominio del gasto.
- Estos tests ya están actualizados y ahora mismo fallan, y también falla el typecheck porque llaman a `repartirIgual` con tres argumentos. La implementación está terminada cuando `pnpm typecheck` y `pnpm test` pasan sin cambiar los tests.
- Precedente: los tests de `repartirIgual` y los escenarios de `gasto anotar` que ya había.
- Nota: el test de `repartirIgual` con pagador que no participa se corrigió en el commit 68e9025. Pedía 10,02 € entre tres, que se divide exacto e incumplía la regla 4; ahora es 10,01 € → 334, 334 y 333.

## Fuera de alcance

- Repartos que no sean a partes iguales: por porcentajes, por importes fijos o por pesos.
- Calcular y mostrar saldos y liquidaciones: siguen los conceptos de `docs/domain-model.md`, pero no forman parte de este cambio.
- Guardar las partes o versionar la regla de reparto para los gastos antiguos.
- Cambiar el orden en que `gasto anotar` muestra las partes.

## Notas adicionales

- La regla 4 de `docs/domain-model.md` y sus escenarios y edge cases ya están reescritos con esta decisión. La edge case "nadie recibe más de un céntimo de más" sigue igual.
- Decisiones tomadas en la sesión de grilling: el sobrante se suma a la parte del pagador (él asume el redondeo); el pagador se lleva solo un céntimo; si no participa, se mantiene el orden alfabético; la regla vale para los gastos ya anotados; las partes se muestran por orden alfabético.
