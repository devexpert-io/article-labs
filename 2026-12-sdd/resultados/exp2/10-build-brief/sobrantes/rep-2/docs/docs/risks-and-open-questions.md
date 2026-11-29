# Risks and Open Questions

## Blocking Next Phase

Ninguna.

## Implementation-Time Questions

- Firma de `repartirIgual`: tiene que recibir el pagador. Hay que revisar todos los sitios que la llaman (hoy, `src/ordenes/gasto-anotar.ts`) y el cálculo de saldos cuando exista.
- Orden de las partes en la salida: se mantiene el orden alfabético de participantes. Solo cambia quién recibe los céntimos.

## Later / Not MVP

- Repartos que no sean a partes iguales.

## Assumptions

- El pagador siempre es miembro del grupo (regla 7). Para saber si participa, se compara con la misma clave que los nombres (`claveDeNombre`).
- Como todavía no se registran pagos, recalcular los gastos ya anotados no descuadra ninguna liquidación ya pagada.

## Risks

- Cambio retroactivo: los saldos de los gastos ya anotados pueden moverse un céntimo. Es aceptado y no hay aviso en la CLI.
- Los tests actuales fijan la regla antigua (sobrantes por orden alfabético aunque pague otro) y hay que reescribirlos, no borrarlos.
