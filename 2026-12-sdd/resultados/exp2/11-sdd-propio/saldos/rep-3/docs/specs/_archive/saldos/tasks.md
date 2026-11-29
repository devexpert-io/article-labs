# Tareas: Ver los saldos de un grupo

- [x] 1. Añadir `formatearSaldo` a `src/dominio/dinero.ts` con tests en `tests/saldo.test.ts` para positivo, negativo y cero (R2)
- [x] 2. Crear `src/dominio/saldo.ts` con `calcularSaldos` (saldo por miembro con gastos, sin pagos) y tests de los escenarios de la cena y el taxi, y de que los saldos suman cero (R1)
- [x] 3. Ordenar el resultado de `calcularSaldos` de mayor a menor y por `compararNombres` en empate, con tests del escenario "Viaje" y de un grupo sin gastos (R3, R4)
- [x] 4. Crear `src/ordenes/saldos.ts` con `USO_SALDOS` y la orden: lectura de argumentos, lectura del grupo, errores y salida línea a línea (R1, R2, R5, R6, R7, R8)
- [x] 5. Añadir la fila de `saldos` a la tabla `ORDENES` de `src/cli.ts` (R1, R9)
- [x] 6. Añadir `tests/saldos.test.ts` con los escenarios de R1–R5 a través de `ejecutar` (R1, R2, R3, R4, R5)
- [x] 7. Añadir a `tests/saldos.test.ts` los escenarios de error de R6 y R7 (R6, R7)
- [x] 8. Añadir a `tests/saldos.test.ts` el escenario de solo lectura de R8 y el escenario de la ayuda de R9 (R8, R9)
- [x] 9. Ejecutar `pnpm typecheck` y `pnpm test` y probar a mano `pnpm cuentas saldos "Piso Lavapiés"` con una carpeta temporal en `CUENTAS_DIR` (R1, R9)
