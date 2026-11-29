> **Fecha de cierre:** 2026-11-29
> **Estado final:** Completada y archivada
> **Validación funcional:** Confirmada por el usuario el 2026-11-29. "Lo he probado y está bien."
> **Evidencia:** pnpm typecheck OK; pnpm test: 8 ficheros, 119 tests aprobados. R1–R5 cubiertos por tests (tests/gasto.test.ts, tests/gasto-anotar.test.ts, tests/sobrantes-gastos-guardados.test.ts); R6 por la regla 4 reescrita en docs/domain-model.md.

# Céntimos sobrantes al pagador

## Por qué

Cuando el importe de un gasto no se divide exacto entre sus participantes, hoy los céntimos sobrantes se reparten de uno en uno por orden alfabético (regla 4 de `docs/domain-model.md`). Así un participante que no ha adelantado nada puede acabar pagando un céntimo de más mientras el pagador paga la parte justa. El grupo quiere que el primer céntimo sobrante vaya a la parte del pagador, que es quien ha adelantado el dinero.

## Alcance

- Incluye:
  - Cambiar el reparto a partes iguales: si el pagador está entre los participantes y sobran céntimos, uno va a su parte y el resto, de uno en uno, a los demás participantes por orden alfabético.
  - Aplicar la regla nueva también a los gastos ya anotados, cuyas partes se recalculan.
  - Actualizar la regla 4 de `docs/domain-model.md` y los tests que la prueban.
- No incluye:
  - Cambios en el formato de los ficheros de datos ni migración de datos.
  - Conservar la regla antigua para los gastos anotados antes del cambio.
  - Repartos que no sean a partes iguales.
  - Órdenes nuevas en la CLI ni cambios en el formato de sus mensajes.

## Requisitos

### R1. El pagador participante se lleva el primer céntimo sobrante

El sistema DEBE sumar un céntimo sobrante a la parte del pagador cuando el pagador está entre los participantes y el importe no se divide exacto.

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea y Carlos / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Carlos` / ENTONCES la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Carlos. Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.` y el código de salida es 0.

**Escenario:** DADO un gasto de 0,01 € que paga Bea entre Ana, Bea y Carlos / CUANDO se calculan sus partes / ENTONCES Bea tiene 0,01 € y Ana y Carlos 0,00 €.

### R2. El resto de sobrantes va por orden alfabético entre los demás participantes

El sistema DEBE repartir los céntimos sobrantes que quedan después del del pagador de uno en uno entre los demás participantes, por orden alfabético sin distinguir mayúsculas ni tildes (regla 13).

**Escenario:** DADO el grupo "Viaje a Oporto" con Bea, carlos, Ángel y Dani / CUANDO ejecuto `gasto anotar "Viaje a Oporto" "Peaje" --importe 10,02 --pagador Dani` / ENTONCES la salida es `Gasto 1 anotado en "Viaje a Oporto": "Peaje", 10,02 €, pagado por Dani. Partes: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.`

**Escenario:** DADO un gasto de 10,03 € que paga Bea entre Ángel, Bea, carlos y Dani / CUANDO se calculan sus partes / ENTONCES Bea tiene 2,51 €, Ángel 2,51 €, carlos 2,51 € y Dani 2,50 €.

### R3. Si el pagador no participa, los sobrantes van por orden alfabético

El sistema DEBE repartir todos los céntimos sobrantes de uno en uno entre los participantes por orden alfabético cuando el pagador no está entre ellos, sin darle parte al pagador.

**Escenario:** DADO el grupo "Piso Lavapiés" con Ana, Bea, Carlos y Dani / CUANDO ejecuto `gasto anotar "Piso Lavapiés" "Cena" --importe 10,00 --pagador Dani --participantes Ana,Bea,Carlos` / ENTONCES la salida es `Gasto 1 anotado en "Piso Lavapiés": "Cena", 10,00 €, pagado por Dani. Partes: Ana 3,34 €, Bea 3,33 € y Carlos 3,33 €.`

### R4. Nadie recibe más de un céntimo de más y las partes suman el importe

El sistema NO DEBE dar a ningún participante más de un céntimo por encima de otro, y las partes de un gasto suman exactamente su importe (regla 5).

**Escenario:** DADO cualquier importe entre 0,01 € y 20,00 €, entre 1 y 6 participantes y cualquier pagador, participe o no / CUANDO se calculan las partes / ENTONCES suman el importe, la mayor y la menor se diferencian como mucho en 0,01 € y, si sobran céntimos y el pagador participa, su parte es de las mayores.

**Escenario:** DADO un gasto de 9,00 € que paga Carlos entre Ana, Bea y Carlos / CUANDO se calculan sus partes / ENTONCES las tres son de 3,00 €.

### R5. La regla nueva vale para los gastos ya anotados

El sistema DEBE calcular con la regla nueva las partes de los gastos guardados antes del cambio, sin cambiar el formato de sus ficheros.

**Escenario:** DADO un fichero de grupo guardado antes del cambio con el gasto `{ "id": 1, "concepto": "Cena", "importeCentimos": 1000, "pagador": "Carlos", "participantes": ["Ana", "Bea", "Carlos"] }` / CUANDO se lee el grupo y se calculan las partes de ese gasto / ENTONCES el grupo se lee sin error y las partes son Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.

### R6. El modelo de dominio describe la regla nueva

El sistema DEBE tener la regla 4 de `docs/domain-model.md` redactada con la regla nueva y con su ejemplo.

**Escenario:** DADO `docs/domain-model.md` / CUANDO leo la regla 4 / ENTONCES dice que el pagador participante se lleva un céntimo sobrante, que el resto va de uno en uno por orden alfabético entre los demás participantes, que si el pagador no participa todos van por orden alfabético, y trae el ejemplo de 10,00 € que paga Carlos entre Ana, Bea y Carlos: 3,34 € para Carlos y 3,33 € para Ana y para Bea.
