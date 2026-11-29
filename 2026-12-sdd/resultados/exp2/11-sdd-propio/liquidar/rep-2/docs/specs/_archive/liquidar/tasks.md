# Tareas: Liquidar las cuentas de un grupo

- [x] 1. Crear `src/dominio/saldo.ts` con `Saldo` y `calcularSaldos` (D1) (R1)
- [x] 2. Añadir `tests/saldo.test.ts` con los escenarios de R1 y la comprobación de que los saldos suman cero (R1)
- [x] 3. Crear `src/dominio/liquidacion.ts` con `PagoPropuesto`, `Liquidacion`, `MAXIMO_DE_MIEMBROS_CON_SALDO` y `liquidar`: filtro y límite (D2), programación dinámica (D3), reconstrucción (D4), emparejamiento (D5) y orden (D6) (R2, R3, R4, R7)
- [x] 4. Añadir `tests/liquidacion.test.ts`: caso de la "Fiesta" con 3 pagos, propiedad de que los pagos dejan los saldos a cero y son n − k, orden por importe y por quien paga, saldos todos a cero → lista vacía, 21 saldos distintos de cero → error y 21 miembros con solo 2 saldos distintos de cero → un pago (R2, R3, R4, R7)
- [x] 5. Crear `src/ordenes/liquidar.ts` con `USO_LIQUIDAR` y la orden `liquidar`: argumentos, lectura del grupo, salida (D7), errores (D8) y sin escrituras (D9) (R2, R4, R5, R6, R7)
- [x] 6. Añadir la fila de `liquidar` a la tabla `ORDENES` de `src/cli.ts` (R8)
- [x] 7. Añadir `tests/liquidar.test.ts` con los escenarios de R2, R3, R4, R5, R6, R7 y R8 a través de `ejecutar` y con `CUENTAS_DIR` temporal (R2, R3, R4, R5, R6, R7, R8)
- [x] 8. Añadir `saldo.ts` y `liquidacion.ts` a la lista de ficheros de `src/dominio/` en `ARCHITECTURE.md` (R1, R2)
- [x] 9. Ejecutar `pnpm typecheck` y `pnpm test`, y probar a mano `pnpm cuentas ayuda` y `pnpm cuentas liquidar` con una carpeta temporal en `CUENTAS_DIR` (R2, R8)
