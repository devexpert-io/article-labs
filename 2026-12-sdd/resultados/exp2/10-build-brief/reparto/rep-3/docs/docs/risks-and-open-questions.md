# Risks and Open Questions

## Blocking Next Phase

Ninguna.

## Implementation-Time Questions

Ninguna. Los mensajes de error y el cálculo con `BigInt` quedaron fijados en `docs/specs/reparto-desigual.md`.

## Later / Not MVP

- Reparto por importes fijos.
- Mostrar el reparto (pesos o porcentajes) al listar gastos, cuando exista esa orden.

## Assumptions

- Los futuros saldos y la liquidación calcularán las partes con la misma función que la confirmación.

## Risks

- Confundir **parte** (importe) con **peso** en el código, porque la opción se llama `--partes`. Se mitiga con el glosario de `CONTEXT.md`.
- Un cambio futuro de la regla de redondeo cambiaría las partes de los gastos ya guardados, porque se recalculan. Es aceptable mientras la regla 16 sea estable.

## Research Tasks

Ninguna.
