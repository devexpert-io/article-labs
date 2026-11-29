Status: ready-for-agent

# Los céntimos sobrantes empiezan por el pagador

## Problem Statement

Cuando un gasto no se puede dividir exacto entre sus participantes, los céntimos sobrantes se reparten de uno en uno por orden alfabético. El pagador no cuenta para nada. Si Carlos paga una cena de 10,00 € entre Ana, Bea y Carlos, Ana debe 3,34 € y Bea y Carlos, 3,33 €. Así Ana debe un céntimo que en realidad se queda Carlos, que es quien adelantó el dinero. A los miembros les parece injusto y difícil de explicar: el redondeo debería ir a cargo de quien tiene el dinero en la mano, no de quien va primero en el alfabeto.

## Solution

Si el pagador es uno de los participantes, el primer céntimo sobrante se suma a su parte. Los céntimos que queden van de uno en uno al resto de participantes, por orden alfabético y sin distinguir mayúsculas ni tildes, como ahora. Si el pagador no participa, no tiene parte y no se lleva nada. Los céntimos sobrantes se reparten por orden alfabético entre los participantes, igual que hasta ahora.

Sigue habiendo dos garantías: nadie recibe más de un céntimo de más y las partes suman exactamente el importe. La regla nueva vale también para los gastos que ya están anotados, porque las partes no se guardan y se recalculan cada vez.

Ejemplos aprobados:

| Gasto | Pagador | Participantes | Partes |
|---|---|---|---|
| 10,00 € | Carlos | Ana, Bea, Carlos | Ana 3,33 · Bea 3,33 · Carlos 3,34 |
| 10,02 € | Dani | Ángel, Bea, carlos, Dani | Ángel 2,51 · Bea 2,50 · carlos 2,50 · Dani 2,51 |
| 0,03 € | Carlos | Ana, Bea, Carlos, Dani | Ana 0,01 · Bea 0,01 · Carlos 0,01 · Dani 0,00 |
| 10,00 € | Dani (no participa) | Ana, Bea, Carlos | Ana 3,34 · Bea 3,33 · Carlos 3,33 |
| 0,01 € | Bea | Ana, Bea, Carlos | Ana 0,00 · Bea 0,01 · Carlos 0,00 |

## User Stories

1. Como miembro que paga un gasto en el que participo, quiero que el primer céntimo sobrante se sume a mi parte, para que nadie deba un céntimo que tengo yo.
2. Como participante que no ha pagado, quiero no tener que asumir un céntimo sobrante solo por ir antes en el alfabeto, para que el reparto me parezca justo.
3. Como miembro que paga un gasto en el que no participo (invito a los demás), quiero que los céntimos sobrantes se repartan entre los participantes como hasta ahora, porque yo no tengo parte en la que sumarlos.
4. Como participante, quiero que, si sobra más de un céntimo, los que quedan después del primero se repartan de uno en uno por orden alfabético entre el resto de participantes, para que nadie reciba más de un céntimo de más.
5. Como participante, quiero que el orden alfabético de esos céntimos no distinga mayúsculas ni tildes, para que "Ángel" vaya antes que "Bea" y "carlos" después, como ahora.
6. Como miembro, quiero que las partes de un gasto sigan sumando exactamente su importe, para que los saldos del grupo sigan sumando cero.
7. Como miembro, quiero que un gasto que se divide exacto no cambie, para que la regla nueva solo afecte a los céntimos sobrantes.
8. Como pagador que es el único participante, quiero que todo el importe sea mi parte, como hasta ahora.
9. Como miembro que anota un gasto, quiero que la línea "Partes:" de `gasto anotar` muestre las cantidades con la regla nueva, para ver al momento quién asume el céntimo.
10. Como miembro, quiero que "Partes:" siga en orden alfabético, para encontrar mi parte en el mismo sitio de siempre.
11. Como miembro de un grupo que ya tenía gastos anotados, quiero que esos gastos también se repartan con la regla nueva, para que todos los gastos del grupo sigan el mismo criterio.
12. Como miembro, quiero que mis datos guardados no tengan que cambiar ni migrarse, para no perder nada con el cambio.
13. Como miembro que anota un gasto muy pequeño (por ejemplo 0,01 € entre tres), quiero que, si pago y participo, ese céntimo sea mi parte.
14. Como miembro, quiero que la documentación del dominio explique la regla nueva con un ejemplo, para poder consultar por qué mi parte tiene un céntimo más o menos.

## Implementation Decisions

- La regla 4 de `docs/domain-model.md` dirá: "Si sobran céntimos, el primero va al pagador si es participante. Los demás van de uno en uno al resto de participantes por orden alfabético." El ejemplo de la regla pasa a ser el de Carlos pagando 10,00 €. La regla 13 sigue igual y se aplica a ese orden alfabético.
- En el escenario de la cena del modelo de dominio paga Ana, así que las partes no cambian (Ana 3,34 €). Se explica que es así porque Ana es la pagadora, y se añade el caso en que paga Carlos para que se vea la diferencia.
- Nuevo edge case en el modelo de dominio: el pagador no participa, así que los céntimos sobrantes van por orden alfabético entre los participantes. El de "nadie recibe más de un céntimo de más" sigue igual.
- El glosario no cambia. "Céntimos sobrantes" significa lo mismo; lo que cambia es a quién van, y eso es una regla del modelo de dominio.
- La función pura de reparto a partes iguales del dominio pasa a recibir también el pagador: importe en céntimos, pagador y participantes. Devuelve las partes en orden alfabético, como ahora. El pagador se compara con los participantes por nombre tal como está guardado en el grupo, porque la anotación ya lo resuelve así.
- La orden `gasto anotar` pasa el pagador del gasto al calcular las partes que muestra. No cambia nada más del mensaje.
- No cambia el formato de los ficheros del grupo y no hay migración. Las partes se siguen recalculando a partir de importe, pagador y participantes, así que la regla nueva vale también para los gastos ya anotados.
- No hay ADR: la regla vive en una función pura, nada guarda su resultado y volver a cambiarla sería igual de fácil.

## Testing Decisions

- Un buen test comprueba el comportamiento que se ve desde fuera: las partes que salen para un importe, un pagador y unos participantes, o el texto que devuelve la CLI. No comprueba cómo se calculan por dentro.
- Seam principal: `ejecutar` con `gasto anotar`, con una carpeta temporal en `CUENTAS_DIR`, como los escenarios que ya hay de anotar un gasto. Ahí van los cinco ejemplos aprobados, comprobando la línea "Partes:". Hay que actualizar dos escenarios actuales:
  - El de Carlos pagando 10,00 € ahora da "Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €".
  - El del peaje de 10,02 € que paga Dani ahora da "Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €".
- Seam secundario: la función pura de reparto del dominio, como sus tests actuales.
  - Tests con ejemplos fijos: los cinco de la tabla.
  - El test de propiedad que ya hay (las partes suman el importe y nadie recibe más de un céntimo de más) se amplía para que pruebe con el pagador dentro y fuera de los participantes.
  - Otra propiedad: si el pagador participa y sobra al menos un céntimo, su parte es la base más uno.
- Que la regla valga para los gastos ya anotados se cubre con que las partes de un gasto se calculan solo a partir de lo que tiene guardado. No hace falta un test aparte, porque todavía no hay ninguna orden que muestre las partes de un gasto guardado.
- Verificación: `pnpm typecheck` y `pnpm test`.

## Out of Scope

- Órdenes de saldo y de liquidación. Cuando existan, usarán la misma función de reparto y la regla nueva les llegará sola.
- Repartos que no sean a partes iguales (por porcentajes, por importes fijos, etc.).
- Guardar las partes en el fichero o mantener la regla antigua para los gastos ya anotados.
- Cambiar el orden en que "Partes:" muestra a los participantes.

## Further Notes

- La decisión viene de una sesión de grilling. Primero se planteó dar todos los céntimos sobrantes al pagador y se descartó, para mantener que nadie reciba más de un céntimo de más.

## Comments
