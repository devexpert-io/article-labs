# Tareas: Consultar saldos

- [x] 1. Añadir `formatearSaldo` a `src/dominio/dinero.ts` y sus tests en `tests/dinero.test.ts`: `+666 → "+6,66 €"`, `-333 → "-3,33 €"`, `0 → "0,00 €"` (R2)
- [x] 2. Crear `src/dominio/saldo.ts` con `Saldo` y `calcularSaldos`: suma de lo pagado menos las partes de `repartirIgual`, un saldo por miembro (R1, R4, R5)
- [x] 3. Ordenar en `calcularSaldos` por saldo descendente y, si hay empate, con `compararNombres` (R3, R4)
- [x] 4. Tests de dominio en `tests/saldo.test.ts`: escenario de R5 (saldos concretos y suma cero), grupo sin gastos con todos a cero y orden alfabético, empates con mayúsculas y tildes de R3 (R3, R4, R5)
- [x] 5. Crear `src/ordenes/saldos.ts` con `USO_SALDOS` y la orden: argumentos, lectura del grupo, cabecera y líneas alineadas según D2, y mensajes de error según D5 (R1, R2, R3, R4, R6, R7, R8, R9, R10)
- [x] 6. Añadir la fila `saldos` a la tabla `ORDENES` de `src/cli.ts` (R11)
- [x] 7. Tests de la orden en `tests/saldos.test.ts` a través de `ejecutar`, con los escenarios de R1, R2, R3, R4 y R6 y la salida exacta (R1, R2, R3, R4, R6)
- [x] 8. Tests de errores en `tests/saldos.test.ts`: escenarios de R7 (sin grupo, argumento de más, opción desconocida), R8 (grupo que no existe) y R9 (fichero ilegible) (R7, R8, R9)
- [x] 9. Test en `tests/saldos.test.ts` de que consultar no cambia los datos: mismo contenido del fichero y mismos ficheros en la carpeta (R10)
- [x] 10. Test en `tests/cli.test.ts` de que la ayuda incluye `saldos "<grupo>"` con su descripción (R11)
- [x] 11. Ejecutar `pnpm typecheck` y `pnpm test`, y probar a mano `pnpm cuentas saldos` con `CUENTAS_DIR` en una carpeta temporal (R1–R11)
