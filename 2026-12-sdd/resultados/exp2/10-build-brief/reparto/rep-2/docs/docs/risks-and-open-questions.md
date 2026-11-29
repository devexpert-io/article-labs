# Risks and Open Questions

## Blocking Next Phase

Ninguna.

## Implementation-Time Questions

- Nombre y forma exacta del campo guardado (`reparto.tipo`, `reparto.pesos`) y de la función de partes. La propuesta está en `docs/build-brief.md`.
- Texto exacto del error para valores no enteros o 0. Solo está fijado el de la suma de porcentajes.
- Actualizar `ARCHITECTURE.md`, que hoy dice que las partes se recalculan con `repartirIgual`.

## Later / Not MVP

- Reparto por importes fijos.
- Mostrar la forma de reparto en listados de gastos, cuando existan.

## Assumptions

- Las features futuras de saldo y liquidación usarán la misma función de partes, no `repartirIgual` directamente.

## Risks

- Desbordamiento: `importe × peso` en céntimos sigue siendo un entero exacto para importes y pesos realistas (muy por debajo de 2^53). No hace falta `BigInt`.
- Choque de términos: `--partes` en la CLI frente a `Parte` (importe) en el dominio. Se resuelve con `Peso` en el código y los documentos (ver `CONTEXT.md`).

## Research Tasks

Ninguna.
