# Proposal

## Why

Hoy un grupo puede crearse y anotar gastos, pero no hay forma de saber cómo quedar en paz: el miembro tiene que calcular a mano quién paga a quién. La regla 10 de `docs/domain-model.md` define la liquidación como la lista con el menor número de pagos propuestos que deja todos los saldos a cero, y es el paso que cierra el ciclo "anotar → liquidar".

## What Changes

- Nueva orden `liquidar "<grupo>"` en la CLI, listada en `pnpm cuentas ayuda`.
- La orden calcula el saldo de cada miembro (regla 8) a partir de los gastos del grupo y propone la liquidación: la lista más corta de pagos propuestos que deja todos los saldos a cero (regla 10).
- Salida: una línea por pago propuesto con el formato `Bea paga 3,33 € a Ana`, de mayor a menor importe; a igualdad de importe, por orden alfabético de quien paga.
- Si todos los saldos ya son cero (por ejemplo, un grupo sin gastos), la salida es exactamente `Las cuentas están a cero.` y el código es 0.
- Liquidar no cambia nada: no escribe en la carpeta de datos (regla 10, "calcularla no cambia nada").
- Errores de uso y de lectura (falta el grupo, sobra un argumento, opción desconocida, grupo que no existe o ilegible) devuelven código 1 con un mensaje claro, igual que `gasto anotar`.
- Nuevas funciones puras de dominio para calcular saldos y la liquidación, con tests de las reglas 8, 9 y 10.

Fuera de alcance: registrar pagos y borrar gastos todavía no existen en la CLI. El cálculo del saldo solo puede contar con los gastos que hay; cuando lleguen los pagos registrados, se sumarán al saldo sin cambiar la orden `liquidar`.

## Capabilities

### New Capabilities
- `liquidacion`: cálculo de los saldos de un grupo y de la liquidación (pagos propuestos mínimos) y la orden `liquidar` que la muestra.

### Modified Capabilities
<!-- Ninguna: no hay specs existentes en openspec/specs/. -->

## Impact

- Código nuevo: `src/dominio/saldo.ts` (saldos, regla 8), `src/dominio/liquidacion.ts` (regla 10), `src/ordenes/liquidar.ts`.
- `src/cli.ts`: una fila nueva en la tabla de órdenes (y por tanto en la ayuda).
- Tests nuevos en `tests/` para el dominio y para la orden a través de `ejecutar`.
- Sin cambios en el formato de los ficheros de datos ni dependencias nuevas.
