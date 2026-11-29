# Proposal

## Why

Hoy la CLI deja crear grupos y anotar gastos, pero no dice cómo quedan las cuentas: para saber quién debe y a quién le deben hay que sumar a mano. El saldo de cada miembro (reglas 8 y 9 de `docs/domain-model.md`) es el dato que falta y la base de la liquidación que vendrá después.

## What Changes

- Nueva orden `saldos "<grupo>"` (por ejemplo, `pnpm cuentas saldos "Piso Lavapiés"`) que muestra el saldo de cada miembro del grupo: una línea por miembro, con su nombre y su saldo en euros, de mayor a menor saldo y, a igual saldo, por orden alfabético (regla 13).
- Nueva función pura de dominio que calcula los saldos de un grupo a partir de sus gastos, con las partes de `repartirIgual`, en céntimos enteros.
- La orden aparece en la ayuda (`pnpm cuentas ayuda`), que sale de la tabla de órdenes de `src/cli.ts`.
- La orden solo lee: no cambia ningún fichero de datos.
- Fuera de alcance: los pagos entre miembros (todavía no se pueden registrar, así que el saldo hoy solo depende de los gastos), la liquidación y cualquier opción de formato u orden de la salida.

## Capabilities

### New Capabilities
- `saldos`: cálculo del saldo de cada miembro de un grupo y la orden de la CLI que los muestra.

### Modified Capabilities
<!-- Ninguna: openspec/specs/ todavía no tiene capacidades. -->

## Impact

- Código nuevo: `src/dominio/saldo.ts` (cálculo) y `src/ordenes/saldos.ts` (orden).
- Código cambiado: `src/cli.ts` (una fila nueva en la tabla de órdenes).
- Tests nuevos: `tests/saldo.test.ts` (reglas 8 y 9) y `tests/saldos.test.ts` (la orden a través de `ejecutar`); `tests/cli.test.ts` comprueba la ayuda.
- Datos: sin cambios de formato. Se leen los ficheros existentes, también los que no tienen `gastos`.
- Sin dependencias nuevas.
