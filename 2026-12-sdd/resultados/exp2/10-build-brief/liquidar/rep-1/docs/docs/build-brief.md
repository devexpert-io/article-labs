# Build Brief: liquidar

## Problem

Un grupo ve sus gastos anotados, pero no sabe qué pagos hacer para dejar las cuentas a cero. Hacer esa cuenta a mano es pesado y suele acabar en más pagos de los necesarios.

## Current Workaround / Existing System

La CLI tiene `grupo crear` y `gasto anotar`. Los saldos (regla 8) no se muestran y todavía no se pueden registrar pagos.

## Target Users

Los miembros de un grupo pequeño (una casa, un viaje, una cena) que usan la CLI para cerrar cuentas.

## Goals

- Orden `liquidar "<grupo>"` que muestre la liquidación (regla 10): el menor número exacto de pagos propuestos.
- Una línea por pago propuesto: `Bea paga 3,33 € a Ana`, con el importe de `formatearImporte`.
- Una salida determinista (reglas 14 y 15), para que los tests y el usuario vean siempre el mismo resultado.
- Si no hace falta ningún pago: `Las cuentas están a cero.` con código 0.

## Non-Goals

- Registrar pagos y mostrar saldos: son otras features. Cuando existan los pagos, la liquidación tendrá que tenerlos en cuenta (regla 8) sin cambiar esta orden.
- Usar una heurística o el método voraz. Se busca el mínimo exacto.
- Poner un límite al número de miembros (ver riesgos).
- Guardar la liquidación: se calcula y no cambia nada.

## MVP Slice

1. Una función pura de dominio que calcula los saldos de un grupo a partir de sus gastos.
2. Una función pura de dominio que recibe los saldos en céntimos y devuelve los pagos propuestos según las reglas 10, 14 y 15. Prueba combinaciones con programación dinámica sobre subconjuntos para encontrar el máximo de subgrupos que suman cero.
3. La orden `src/ordenes/liquidar.ts` y su fila en `src/cli.ts`. Los errores siguen el patrón de `gasto anotar`: falta el grupo, sobra un argumento, opción desconocida, grupo inexistente o ilegible, y en todos los casos el código es 1.

## Validation Plan

- Tests de dominio:
  - la cena de 10,00 € da 2 pagos;
  - el caso Ana +5 / Bea +3 / Carlos −5 / Dani −3 da 2 pagos y no 3;
  - con saldos a cero la lista sale vacía;
  - el orden respeta la regla 15, incluidos los empates;
  - las propiedades se cumplen en casos generados: aplicar los pagos deja los saldos a cero, cada pago tiene un importe > 0 y va entre miembros distintos, y el número de pagos es el de miembros con saldo ≠ 0 menos el de subgrupos.
- Tests de CLI a través de `ejecutar` con `CUENTAS_DIR` temporal: la salida exacta, el mensaje de cuentas a cero y los errores.
- Prueba a mano: `pnpm cuentas liquidar "<grupo>"`.

## Success Criteria

- La salida es exactamente una línea por pago propuesto, con el formato y el orden acordados.
- El número de pagos es siempre el mínimo.
- `pnpm typecheck` y `pnpm test` pasan.

## Code Quality Baseline

- Lint: ninguno por ahora. El proyecto no lo tiene configurado y TypeScript estricto cubre lo esencial.
- Format check: ninguno por ahora, por el mismo motivo.
- Type check: `pnpm typecheck`.
- Tests: `pnpm test` (vitest).
- Enforced by: la verificación de `feature_list.json` y `AGENTS.md`. No hay CI ni pre-commit.

## Notes

- Visual design: no aplica, es una CLI. No se crea `DESIGN.md`.
- No hay roles ni permisos: quien tiene acceso a la carpeta de datos ve todos los grupos.
