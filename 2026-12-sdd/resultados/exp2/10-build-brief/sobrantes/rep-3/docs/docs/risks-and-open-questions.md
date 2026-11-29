# Risks and Open Questions

## Blocking Next Phase

Ninguna.

## Implementation-Time Questions

- Cómo llega el pagador al reparto: un parámetro más en `repartirIgual` o recibir el `Gasto` entero. En los dos casos, la función sigue siendo pura y sigue en `src/dominio/gasto.ts`.
- Orden de las partes en el mensaje de `gasto anotar`. Posición inicial: el orden alfabético de ahora, sin poner al pagador primero, para que el mensaje solo cambie en los importes.
- `ARCHITECTURE.md` nombra `repartirIgual`. Si cambia de nombre o de firma, hay que actualizarlo.

## Later / Not MVP

- Guardar las partes de cada gasto si algún día hay repartos que no sean a partes iguales o hace falta congelar los gastos anteriores.

## Assumptions

- Los grupos que ya existen tienen pocos gastos y todavía no hay órdenes de saldo ni de liquidación, así que recalcular los gastos anteriores con la regla nueva no deshace ningún saldo que alguien ya haya consultado.
- El pagador siempre es miembro del grupo (regla 7). Para saber si es participante se compara su nombre tal como está guardado, ya resuelto por `buscarMiembro`.

## Risks

- Cambio retroactivo: un gasto anotado antes del cambio puede mover un céntimo de un miembro a otro. Se acepta, y los saldos siguen sumando cero (regla 9).
- Tests que describen la regla anterior y siguen pasando por casualidad, por ejemplo cuando el pagador es el primero por orden alfabético. Los tests nuevos tienen que usar un pagador que no sea el primero alfabéticamente.
