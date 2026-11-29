# Build Brief: liquidar

Feature `liquidar` de `feature_list.json`. Las reglas de dominio están en `docs/domain-model.md` (reglas 8, 10 y 14-16). Aquí solo va el alcance y el comportamiento de la CLI.

## Problem

Después de anotar gastos, el grupo no sabe quién tiene que pagar a quién para quedar en paz. Hacerlo a ojo da más pagos de los necesarios.

## Current Workaround / Existing System

La CLI solo crea grupos y anota gastos. Los saldos y los pagos propuestos se calculan a mano.

## Target Users

Los miembros de un grupo pequeño (un piso, un viaje, una cena) que usan la CLI en su terminal.

## Goals

- Nueva orden `liquidar "<grupo>"` que muestra la liquidación del grupo.
- La liquidación tiene siempre el mínimo exacto de pagos propuestos (regla 14). Nunca una aproximación voraz.
- La salida es determinista (regla 15).
- Calcular la liquidación no cambia el fichero del grupo (regla 10).

## Non-Goals

- Registrar pagos, ni ninguna orden `pago`. La función de saldo los recibe como parámetro, pero por ahora la orden le pasa una lista vacía.
- Una orden `saldos` visible para el usuario.
- Cambiar el formato del fichero del grupo o leer un campo `pagos`.
- Límite de tamaño o método voraz de respaldo para grupos grandes (ver `docs/risks-and-open-questions.md`).

## MVP Slice

1. Dominio (funciones puras, en céntimos enteros):
   - el saldo de cada miembro (regla 8) a partir de los gastos y de una lista de pagos;
   - la liquidación a partir de los saldos (reglas 14-16): una búsqueda exacta sobre subconjuntos, posible porque los grupos son pequeños.
2. Orden `src/ordenes/liquidar.ts` y su fila en la tabla de `src/cli.ts`. El uso es `liquidar "<grupo>"` y la descripción "propone los pagos que dejan las cuentas a cero".

### Comportamiento de la CLI

- Una línea por pago propuesto: `<quien paga> paga <importe> a <quien recibe>`, por ejemplo `Bea paga 3,33 € a Ana`. El importe se escribe con `formatearImporte` y los nombres como están guardados.
- Orden de las líneas: de mayor a menor importe. A igual importe, por orden alfabético de quien paga (regla 13), y después de quien recibe.
- Si no hay pagos propuestos, la salida es exactamente `Las cuentas están a cero.` y el código es 0.
- Si el grupo no existe o no se puede leer, se usan los mismos mensajes que `gasto anotar` y el código es 1.
- Las opciones desconocidas o la falta del nombre del grupo se rechazan con `leerArgumentos`, como en las demás órdenes, con código 1.

## Validation Plan

Todo se prueba con tests, la CLI a través de `ejecutar` y con una carpeta temporal en `CUENTAS_DIR`:

- Los escenarios de `docs/domain-model.md`: la cena de 10,00 € y el caso de 5 miembros donde el método voraz falla (3 pagos, no 4).
- Propiedad: al aplicar los pagos propuestos a los saldos, todos quedan a cero, y el número de pagos coincide con el de una búsqueda exhaustiva de referencia en casos pequeños.
- Los saldos siempre suman cero (regla 9).
- Determinismo y orden de las líneas, incluidos los empates de importe.
- Grupo sin gastos, miembro con saldo cero, grupo inexistente o ilegible, y que el fichero no cambia después de `liquidar`.

## Success Criteria

`pnpm typecheck` y `pnpm test` pasan, y `pnpm cuentas liquidar "<grupo>"` muestra la lista mínima con el formato acordado.

## Code Quality Baseline

- Lint: none for now. El proyecto no tiene linter y esta feature no lo introduce.
- Format check: none for now, por el mismo motivo.
- Type check: `pnpm typecheck` (TypeScript estricto).
- Tests: `pnpm test` (vitest).
- Enforced by: la verificación de `feature_list.json` y `AGENTS.md`. No hay pre-commit ni CI.

## Notes

Sin interfaz visual: no aplica `DESIGN.md`.
