# Tareas: Céntimos sobrantes al pagador

- [x] 1. Cambiar `repartirIgual` en `src/dominio/gasto.ts` a la firma y el algoritmo de D2–D5, y actualizar su comentario (R1, R2, R3, R4)
- [x] 2. Pasar `gasto.pagador` a `repartirIgual` en `src/ordenes/gasto-anotar.ts` (R1, R2, R3)
- [x] 3. Actualizar los tests de `repartirIgual` en `tests/gasto.test.ts` y añadir los escenarios de R1, R2 y R3: 10,00 € y 1 céntimo que paga Carlos, 10,03 € que paga Bea y 10,01 € que paga Ana sin participar (R1, R2, R3)
- [x] 4. Ampliar el test de suma de `tests/gasto.test.ts` para probar cada participante como pagador y un pagador que no participa (R4)
- [x] 5. Añadir en `tests/gasto.test.ts` el test de un gasto con los campos tal como se guardan, pagado por Carlos, que da Ana 3,33 €, Bea 3,33 € y Carlos 3,34 € (R5)
- [x] 6. Actualizar los escenarios 1 y 2 de `tests/gasto-anotar.test.ts` con las salidas de R1 y R2 y añadir el taxi de 10,00 € de R3, a través de `ejecutar` (R1, R2, R3)
- [x] 7. Añadir en `tests/gasto-anotar.test.ts` un test que escribe un fichero de grupo antiguo con la cena que paga Carlos, anota un gasto nuevo y comprueba que el gasto antiguo sigue igual en el fichero (R5)
- [x] 8. Actualizar la regla 4 de `docs/domain-model.md` y revisar el escenario "Cena de 10,00 €" según D6 (R6)
- [x] 9. Ejecutar `pnpm typecheck` y `pnpm test` y comprobar que pasan (R1, R2, R3, R4, R5)
