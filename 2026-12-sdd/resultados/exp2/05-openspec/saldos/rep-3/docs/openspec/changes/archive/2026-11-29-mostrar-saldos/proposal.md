# Proposal

## Why

Hoy la CLI permite crear grupos y anotar gastos, pero no hay forma de ver cómo quedan las cuentas: el saldo de cada miembro solo se podría deducir a mano desde el fichero JSON. Ver los saldos es el paso que da sentido a anotar gastos y el que necesita la futura liquidación.

## What Changes

- Nueva orden `saldos "<grupo>"` (por ejemplo, `pnpm cuentas saldos "Piso Lavapiés"`) que muestra el saldo de cada miembro del grupo: una línea por miembro con su nombre y su saldo, por ejemplo `Ana: +6,66 €`.
- Nueva función pura de dominio que calcula los saldos de un grupo a partir de sus gastos (regla 8 de `docs/domain-model.md`), con los saldos sumando siempre cero (regla 9).
- La orden aparece en la ayuda (`pnpm cuentas ayuda`) con su uso y su descripción.
- Errores claros con `codigo: 1`: falta el grupo, sobran argumentos, opción desconocida, grupo que no existe o fichero ilegible.

Fuera de alcance: la liquidación, registrar pagos y borrar gastos. Hoy el grupo solo guarda gastos, así que el saldo sale solo de ellos; cuando existan los pagos, la función de saldos los incorporará según la regla 8.

## Capabilities

### New Capabilities
- `saldos`: cálculo del saldo de cada miembro de un grupo y la orden de la CLI que lo muestra.

### Modified Capabilities
<!-- Ninguna: openspec/specs/ todavía no tiene capacidades. -->

## Impact

- Código nuevo: `src/dominio/saldo.ts` (cálculo puro) y `src/ordenes/saldos.ts` (la orden).
- `src/cli.ts`: una fila más en la tabla de órdenes, con lo que la ayuda la incluye.
- Tests nuevos para el cálculo y para la orden a través de `ejecutar`; `tests/cli.test.ts` comprueba la ayuda.
- Sin cambios en el formato de los ficheros de datos ni en las dependencias. La orden solo lee: no escribe nada.
