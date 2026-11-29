> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 118 tests aprobados en 7 ficheros. R1–R4 cubiertos por tests/gasto.test.ts y tests/gasto-anotar.test.ts (escenarios 1, 2 y pagador que no participa); R5 por el test con un fichero ya existente leído con leerGrupo; R6 revisado en el diff de docs/domain-model.md (sin test automático).

# Céntimos sobrantes al pagador

## Por qué

Cuando el importe de un gasto no se divide exacto entre los participantes, hoy los céntimos sobrantes se reparten de uno en uno por orden alfabético (regla 4 de `docs/domain-model.md`). Así, un participante que no ha adelantado nada puede acabar con un céntimo de más mientras el pagador, que es quien ha adelantado el dinero, no. Los miembros del grupo quieren que el primer céntimo sobrante vaya al pagador.

## Alcance

- Incluye: cambiar el reparto a partes iguales para que, si sobran céntimos y el pagador es participante, el pagador reciba uno y el resto vaya de uno en uno por orden alfabético entre los demás participantes; aplicar la regla nueva también a los gastos ya anotados; actualizar la regla 4 de `docs/domain-model.md` y los tests que la prueban.
- No incluye: otros modos de reparto (por importes o porcentajes), cambios en el formato de los ficheros de datos, guardar las partes, conservar el reparto antiguo para los gastos anteriores, ni órdenes nuevas.

## Requisitos

### R1. Un céntimo sobrante para el pagador participante

El sistema DEBE dar al pagador un céntimo de los sobrantes cuando sobran céntimos y el pagador está entre los participantes.

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos / CUANDO ejecuto `gasto anotar "Piso Lavapiés" Cena --importe 10,00 --pagador Carlos` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.`

**Escenario:** DADO 0,01 € entre Ana, Bea y Carlos pagado por Carlos / CUANDO se reparte el gasto / ENTONCES las partes son Ana 0 céntimos, Bea 0 céntimos y Carlos 1 céntimo.

### R2. El resto de sobrantes, por orden alfabético entre los demás

El sistema DEBE repartir los céntimos sobrantes que quedan después del del pagador de uno en uno entre los demás participantes, por orden alfabético sin distinguir mayúsculas ni tildes (regla 13), sin volver a dar ninguno al pagador.

**Escenario:** DADO el grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani / CUANDO ejecuto `gasto anotar "Viaje a Oporto" Peaje --importe 10,02 --pagador Dani` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Viaje a Oporto": "Peaje", 10,02 €, pagado por Dani. Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`

**Escenario:** DADO 10,03 € entre Ana, Bea, Carlos y Dani pagado por Bea / CUANDO se reparte el gasto / ENTONCES las partes son Ana 251, Bea 251, Carlos 251 y Dani 250 céntimos.

### R3. Pagador que no participa

El sistema NO DEBE dar céntimos sobrantes al pagador cuando no está entre los participantes; en ese caso los sobrantes van de uno en uno por orden alfabético entre los participantes, como hasta ahora.

**Escenario:** DADO el grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani / CUANDO ejecuto `gasto anotar "Viaje a Oporto" Cena --importe 10,00 --pagador Dani --participantes "Bea, carlos, Ángel"` / ENTONCES el código de salida es 0 y la salida es `Gasto 1 anotado en "Viaje a Oporto": "Cena", 10,00 €, pagado por Dani. Partes: Ángel 3,34 €, Bea 3,33 € y carlos 3,33 €.`

### R4. Las partes suman el importe y nadie recibe más de un céntimo de más

El sistema DEBE dar partes que suman exactamente el importe (regla 5) y en las que la diferencia entre la mayor y la menor es como mucho de un céntimo, sea quien sea el pagador.

**Escenario:** DADO cualquier importe de 1 a 2000 céntimos, de 1 a 6 participantes y cualquier pagador, participe o no / CUANDO se reparte el gasto / ENTONCES las partes suman el importe y la mayor menos la menor es 0 o 1 céntimo.

**Escenario:** DADO 9,99 € con Bea como única participante y Ana como pagadora / CUANDO se reparte el gasto / ENTONCES Bea tiene 999 céntimos.

### R5. La regla nueva vale para los gastos ya anotados

El sistema DEBE calcular con la regla nueva las partes de los gastos guardados antes del cambio, sin modificar el formato de los ficheros de datos.

**Escenario:** DADO un fichero `piso-lavapies.json` ya existente con el gasto `{ "id": 1, "concepto": "Cena", "importeCentimos": 1000, "pagador": "Carlos", "participantes": ["Ana", "Bea", "Carlos"] }` / CUANDO se leen sus partes con el reparto a partes iguales / ENTONCES son Ana 333, Bea 333 y Carlos 334 céntimos, y el fichero no cambia.

### R6. La regla 4 documentada

El sistema DEBE describir la regla nueva en la regla 4 de `docs/domain-model.md`, con un ejemplo en el que el pagador participa.

**Escenario:** DADO `docs/domain-model.md` / CUANDO se lee la regla 4 / ENTONCES dice que, si sobran céntimos y el pagador participa, el pagador recibe uno y el resto va de uno en uno por orden alfabético entre los demás participantes; que si el pagador no participa van todos por orden alfabético; e incluye el ejemplo de 10,00 € entre Ana, Bea y Carlos pagado por Carlos: 3,34 € para Carlos y 3,33 € para Ana y para Bea.
