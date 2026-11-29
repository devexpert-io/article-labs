# Tareas: Céntimos sobrantes al pagador

- [x] 1. Cambiar `repartirIgual` en `src/dominio/gasto.ts` para que reciba el pagador y aplique la regla nueva (D1–D4), y actualizar su comentario (R1, R2, R3, R4)
- [x] 2. Pasar `gasto.pagador` a `repartirIgual` en `src/ordenes/gasto-anotar.ts` (R1, R2, R3)
- [x] 3. Actualizar y ampliar los tests de `repartirIgual` en `tests/gasto.test.ts`: pagador participante con 1 y con varios sobrantes, pagador que no participa, un solo participante y la propiedad de suma y diferencia máxima de un céntimo con cualquier pagador (R1, R2, R3, R4)
- [x] 4. Actualizar los escenarios 1 y 2 de `tests/gasto-anotar.test.ts` y añadir el escenario del pagador que no participa, a través de `ejecutar` (R1, R2, R3)
- [x] 5. Añadir un test que escriba en una carpeta temporal de `CUENTAS_DIR` un `piso-lavapies.json` con el gasto de R5, lo lea con `leerGrupo`, calcule sus partes con `repartirIgual` y compruebe que salen con la regla nueva y que el contenido del fichero no cambia (R5)
- [x] 6. Reescribir la regla 4 de `docs/domain-model.md` con la regla nueva y el ejemplo de la cena pagada por Carlos (R6)
- [x] 7. Ejecutar `pnpm typecheck` y `pnpm test` (R1, R2, R3, R4, R5)
