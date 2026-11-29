# Build Brief: liquidar

Feature `liquidar` de `feature_list.json`. Este brief cubre solo esa feature. El producto completo está descrito en `README.md`, `CONTEXT.md` y `docs/domain-model.md`.

## Problem

Un grupo ya puede anotar gastos, pero nadie sabe qué pagos hay que hacer para quedar en paz. Hacer las cuentas a mano lleva a pagos de más, por ejemplo cuando todos le pagan a uno y luego ese reparte.

## Current Workaround / Existing System

Ninguna orden calcula saldos ni propone pagos. Ahora mismo hay que sumar los gastos a mano.

## Target Users

Cualquier miembro que use la CLI por el grupo. No hay roles ni permisos: quien tiene acceso a la carpeta de datos puede liquidar cualquier grupo.

## Goals

- Orden `liquidar "<grupo>"` que muestra la liquidación del grupo, con un pago propuesto por línea: `Bea paga 3,33 € a Ana`.
- La liquidación tiene siempre el menor número de pagos posible (regla 10). Se busca el mínimo exacto probando combinaciones de miembros, sin aproximaciones.
- El orden de las líneas es fijo (regla 14): primero el importe, de mayor a menor; si empatan, quien paga en orden alfabético; si también coincide, quien recibe en orden alfabético.
- La misma entrada da siempre la misma salida.
- Si todos los saldos son cero, la salida es exactamente `Las cuentas están a cero.` y el código es 0.

## Non-Goals

- Registrar pagos (por ejemplo, `pago registrar`). Será otra feature.
- Mostrar saldos (por ejemplo, `saldos "<grupo>"`). Será otra feature.
- Guardar la liquidación: se calcula cada vez y no escribe nada.
- Límite de miembros u otro algoritmo para grupos grandes (ver supuestos en `docs/risks-and-open-questions.md`).
- Interfaz visual. La salida es texto de terminal, así que no hace falta `DESIGN.md`.

## MVP Slice

1. Dominio (funciones puras en `src/dominio/`):
   - Saldos de un grupo a partir de sus gastos y pagos (regla 8). Hoy la lista de pagos siempre está vacía, pero la función ya la recibe.
   - Liquidación mínima a partir de los saldos (reglas 10 y 14).
2. Orden `src/ordenes/liquidar.ts`, con su fila en la tabla de `src/cli.ts` y su línea en la ayuda.
3. Importes con el formato de `src/dominio/dinero.ts`: `3,33 €`.

## Validation Plan

Tests de dominio:

- Escenario de la cena (Ana paga 10,00 € entre Ana, Bea y Carlos): `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`, en ese orden.
- Caso en que la estrategia de cruzar al que más debe con al que más le deben da 4 pagos y el mínimo son 3. Saldos: Ana +4, Bea +3, Carlos −2, Dani −2, Eva −3. Resultado: `Eva paga 3,00 € a Bea`, `Carlos paga 2,00 € a Ana`, `Dani paga 2,00 € a Ana`.
- Propiedades en varios grupos: si se aplican los pagos propuestos a los saldos, todos quedan a cero; hay como mucho n − 1 pagos; ningún pago es de un miembro a sí mismo; todos los importes son mayores que cero.
- Grupo sin gastos, o con saldos que ya son cero: la liquidación está vacía.
- Escenario "liquidar y pagar": aplicar los pagos propuestos como si fueran pagos del grupo y volver a liquidar da una lista vacía.
- Desempates de la regla 14 cuando hay importes iguales.

Tests de la CLI a través de `ejecutar`, con `CUENTAS_DIR` en una carpeta temporal:

- Salida línea a línea y código 0.
- `Las cuentas están a cero.` en un grupo recién creado.
- Grupo que no existe, fichero ilegible y opción desconocida: código 1 y un mensaje claro.
- Calcular la liquidación no cambia el fichero del grupo.

## Success Criteria

- Todos los tests anteriores pasan, junto con `pnpm typecheck` y `pnpm test`.
- `pnpm cuentas ayuda` muestra la orden `liquidar`.

## Code Quality Baseline

- Lint: none for now. El repo no tiene linter configurado y esta feature no lo añade.
- Format check: none for now, por el mismo motivo.
- Type check: `pnpm typecheck` (`tsc --noEmit`, TypeScript estricto).
- Tests: `pnpm test` (vitest).
- Enforced by: la verificación de la feature en `feature_list.json`. No hay pre-commit ni CI.
