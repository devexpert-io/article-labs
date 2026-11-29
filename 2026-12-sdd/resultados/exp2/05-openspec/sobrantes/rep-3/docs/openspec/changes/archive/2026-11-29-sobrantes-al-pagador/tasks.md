# Tasks

## 1. Regla de dominio

- [x] 1.1 Cambiar `repartirIgual` en `src/dominio/gasto.ts` para que reciba el pagador y dé un céntimo sobrante al pagador si participa. Los demás sobrantes van por orden alfabético entre el resto y la salida sigue ordenada alfabéticamente. Actualizar el comentario de la función y el de la cabecera. Verificar con `pnpm typecheck`, que debe señalar la llamada de `gasto-anotar.ts`.
- [x] 1.2 Actualizar `tests/gasto.test.ts` con los escenarios de `specs/reparto-de-gastos/spec.md`: Carlos paga 10,00 € (Carlos 3,34 €), Ana paga 10,00 € (Ana 3,34 €), Dani paga 10,02 € (Ángel y Dani 2,51 €), carlos paga 10,03 € (Ángel, Bea y carlos 2,51 €) y Ana paga 20,01 € sin participar (Bea 10,01 €). Ampliar la prueba de suma y de diferencia máxima de un céntimo para que recorra cada pagador posible, también uno que no participa. Verificar con `pnpm test tests/gasto.test.ts`.

## 2. CLI

- [x] 2.1 Pasar `gasto.pagador` a `repartirIgual` en `src/ordenes/gasto-anotar.ts`. Verificar con `pnpm typecheck`.
- [x] 2.2 Actualizar en `tests/gasto-anotar.test.ts` el escenario 1, que pasa a ser "Partes: Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.", y el escenario 2, con Dani como pagador: "Ángel 2,51 €, Bea 2,50 €, carlos 2,50 € y Dani 2,51 €". Renombrar los títulos de los tests para que describan la regla nueva. Verificar con `pnpm test tests/gasto-anotar.test.ts`.

## 3. Documentación

- [x] 3.1 Reescribir la regla 4 de `docs/domain-model.md`. Si el pagador participa, se lleva un céntimo sobrante y los demás van de uno en uno por orden alfabético entre el resto. Si no participa, todos van por orden alfabético. Poner como ejemplo a Carlos pagando 10,00 €. Añadir a los escenarios importantes la cena pagada por Carlos y revisar que el caso límite "nadie recibe más de un céntimo de más" siga siendo cierto. Precisar "Céntimos sobrantes" en `CONTEXT.md` si hace falta. Verificar releyendo que los ejemplos coinciden con los tests.

## 4. Verificación final

- [x] 4.1 Ejecutar `pnpm typecheck` y `pnpm test` sin fallos. Probar a mano con `CUENTAS_DIR` en una carpeta temporal: `pnpm cuentas grupo crear "Piso" --miembros Ana,Bea,Carlos` y `pnpm cuentas gasto anotar "Piso" "Cena" --importe 10,00 --pagador Carlos`. Comprobar que la salida muestra "Carlos 3,34 €".

## Workflow follow-up

- Archivar el cambio con `openspec archive sobrantes-al-pagador` después de la revisión.
