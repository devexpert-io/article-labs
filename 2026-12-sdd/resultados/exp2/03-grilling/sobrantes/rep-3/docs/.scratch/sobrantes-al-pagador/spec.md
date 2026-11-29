Status: resolved

# Los céntimos sobrantes, primero para el pagador

## Problem Statement

Cuando el importe de un gasto no se puede dividir exacto entre los participantes, los céntimos sobrantes se reparten de uno en uno por orden alfabético. Eso no tiene en cuenta quién ha adelantado el dinero: si Carlos paga una cena de 10,00 € entre Ana, Bea y Carlos, el céntimo que sobra le toca a Ana solo porque su nombre va primero. El grupo quiere que el redondeo lo absorba el pagador, que es quien ha adelantado el dinero, sin que nadie cargue con más de un céntimo de más.

## Solution

El gasto se sigue repartiendo a partes iguales. Si sobran céntimos:

1. Si el pagador es participante, su parte lleva un céntimo sobrante.
2. Los sobrantes que quedan van de uno en uno, por orden alfabético (sin distinguir mayúsculas ni tildes), al resto de participantes. El pagador no entra en esa ronda.
3. Si el pagador no es participante, no tiene parte y no se lleva nada. Todos los sobrantes van de uno en uno por orden alfabético entre los participantes, como hasta ahora.

Como siempre sobran menos céntimos que participantes, nadie recibe más de un céntimo de más, tampoco el pagador. La regla vale también para los gastos ya anotados, porque las partes se recalculan cada vez. Es la regla 4 de `docs/domain-model.md`, que ya está actualizada.

Ejemplos:

| Gasto | Pagador | Partes |
|---|---|---|
| 10,00 € entre Ana, Bea y Carlos | Ana | Ana 3,34 € · Bea 3,33 € · Carlos 3,33 € |
| 10,00 € entre Ana, Bea y Carlos | Carlos | Ana 3,33 € · Bea 3,33 € · Carlos 3,34 € |
| 10,02 € entre Ángel, Bea, carlos y Dani | Dani | Ángel 2,51 € · Bea 2,50 € · carlos 2,50 € · Dani 2,51 € |
| 10,00 € entre Bea, Carlos y Dani | Ana (no participa) | Bea 3,34 € · Carlos 3,33 € · Dani 3,33 € |
| 0,01 € entre Ana, Bea y Carlos | Bea | Ana 0,00 € · Bea 0,01 € · Carlos 0,00 € |

## User Stories

1. Como pagador de un gasto en el que participo, quiero que mi parte absorba un céntimo sobrante, para que el redondeo no le toque a otro miembro solo por cómo se llama.
2. Como participante que no ha pagado, quiero no llevarme un céntimo sobrante antes que el pagador, para que el redondeo no lo cargue alguien que no ha adelantado el dinero.
3. Como pagador, quiero llevarme como mucho un céntimo de más, para que mi parte no se aleje de la de los demás cuando sobran varios céntimos.
4. Como participante, quiero que, después del céntimo del pagador, los sobrantes sigan yendo de uno en uno por orden alfabético, para que el reparto sea predecible.
5. Como participante, quiero que el orden alfabético siga sin distinguir mayúsculas ni tildes, para que "Ángel" vaya antes que "Bea" y "carlos" después.
6. Como pagador que invita a los demás (no participo), quiero no tener parte ni céntimos sobrantes, para que mi saldo refleje solo lo que he pagado.
7. Como participante de un gasto cuyo pagador no participa, quiero que los sobrantes se repartan por orden alfabético como hasta ahora, para que ese caso no cambie.
8. Como miembro, quiero que las partes de un gasto sigan sumando exactamente su importe, para que los saldos del grupo sumen cero.
9. Como miembro, quiero que nadie del gasto reciba más de un céntimo de más, para que el reparto siga siendo a partes iguales.
10. Como pagador que es el único participante, quiero llevarme todo el importe, para que mi saldo no cambie.
11. Como miembro, quiero que un importe que se divide exacto se reparta sin céntimos de más para nadie, para que el cambio solo afecte al redondeo.
12. Como miembro que anota un gasto, quiero que la salida de `gasto anotar` muestre las partes calculadas con la regla nueva, para comprobar el reparto en el momento.
13. Como miembro que anota un gasto, quiero que las partes se sigan mostrando por orden alfabético, con el pagador en el sitio que le toca, para encontrar mi parte en el mismo lugar de siempre.
14. Como miembro de un grupo con gastos anotados antes del cambio, quiero que esos gastos se repartan también con la regla nueva, para que todos los gastos del grupo sigan una única regla.
15. Como miembro, quiero escribir el nombre del pagador con otras mayúsculas o tildes ("dani" por "Dani") y que se le reconozca igual como pagador al repartir los sobrantes, para que no importe cómo lo escribo.

## Implementation Decisions

- Solo cambia la regla de reparto del dominio (regla 4). No cambian el formato de los datos guardados, la validación de gastos ni los mensajes de error.
- La función pura de reparto a partes iguales del módulo de dominio del gasto pasa a recibir también el pagador, además del importe en céntimos y los participantes. Sigue devolviendo una parte por participante, en orden alfabético.
- El pagador que recibe la función es el nombre que ya está resuelto contra el grupo, el que se guarda en el gasto. Para saber si participa, se compara con los participantes igual que se comparan los nombres de los miembros.
- Algoritmo: el cociente entero para todos. Si los sobrantes son más de cero y el pagador participa, un céntimo al pagador. Los que quedan, de uno en uno a los demás participantes por orden alfabético. Si el pagador no participa, todos los sobrantes por orden alfabético entre los participantes.
- La orden `gasto anotar` pasa el pagador del gasto a la función de reparto. Su salida no cambia de formato.
- Las partes siguen sin guardarse: se recalculan a partir del gasto, así que el cambio vale también para los gastos anotados antes. No hay migración ni versionado de la regla.
- `docs/domain-model.md` ya refleja la regla nueva. `GLOSSARY.md` no cambia: la definición de céntimos sobrantes sigue valiendo.

## Testing Decisions

- Los tests prueban el comportamiento externo: las partes que salen para un importe, unos participantes y un pagador, y lo que imprime la CLI. No prueban cómo se calcula por dentro.
- Punto de prueba principal: `ejecutar` con la orden `gasto anotar`, en una carpeta temporal de `CUENTAS_DIR`, como los tests de esa orden que ya existen. Cubren los cinco ejemplos de la tabla. El escenario 2 de los tests (10,02 € que paga Dani) pasa a esperar "Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €".
- Punto de prueba secundario: la función pura de reparto, en sus tests ya existentes, porque las reglas del dominio se prueban como funciones puras. Hay que adaptar los casos actuales para que reciban el pagador y añadir estos:
  - el pagador participa y no va primero por orden alfabético;
  - el pagador participa y sobran varios céntimos;
  - el pagador no participa;
  - el pagador escrito con otras mayúsculas o tildes que los participantes;
  - el pagador es el único participante;
  - un importe que se divide exacto.
- El test de propiedad que ya existe (las partes suman el importe y la diferencia entre la mayor y la menor es de un céntimo como mucho) recorre las dos situaciones: el pagador entre los participantes y fuera de ellos. Además comprueba que, si el pagador participa y sobran céntimos, su parte es la mayor.
- Verificación: `pnpm typecheck` y `pnpm test`.

## Out of Scope

- Saldos, pagos y liquidación: todavía no existen. Cuando existan, usarán esta regla porque las partes se recalculan.
- Otros criterios de reparto (por porcentajes, por importes fijos, por partes desiguales).
- Guardar las partes o versionar la regla de reparto.
- Cambiar el formato de la salida de `gasto anotar`.

## Further Notes

- La regla quedó decidida en una sesión de grilling. "Ir al pagador" quiere decir que el pagador absorbe el céntimo en su parte, no que los demás redondeen hacia arriba en su favor.
- No se escribió ADR: el cambio es fácil de deshacer y su motivo cabe en la propia regla.
