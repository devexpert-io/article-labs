# Build Brief: céntimos sobrantes al pagador

Feature `sobrantes-al-pagador` de `feature_list.json`. Las reglas están en `docs/domain-model.md` (reglas 4, 13 y 14).

## Problem

Cuando un importe no se divide exacto, los céntimos sobrantes van por orden alfabético. Si paga Carlos una cena de 10,00 € entre Ana, Bea y Carlos, Ana debe 3,34 €: le toca un céntimo más solo por su nombre. Quien ha adelantado el dinero es el pagador y es él quien tiene que asumir el céntimo.

## Current Workaround / Existing System

`repartirIgual` (`src/dominio/gasto.ts`) ordena a los participantes alfabéticamente y da un céntimo de más a los primeros. No recibe al pagador. Las partes no se guardan: se recalculan al anotar y al leer.

## Target Users

Los miembros de un grupo que anotan gastos con la CLI. No hay roles ni permisos que cambien.

## Goals

- Si el pagador es participante, el primer céntimo sobrante se suma a su parte.
- Los demás sobrantes van de uno en uno, por orden alfabético, al resto de participantes. Nadie recibe más de un céntimo de más.
- Si el pagador no es participante, el reparto sigue igual que ahora: los sobrantes van por orden alfabético entre los participantes.
- La regla vale para todos los gastos, también los ya anotados.

## Non-Goals

- Guardar las partes o la versión de la regla en el fichero del grupo. El formato JSON no cambia y no hay migración.
- Repartos que no sean a partes iguales (por porcentajes, por importes o por unidades).
- Avisar de los saldos que cambian en los gastos anteriores.
- Interfaz visual: es una CLI y no hace falta `DESIGN.md`.

## MVP Slice

Cambiar el reparto del dominio para que tenga en cuenta al pagador y usarlo desde `gasto anotar`, que muestra las partes de cada participante. El mensaje sigue igual y solo cambian los importes.

## Validation Plan

Tests de dominio para `repartirIgual` y tests de CLI a través de `ejecutar`, con `CUENTAS_DIR` temporal:

- 10,00 € que paga Carlos entre Ana, Bea y Carlos: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.
- 10,02 € que paga Dani entre Ángel, Bea, carlos y Dani: Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €.
- Pagador que no participa: los sobrantes van por orden alfabético entre los participantes, como ahora.
- Importe exacto: todas las partes iguales, pague quien pague.
- Para varios importes y números de participantes: las partes suman el importe (regla 5), y ninguna supera a otra en más de un céntimo.

Los tests actuales que fijan el reparto anterior (escenarios 1 y 2 de `tests/gasto-anotar.test.ts` y los de `repartirIgual` en `tests/gasto.test.ts`) se actualizan con la regla nueva.

## Success Criteria

- `pnpm typecheck` y `pnpm test` pasan.
- `docs/domain-model.md` y el código dicen lo mismo, y ningún comentario ni test sigue describiendo la regla anterior.

## Code Quality Baseline

- Lint: none for now. El proyecto no tiene linter y esta feature no lo añade.
- Format check: none for now, por el mismo motivo.
- Type check: `pnpm typecheck` (`tsc --noEmit`, TypeScript estricto).
- Tests: `pnpm test` (Vitest).
- Enforced by: verificación de la feature en `feature_list.json`. No hay `init.sh`, pre-commit ni CI.
