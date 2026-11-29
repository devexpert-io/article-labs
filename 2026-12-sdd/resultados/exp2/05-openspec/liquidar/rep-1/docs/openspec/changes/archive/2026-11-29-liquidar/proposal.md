# Proposal

## Why

Hoy se pueden crear grupos y anotar gastos, pero el grupo no tiene forma de saber cómo dejar las cuentas a cero. La regla 10 de `docs/domain-model.md` define la liquidación como la lista con el menor número de pagos propuestos que deja todos los saldos a cero; esta orden la hace visible.

## What Changes

- Nueva orden `liquidar "<grupo>"` en la CLI, con su fila en la tabla de órdenes y en la ayuda.
- La orden lee el grupo, calcula los saldos a partir de sus gastos (regla 8) y propone la liquidación: una línea por pago propuesto con el formato `Bea paga 3,33 € a Ana`.
- La liquidación tiene el menor número posible de pagos propuestos (regla 10), no solo "pocos". Su resultado es determinista: con los mismos datos, las mismas líneas en el mismo orden.
- Si todos los saldos son cero (por ejemplo, un grupo sin gastos), la orden lo dice con un mensaje en lugar de una lista vacía.
- Calcular la liquidación no escribe nada: el fichero del grupo no cambia.
- Nuevas funciones puras en `src/dominio/`: cálculo de saldos y cálculo de la liquidación.
- Fuera de alcance: registrar pagos, borrar gastos y mostrar saldos con una orden propia. Como todavía no hay pagos registrados, los saldos salen solo de los gastos; cuando exista la feature de pagos, el cálculo de saldos los incluirá.

## Capabilities

### New Capabilities
- `liquidacion`: calcular y mostrar, para un grupo, la lista más corta de pagos propuestos que deja todos los saldos a cero.

### Modified Capabilities
- Ninguna (no hay specs previas en `openspec/specs/`).

## Impact

- Código nuevo: `src/dominio/saldo.ts`, `src/dominio/liquidacion.ts`, `src/ordenes/liquidar.ts`.
- Código cambiado: `src/cli.ts` (fila nueva en `ORDENES`).
- Tests nuevos: `tests/saldo.test.ts`, `tests/liquidacion.test.ts`, `tests/liquidar.test.ts`; ampliar `tests/cli.test.ts` con la ayuda.
- Sin cambios en el formato de los ficheros de datos ni en `src/almacen.ts`. Sin dependencias nuevas.
