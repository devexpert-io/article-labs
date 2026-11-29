> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 120 tests aprobados en 7 ficheros. R1–R5 cubiertos por tests en tests/gasto.test.ts y tests/gasto-anotar.test.ts; R6 (documentación) verificado leyendo docs/domain-model.md y validado por el usuario.

# Céntimos sobrantes al pagador

## Por qué

Hoy, cuando un gasto no se divide exacto, los céntimos sobrantes se reparten de uno en uno entre los participantes por orden alfabético (regla 4 de `docs/domain-model.md`). El céntimo de más le cae a quien va primero en el alfabeto, aunque no haya tenido nada que ver con el gasto: en una cena de 10,00 € que paga Carlos entre Ana, Bea y Carlos, Ana paga 3,34 €.

El grupo quiere que ese céntimo sea para el pagador, que es quien ha adelantado el dinero. Así el pagador asume la parte que no cuadra y el resto de participantes paga la parte exacta.

## Alcance

- Incluye:
  - Cambiar el reparto a partes iguales: si el pagador es participante y sobran céntimos, uno va a su parte y el resto, de uno en uno por orden alfabético entre los demás participantes.
  - Aplicar la regla nueva también a los gastos ya anotados, porque sus partes se recalculan cada vez.
  - Actualizar la regla 4 de `docs/domain-model.md`, su ejemplo, el escenario de la cena y los tests que la prueban.
- No incluye:
  - Repartos que no sean a partes iguales (por porcentajes, por importes fijos…).
  - Guardar las partes en el fichero del grupo o cambiar su formato.
  - Elegir a mano quién se lleva los céntimos sobrantes.
  - Órdenes nuevas en la CLI (saldos, liquidación, listado de gastos).

## Requisitos

### R1. El pagador participante se lleva un céntimo sobrante

El sistema DEBE sumar un céntimo sobrante a la parte del pagador cuando el pagador está entre los participantes y el importe no se divide exacto.

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Carlos` / ENTONCES la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.` y el código de salida es 0.

**Escenario:** DADO un gasto de 1 céntimo que paga Carlos entre Ana, Bea y Carlos / CUANDO se reparte a partes iguales / ENTONCES las partes son Ana 0, Bea 0 y Carlos 1 céntimo.

### R2. El resto de céntimos sobrantes va por orden alfabético entre los demás

El sistema DEBE repartir los céntimos sobrantes que quedan después del del pagador de uno en uno entre los demás participantes, por orden alfabético sin distinguir mayúsculas ni tildes (regla 13), de forma que nadie reciba más de un céntimo de más.

**Escenario:** DADO el grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani / CUANDO ejecuto `gasto anotar "Viaje a Oporto" "Peaje" --importe 10,02 --pagador Dani` / ENTONCES la salida es `Gasto 1 anotado en "Viaje a Oporto": "Peaje", 10,02 €, pagado por Dani. Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`

**Escenario:** DADO un gasto de 10,03 € que paga Bea entre Ángel, Bea, carlos y Dani / CUANDO se reparte a partes iguales / ENTONCES las partes son Ángel 2,51 €, Bea 2,51 €, carlos 2,51 € y Dani 2,50 €.

### R3. Si el pagador no participa, los sobrantes van por orden alfabético

El sistema DEBE repartir todos los céntimos sobrantes de uno en uno entre los participantes por orden alfabético cuando el pagador no está entre ellos.

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Taxi" --importe 10,00 --pagador Ana --participantes Bea,Carlos` / ENTONCES la salida es `Gasto 1 anotado en "Piso Lavapiés": "Taxi", 10,00 €, pagado por Ana. Partes: Bea 5,00 € y Carlos 5,00 €.`

**Escenario:** DADO un gasto de 10,01 € que paga Ana entre Bea y Carlos / CUANDO se reparte a partes iguales / ENTONCES las partes son Bea 5,01 € y Carlos 5,00 €.

### R4. Las partes siguen sumando el importe

El sistema NO DEBE dar partes que no sumen exactamente el importe del gasto ni que se diferencien entre sí en más de un céntimo, sea quien sea el pagador.

**Escenario:** DADO cualquier importe entre 1 y 2000 céntimos, entre 1 y 6 participantes y como pagador cada uno de ellos o un miembro que no participa / CUANDO se reparte a partes iguales / ENTONCES la suma de las partes es el importe y la parte mayor menos la menor es como mucho 1 céntimo.

### R5. La regla nueva vale para los gastos ya anotados

El sistema DEBE calcular con la regla nueva las partes de los gastos guardados antes de este cambio, sin migrar ni reescribir sus ficheros.

**Escenario:** DADO un fichero de grupo escrito antes del cambio con el gasto `{ "id": 1, "concepto": "Cena", "importeCentimos": 1000, "pagador": "Carlos", "participantes": ["Ana", "Bea", "Carlos"] }` / CUANDO se lee con `leerGrupo` y se calculan sus partes / ENTONCES las partes son Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €, y el fichero no cambia.

### R6. La regla 4 documentada describe el reparto nuevo

El sistema DEBE tener en `docs/domain-model.md` una regla 4 que describa el reparto nuevo, con el ejemplo de la cena que paga Carlos, y el escenario "Cena de 10,00 €" con las partes y saldos que da la regla nueva.

**Escenario:** DADO `docs/domain-model.md` después del cambio / CUANDO se lee la regla 4 y el escenario "Cena de 10,00 € que paga Ana" / ENTONCES la regla 4 dice que un céntimo sobrante va al pagador si participa y el resto por orden alfabético entre los demás, y el escenario da partes Ana 3,34 €, Bea 3,33 € y Carlos 3,33 € con saldos Ana +6,66 €, Bea -3,33 € y Carlos -3,33 €.
