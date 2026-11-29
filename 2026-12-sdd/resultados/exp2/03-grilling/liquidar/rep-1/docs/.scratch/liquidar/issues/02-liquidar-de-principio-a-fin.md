Status: resolved

# 02: `liquidar` de principio a fin, con saldos y orden de salida

**What to build:** el miembro ejecuta `pnpm cuentas liquidar "<grupo>"` y ve una línea por pago propuesto (`Bea paga 3,33 € a Ana`), de mayor a menor importe, o `Las cuentas están a cero.` si no hace falta ningún pago. Los errores de uso y de grupo son claros, y la orden aparece en la ayuda. Los saldos salen de los gastos (regla 8). En este ticket los pagos propuestos se emparejan con el método voraz: el que más debe paga al que más le deben. El mínimo exacto llega en el 03.

**Blocked by:** 01 (lectura del grupo compartida por las órdenes).

**Status:** resolved

Especificación: `.scratch/liquidar/spec.md` (contrato de salida, regla 14 y escenarios).

- [ ] Función pura de saldos en el dominio: saldo de cada miembro en céntimos a partir de los gastos, con el reparto de la regla 4. Los saldos suman cero. Está preparada para sumar pagos cuando existan.
- [ ] Función pura de liquidación en el dominio: recibe saldos y devuelve los pagos propuestos ordenados según la regla 14 (importe descendente; si coincide, quien paga y luego quien recibe, por la regla 13). Ignora los saldos cero.
- [ ] La orden `liquidar "<grupo>"` está en la tabla de órdenes, con la descripción "propone los pagos que dejan las cuentas a cero", y no admite opciones.
- [ ] Salida con pagos: una línea por pago, `<quien paga> paga <importe> a <quien recibe>`, sin cabecera ni pie, con código 0.
- [ ] Sin pagos: exactamente `Las cuentas están a cero.`, con código 0.
- [ ] Errores (código 1): grupo que no existe (`No existe un grupo con el nombre "X".`), grupo ilegible y errores de uso (falta el grupo, sobra un argumento con la pista de las comillas, opción desconocida), cada error de uso seguido de `Uso: pnpm cuentas liquidar "<grupo>"`.
- [ ] Liquidar no modifica el fichero del grupo.
- [ ] `ARCHITECTURE.md` nombra los módulos de dominio nuevos (saldos y liquidación).
- [ ] Tests a través de `ejecutar` con `CUENTAS_DIR` temporal para los escenarios 1 y 3 a 13 de la especificación.
- [ ] `pnpm typecheck` y `pnpm test` en verde.
