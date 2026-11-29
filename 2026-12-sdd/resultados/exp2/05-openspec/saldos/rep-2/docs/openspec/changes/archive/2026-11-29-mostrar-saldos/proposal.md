# Proposal

## Why

Ya se pueden crear grupos y anotar gastos, pero no hay forma de saber cómo van las cuentas: quién ha puesto de más y quién debe. El saldo de cada miembro es el dato que da sentido a los gastos anotados y la base de la liquidación que vendrá después.

## What Changes

- Nueva orden `saldos "<grupo>"` (por ejemplo, `pnpm cuentas saldos "Piso Lavapiés"`) que muestra una línea por miembro con su nombre y su saldo.
- El saldo se calcula cada vez a partir de los gastos del grupo (regla 8 de `docs/domain-model.md`) y no se guarda. Como todavía no existen los pagos, de momento solo cuentan los gastos; cuando se añadan los pagos, entrarán en el mismo cálculo.
- Los saldos se muestran en euros con dos decimales: con `+` si al miembro le deben, con `-` si debe y `0,00 €` si está a cero. Las líneas van de mayor a menor saldo, empezando por el miembro al que más le deben; si dos miembros tienen el mismo saldo, van por orden alfabético sin distinguir mayúsculas ni tildes (regla 13).
- El nombre del grupo se resuelve igual que en `gasto anotar`: sin distinguir mayúsculas, tildes ni espacios. Si el grupo no existe o su fichero no se puede leer, la orden falla con un mensaje claro y código 1.
- La orden aparece en `pnpm cuentas ayuda`.
- La orden solo lee: no crea ni modifica ningún fichero.

## Capabilities

### New Capabilities
- `saldos`: cálculo del saldo de cada miembro de un grupo y la orden de la CLI que lo muestra.

### Modified Capabilities
<!-- Ninguna: no hay specs previas en openspec/specs/ y el comportamiento de grupo crear y gasto anotar no cambia. -->

## Impact

- `src/dominio/`: nueva función pura para calcular saldos a partir de un grupo con gastos, reutilizando `repartirIgual`.
- `src/dominio/dinero.ts`: formato de un saldo con signo.
- `src/ordenes/`: nueva orden `saldos`; la lectura del grupo con sus mensajes de error se comparte con `gasto anotar`.
- `src/cli.ts`: nueva fila en la tabla de órdenes (y, por tanto, en la ayuda).
- Tests nuevos del dominio y de la orden a través de `ejecutar`. Sin dependencias nuevas ni cambios en el formato de los ficheros de datos.
