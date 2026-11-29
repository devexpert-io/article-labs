# Tareas: Saldos de un grupo

- [x] 1. Añadir `formatearSaldo` a `src/dominio/dinero.ts` (D3) (R2)
- [x] 2. Añadir a `tests/dinero.test.ts` los casos de `formatearSaldo`: `666 → "+6,66 €"`, `-333 → "-3,33 €"`, `0 → "0,00 €"` y `2000 → "+20,00 €"` (R2)
- [x] 3. Crear `src/dominio/saldo.ts` con `calcularSaldos`, que calcula lo pagado menos las partes de cada miembro (D1) (R1, R4)
- [x] 4. Ordenar el resultado de `calcularSaldos` de mayor a menor céntimos y, si empatan, con `compararNombres` (D4) (R3)
- [x] 5. Crear `tests/saldo.test.ts` con los escenarios de dominio: cena de 10,00 € entre Ana, Bea y Carlos, los dos gastos de R1, el grupo "Viaje a Oporto" con y sin gastos, y la suma cero de R4 (R1, R3, R4)
- [x] 6. Crear `src/ordenes/saldos.ts` con `USO_SALDOS` y la orden `saldos`: lectura de argumentos, lectura del grupo, errores y salida (D2, D5) (R1, R2, R5, R6, R7, R8)
- [x] 7. Registrar la orden en la tabla `ORDENES` de `src/cli.ts` (R9)
- [x] 8. Crear `tests/saldos.test.ts`, que pruebe a través de `ejecutar` con una carpeta temporal en `CUENTAS_DIR` los escenarios de R1, R2, R3 y R5 (R1, R2, R3, R5)
- [x] 9. Añadir a `tests/saldos.test.ts` los escenarios de error de R6 y R7 (R6, R7)
- [x] 10. Añadir a `tests/saldos.test.ts` la comprobación de que el fichero y la carpeta de datos no cambian (R8) y el escenario de la ayuda (R9) (R8, R9)
- [x] 11. Ejecutar `pnpm typecheck` y `pnpm test` y comprobar a mano `pnpm cuentas saldos "<grupo>"` con `CUENTAS_DIR` apuntando a una carpeta temporal (R1–R9)
