# Risks and Open Questions

## Blocking Next Phase

Ninguna.

## Implementation-Time Questions

Ninguna. `Ana=33,5`, el desbordamiento (`BigInt`) y el orden guardado de `participantes` quedaron resueltos en `docs/specs/reparto-desigual.md`.

## Later / Not MVP

- Repartir por importes fijos por participante.
- Mostrar la forma de reparto (porcentajes o pesos) en un futuro listado o detalle de gastos.

## Assumptions

- Los porcentajes se tratan internamente como pesos que suman 100; solo se distinguen para validar la suma y para guardar la forma.
- El pagador puede no estar en la lista, como con `--participantes`.

## Risks

- Ficheros escritos con la versión nueva no los puede leer una versión anterior de la CLI: `leerGrupo` antiguo no conoce `reparto` y calcularía partes iguales sin avisar. Aceptable en el MVP (no hay despliegues mezclados).

## Research Tasks

Ninguna.
