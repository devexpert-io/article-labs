# Build Brief: céntimos sobrantes al pagador

Feature `sobrantes-al-pagador` de `feature_list.json`. Las reglas están en `docs/domain-model.md` (reglas 4, 13 y 14).

## Problem

Cuando un importe no se divide exacto, hoy los céntimos sobrantes van por orden alfabético entre los participantes. Así, un participante que no ha pagado puede acabar debiendo un céntimo más que los demás, mientras que el pagador, que ya ha adelantado el dinero, no carga con ninguno.

## Current Workaround / Existing System

`repartirIgual` (`src/dominio/gasto.ts`) reparte los sobrantes de uno en uno por orden alfabético, sin mayúsculas ni tildes. No sabe quién es el pagador.

## Target Users

Los miembros de un grupo que anotan gastos y consultan sus partes con la CLI.

## Goals

- Si el pagador participa y sobra algún céntimo, el primero es para el pagador.
- Los demás sobrantes van de uno en uno, por orden alfabético, al resto de participantes.
- Nadie recibe más de un céntimo de más, tampoco el pagador.
- Si el pagador no participa, no tiene parte y los sobrantes se reparten como hasta ahora.
- La regla vale para todos los gastos, también para los anotados antes del cambio, porque las partes se recalculan.

## Non-Goals

- Cambiar el formato del fichero del grupo o guardar las partes.
- Migrar datos o mantener la regla antigua para los gastos anteriores.
- Repartos que no sean a partes iguales (por porcentaje, por importes fijos).
- Cambiar el orden en que la CLI enumera las partes.

## MVP Slice

Cambiar `repartirIgual` para que reciba el pagador. Desde `gasto anotar`, las partes mostradas siguen la regla nueva, y lo mismo cualquier cálculo que use `repartirIgual`.

## Validation Plan

Tests de dominio y de CLI (a través de `ejecutar`, con `CUENTAS_DIR` temporal):

- 10,00 € que paga Carlos entre Ana, Bea y Carlos: Carlos 3,34 €, Ana 3,33 € y Bea 3,33 €.
- 10,02 € que paga Carlos entre Ana, Bea, Carlos y Dani: Carlos 2,51 €, Ana 2,51 €, Bea 2,50 € y Dani 2,50 €.
- 10,02 € que paga Dani entre Bea, carlos, Ángel y Dani: Dani 2,51 €, Ángel 2,51 €, Bea 2,50 € y carlos 2,50 €.
- 20,01 € que paga Ana entre Bea y Carlos (Ana no participa): Bea 10,01 € y Carlos 10,00 €.
- Importe exacto: el pagador no recibe nada de más.
- Propiedad: las partes suman el importe y ninguna supera a otra en más de un céntimo.
- Gasto ya guardado con la regla antigua: al recalcularlo sale con la regla nueva.

Hay que actualizar los tests que fijan la regla antigua: `tests/gasto.test.ts` y los escenarios 1 y 2 de `tests/gasto-anotar.test.ts`.

## Success Criteria

Todos los escenarios de arriba pasan y `pnpm typecheck` y `pnpm test` salen limpios.

## Code Quality Baseline

- Lint: ninguno por ahora. El proyecto no lo tiene y esta feature no lo justifica.
- Format check: ninguno por ahora, por el mismo motivo.
- Type check: `pnpm typecheck` (TypeScript estricto).
- Tests: `pnpm test` (vitest).
- Enforced by: verificación de la feature en `feature_list.json`.

## Notes

Es una feature sin interfaz visual, así que no hay `DESIGN.md`.
