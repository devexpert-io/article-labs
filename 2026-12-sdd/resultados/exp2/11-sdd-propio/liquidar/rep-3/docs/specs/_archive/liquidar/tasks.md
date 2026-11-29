# Tareas: Liquidar las cuentas de un grupo

- [x] 1. Crear `src/dominio/saldo.ts` con el tipo `Saldo` y `calcularSaldos` (D1) (R1)
- [x] 2. Añadir `tests/saldo.test.ts` con los escenarios de R1 y la comprobación de que los saldos suman cero (R1)
- [x] 3. Crear `src/dominio/liquidacion.ts` con `PagoPropuesto`, `Liquidacion`, `MAXIMO_DE_MIEMBROS_CON_SALDO` y `liquidar`: programación dinámica sobre subconjuntos, reconstrucción determinista, pagos dentro de cada subgrupo, orden de salida y error por límite (D2–D5, D7) (R2, R3, R8)
- [x] 4. Añadir `tests/liquidacion.test.ts` con estos casos (R2, R3, R8):
  - El caso de cinco miembros que da exactamente 3 pagos propuestos.
  - El caso de 10,00 € entre tres.
  - Que al aplicar los pagos propuestos todos los saldos quedan a cero y una liquidación nueva sale vacía.
  - Los saldos todos a cero, que dan una lista vacía.
  - El orden por importe, después por quien paga y después por quien recibe.
  - 17 saldos distintos de cero, que dan el error, y 16 sí.
  - Que los saldos cero no cuentan para el límite.
- [x] 5. Crear `src/ordenes/liquidar.ts` con `USO_LIQUIDAR` y la orden: lectura de argumentos, lectura del grupo, mensajes de error, líneas de salida y `Las cuentas están a cero.` (D6, D8) (R3, R4, R5, R6, R7, R8)
- [x] 6. Añadir la fila de `liquidar` a la tabla `ORDENES` de `src/cli.ts` (R3, R9)
- [x] 7. Añadir `tests/liquidar.test.ts`, a través de `ejecutar` y con una carpeta temporal en `CUENTAS_DIR`, con los escenarios de R3, R4, R5, R6, R7 y R8 (R3, R4, R5, R6, R7, R8)
- [x] 8. Añadir a `tests/cli.test.ts` la comprobación de que la ayuda muestra `liquidar "<grupo>"` y su descripción (R9)
- [x] 9. Ejecutar `pnpm typecheck` y `pnpm test`, y probar a mano `pnpm cuentas liquidar` con `CUENTAS_DIR` en una carpeta temporal (R3, R4)
