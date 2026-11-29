# Tareas: Liquidar las cuentas de un grupo

- [x] 1. Crear `src/dominio/saldo.ts` con `Saldo` y `calcularSaldos` (D1) (R1)
- [x] 2. Añadir `tests/saldo.test.ts` con los escenarios de R1 y una comprobación de que los saldos suman cero con céntimos sobrantes (R1)
- [x] 3. Crear `src/dominio/liquidacion.ts` con `PagoPropuesto`, `Liquidacion`, `MAXIMO_DE_MIEMBROS_CON_SALDO` y `liquidar`: el mínimo exacto (D2), la reconstrucción determinista (D3), los pagos dentro de cada subgrupo (D4), el orden de salida (D5) y el límite (D7) (R3, R4, R5, R9)
- [x] 4. Añadir `tests/liquidacion.test.ts`: el caso +60/+40/-40/-30/-30 con 3 pagos, aplicar los pagos deja los saldos a cero en varios casos, el orden por importe y nombre, el desempate de Ana/Bea/Carlos/Dani a 0,01 €, saldos todos cero dan lista vacía, y 21 miembros con saldo dan error (R3, R4, R5, R9)
- [x] 5. Crear `src/ordenes/liquidar.ts` con `USO_LIQUIDAR` y la orden: lectura de argumentos y del grupo, errores (D8), salida (D6), sin escribir nada (D9) y el mensaje del límite (D7) (R2, R6, R7, R8, R9)
- [x] 6. Registrar la orden en la tabla `ORDENES` de `src/cli.ts` (R2, R10)
- [x] 7. Añadir `tests/liquidar.test.ts` con los escenarios de R2, R3, R4, R5, R6, R7, R8 y R9 a través de `ejecutar`, con una carpeta temporal en `CUENTAS_DIR` (R2, R3, R4, R5, R6, R7, R8, R9)
- [x] 8. Añadir a `tests/cli.test.ts` el escenario de R10 sobre la ayuda (R10)
- [x] 9. Añadir `saldo.ts` y `liquidacion.ts` a la lista de `src/dominio/` en `ARCHITECTURE.md` (R1, R3)
- [x] 10. Ejecutar `pnpm typecheck` y `pnpm test`, y probar a mano `pnpm cuentas liquidar` con una carpeta temporal en `CUENTAS_DIR` (R2, R6)
