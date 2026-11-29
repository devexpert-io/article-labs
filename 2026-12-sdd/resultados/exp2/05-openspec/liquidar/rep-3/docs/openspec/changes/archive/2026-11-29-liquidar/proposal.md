# Proposal

## Why

Hoy la CLI anota gastos, pero no dice cómo dejar las cuentas a cero: cada miembro tendría que calcular a mano su saldo y decidir a quién pagar. La regla 10 de `docs/domain-model.md` define la liquidación como la lista con el menor número de pagos propuestos que deja todos los saldos a cero, y es lo que el grupo necesita para cerrar un viaje o un mes de piso.

## What Changes

- Nueva orden `liquidar "<grupo>"` que lee el grupo, calcula el saldo de cada miembro y muestra la liquidación: una línea por pago propuesto con el formato `Bea paga 3,33 € a Ana`, de mayor a menor importe y, a igual importe, por orden alfabético de quien paga.
- Si todos los saldos son cero (grupo sin gastos, o gastos que se compensan), la orden muestra exactamente `Las cuentas están a cero.` y sale con código 0: no es un error.
- La orden no escribe nada: calcular la liquidación no cambia el grupo (regla 10).
- Nuevas funciones puras en el dominio:
  - cálculo de saldos a partir de los gastos (regla 8; los pagos registrados todavía no existen en el MVP, así que hoy solo cuentan los gastos);
  - cálculo de la liquidación con el número mínimo de pagos propuestos, exacto, no aproximado.
- Errores con código 1 y mensaje claro, igual que `gasto anotar`: falta el grupo, sobran argumentos, opción desconocida, el grupo no existe o no se puede leer.
- La ayuda incluye la nueva orden.

## Capabilities

### New Capabilities
- `liquidacion`: cálculo de los saldos de un grupo y de la lista más corta de pagos propuestos que los deja a cero, y la orden `liquidar` que la muestra.

### Modified Capabilities
<!-- Ninguna: no hay specs existentes en openspec/specs/. -->

## Impact

- Código nuevo: `src/dominio/saldo.ts`, `src/dominio/liquidacion.ts`, `src/ordenes/liquidar.ts`.
- `src/cli.ts`: una fila más en la tabla de órdenes.
- Lectura del grupo para una orden: la que hoy hace `src/ordenes/gasto-anotar.ts` pasa a una función compartida en `src/ordenes/` para no duplicarla.
- Tests nuevos para saldos, liquidación y la orden a través de `ejecutar`.
- `ARCHITECTURE.md`: se añaden los módulos nuevos del dominio al esquema de capas.
- Sin dependencias nuevas y sin cambios en el formato de los ficheros de datos.

## Fuera de alcance

- Registrar pagos (`pago registrar`) y que cuenten en los saldos. Cuando exista, `calcularSaldos` los sumará según la regla 8.
- Una orden para ver los saldos por separado.
