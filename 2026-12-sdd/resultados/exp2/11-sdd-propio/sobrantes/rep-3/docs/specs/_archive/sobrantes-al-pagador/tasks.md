# Tareas: Céntimos sobrantes al pagador

- [x] 1. Cambiar `repartirIgual` en `src/dominio/gasto.ts` para recibir el pagador y dar el primer céntimo sobrante a su parte si participa, y el resto por orden alfabético entre los demás; actualizar su comentario (R1, R2, R3, R4)
- [x] 2. Pasar `gasto.pagador` a `repartirIgual` en `src/ordenes/gasto-anotar.ts` (R1, R2, R3)
- [x] 3. Actualizar y ampliar los tests de `repartirIgual` en `tests/gasto.test.ts`: escenarios de 0,01 €, 10,03 €, pagador que no participa, división exacta y la propiedad de suma y diferencia máxima con pagador participante o no (R1, R2, R3, R4)
- [x] 4. Actualizar los escenarios 1 y 2 de `tests/gasto-anotar.test.ts` con las partes nuevas y añadir el escenario de pagador que no participa con 10,00 € entre Ana, Bea y Carlos, a través de `ejecutar` (R1, R2, R3)
- [x] 5. Añadir un test que lea un fichero de grupo con el formato anterior y compruebe las partes de su gasto con la regla nueva (R5)
- [x] 6. Reescribir la regla 4 de `docs/domain-model.md` con la regla nueva y su ejemplo (R6)
- [x] 7. Ejecutar `pnpm typecheck` y `pnpm test` (R1, R2, R3, R4, R5)
