# Tasks

## 1. Reparto en el dominio

- [x] 1.1 Añadir el parámetro `pagador` a `repartirIgual` en `src/dominio/gasto.ts` y aplicar la regla: un céntimo sobrante al pagador si participa, el resto por orden alfabético sin él; actualizar el comentario de la función. Verificar con `pnpm typecheck` (fallará en `gasto-anotar.ts` hasta 2.1).
- [x] 1.2 Actualizar `tests/gasto.test.ts` con los escenarios de `specs/reparto-de-gastos/spec.md` (Carlos paga 10,00 €; Ana paga 10,00 €; 0,01 € entre tres; Dani paga 10,02 €; Bea paga 10,03 €; pagador que no participa; un solo participante) y ampliar la prueba de suma e invariante de un céntimo para que recorra distintos pagadores, incluido uno que no participa. Verificar con `pnpm test tests/gasto.test.ts`.
- [x] 1.3 Reescribir la regla 4 de `docs/domain-model.md` (céntimo al pagador, resto alfabético, pagador que no participa), ajustar la referencia de la regla 13 y comprobar que el escenario de la cena y el caso límite "nadie recibe más de un céntimo de más" siguen siendo ciertos; revisar la mención a `repartirIgual` en `ARCHITECTURE.md`. Verificar releyendo que los ejemplos coinciden con los tests de 1.2.

## 2. Orden `gasto anotar`

- [x] 2.1 Pasar `gasto.pagador` a `repartirIgual` en `src/ordenes/gasto-anotar.ts`. Verificar con `pnpm typecheck`.
- [x] 2.2 Actualizar los escenarios 1 y 2 de `tests/gasto-anotar.test.ts` (nombres y salidas: Carlos 3,34 €; Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €) y añadir uno con pagador que no participa y sobrantes. Verificar con `pnpm test tests/gasto-anotar.test.ts`.

## 3. Comprobación final

- [x] 3.1 Ejecutar `pnpm typecheck` y `pnpm test` completos, y probar a mano con `CUENTAS_DIR` en una carpeta temporal: `pnpm cuentas grupo crear ...` y `pnpm cuentas gasto anotar ... --pagador Carlos` muestra `Carlos 3,34 €`.
