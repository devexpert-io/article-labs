# Tasks

## 1. Saldos

- [x] 1.1 Crear `src/dominio/saldo.ts` con `Saldo` y `calcularSaldos(grupo)` a partir de `repartirIgual` (design §1). Verificar con `tests/saldo.test.ts`: cena de 10,00 € de Ana entre tres (+6,66 / -3,33 / -3,33), taxi de Bea solo entre Bea y Carlos (Ana a 0), grupo sin gastos (todo a cero) y que los saldos suman cero con varios gastos y céntimos sobrantes

## 2. Liquidación en el dominio

- [x] 2.1 Crear `src/dominio/liquidacion.ts` con `PagoPropuesto`, `ResultadoDeLiquidacion` y `liquidar(saldos)`: DP de particiones de suma cero, reconstrucción determinista, emparejamiento voraz dentro de cada subconjunto y orden final de mayor a menor importe, con empates por quien paga y luego por quien recibe (design §2–§4). Verificar con `tests/liquidacion.test.ts`: escenario de dos deudores y un acreedor, escenario Ana +4 / Bea +3 / Carlos -3 / Dani -2 / Elena -2 con exactamente 3 pagos, saldos a cero → lista vacía, y los tres escenarios de orden de la spec (de mayor a menor importe; empate por quien paga con Ángel / bea; empate por quien recibe)
- [x] 2.2 Añadir a `tests/liquidacion.test.ts` una prueba de propiedades con saldos generados con semilla fija (hasta 8 miembros): aplicar los pagos deja todo a cero, todos los importes son > 0 y van de saldo negativo a positivo, el número de pagos coincide con un cálculo por fuerza bruta en el propio test, y dos llamadas dan el mismo resultado. Verificar con `pnpm test`
- [x] 2.3 Devolver error si los saldos no suman cero y si hay más de 20 miembros con saldo no nulo (los de saldo cero no cuentan). Verificar con tests: 21 miembros con saldo → error; 20 con saldo más varios a cero → calcula en menos de un segundo

## 3. Orden `liquidar`

- [x] 3.1 Extraer la lectura del grupo de `src/ordenes/gasto-anotar.ts` a `abrirGrupo` en `src/ordenes/grupo-leido.ts` y usarla en `gasto anotar` (design §5). Verificar que `tests/gasto-anotar.test.ts` pasa sin tocarlo
- [x] 3.2 Crear `src/ordenes/liquidar.ts` con `USO_LIQUIDAR` y `liquidarGrupo` (lee el grupo, calcula saldos y liquidación, formatea las líneas o exactamente `Las cuentas están a cero.` con código 0, no guarda) y añadir su fila en `src/cli.ts`. Verificar con `tests/liquidar.test.ts` a través de `ejecutar` y `CUENTAS_DIR` temporal: liquidar una cena, céntimo sobrante (Ana paga 3,34 € a Carlos), nombre del grupo escrito de otra forma, cuentas ya a cero (salida exacta `Las cuentas están a cero.` y código 0), el fichero del grupo no cambia, y los errores de la spec (falta el grupo, sobra un argumento, opción desconocida, no existe, no es JSON válido)
- [x] 3.3 Añadir a `tests/cli.test.ts` que la ayuda incluye `liquidar "<grupo>"`. Verificar con `pnpm test`

## 4. Documentación y verificación final

- [x] 4.1 Actualizar `ARCHITECTURE.md` (módulos `saldo.ts` y `liquidacion.ts` en `src/dominio/` y `grupo-leido.ts` en `src/ordenes/`) y, si el README lista órdenes, añadir `liquidar`. Verificar que los nombres de fichero citados existen
- [x] 4.2 Ejecutar `pnpm typecheck` y `pnpm test` sin errores, y probar a mano con `CUENTAS_DIR` en una carpeta temporal: `grupo crear`, dos `gasto anotar` y `liquidar`, comprobando que la salida sigue el formato `Bea paga 3,33 € a Ana`

## Workflow follow-up

- Archivar la change cuando esté revisada.
