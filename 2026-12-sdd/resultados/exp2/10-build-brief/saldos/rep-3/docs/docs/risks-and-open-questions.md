# Risks and Open Questions

## Blocking Next Phase

Ninguna.

## Implementation-Time Questions

- Nombre y firma de la función de saldo en `src/dominio/`: un fichero nuevo (`saldo.ts`) o dentro de `gasto.ts`. Se recomienda un fichero nuevo, porque los pagos también lo usarán.

## Later / Not MVP

- Contar los pagos en el saldo (regla 8 completa) cuando exista la feature de registrar pagos.
- No contar los gastos borrados cuando exista la feature de borrar gastos.

## Assumptions

- Mientras no existan pagos, el saldo es lo pagado en gastos menos las partes. Todos los gastos guardados cuentan, porque todavía no se pueden borrar.
- Las partes se recalculan con `repartirIgual`, igual que al anotar. No se guardan.

## Risks

- Si la feature de pagos o la de borrar gastos no actualiza la función de saldo, los saldos mostrados serán incorrectos sin dar ningún error. Mitigación: el cálculo vive en una sola función pura y la regla 9 está cubierta por tests.

## Research Tasks

Ninguna.
