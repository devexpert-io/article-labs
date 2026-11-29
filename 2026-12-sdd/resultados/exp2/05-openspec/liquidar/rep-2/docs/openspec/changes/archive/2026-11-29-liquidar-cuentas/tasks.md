# Tasks

## 1. Saldos (regla 8 y 9)

- [x] 1.1 Crear `src/dominio/saldo.ts` con `calcularSaldos(grupo)` (una entrada por miembro, en céntimos, partes con `repartirIgual`) y verificar con `pnpm typecheck`
- [x] 1.2 Añadir `tests/saldo.test.ts` con los escenarios de "Saldo de cada miembro" (cena entre tres, miembro que no participa, grupo sin gastos, gasto de un solo participante que es el pagador) y la suma cero, y verificar que `pnpm test` pasa

## 2. Liquidación (regla 10)

- [x] 2.1 Crear `src/dominio/liquidacion.ts` con `PagoPropuesto` y `calcularLiquidacion(saldos)` según la decisión 2 de `design.md` (subconjuntos que suman cero por máscaras, emparejamiento dentro de cada subgrupo, orden de mayor a menor importe y, a igualdad, por quien paga y luego por quien recibe con `compararNombres`) y verificar con `pnpm typecheck`
- [x] 2.2 Añadir `tests/liquidacion.test.ts` con los escenarios de "Liquidación con el menor número de pagos" y "Orden estable de la liquidación": dos deudores y un acreedor; −6/−5/+2/+4/+5 da exactamente 3 pagos en el orden Bea→Eva 5,00 €, Ana→Diego 4,00 €, Ana→Carlos 2,00 €; saldos a cero dan lista vacía; de mayor a menor importe; con el mismo importe, Bea antes que Carlos y "Ángel" antes que "Bea"; mismo resultado con los miembros en otro orden; y una prueba con varios conjuntos de saldos que comprueba que aplicar los pagos deja todo a cero, que cada importe es > 0, que nadie se paga a sí mismo y que el número de pagos coincide con un cálculo de fuerza bruta en grupos pequeños. Verificar que `pnpm test` pasa
- [x] 2.3 Actualizar la línea de capas de `ARCHITECTURE.md` para listar `saldo.ts` y `liquidacion.ts` en `src/dominio/`, y verificar que el texto coincide con los ficheros existentes

## 3. Orden `liquidar`

- [x] 3.1 Crear `src/ordenes/liquidar.ts` con `USO_LIQUIDAR` y `liquidar(args, contexto)` según la decisión 3 de `design.md` (una línea `X paga N € a Y` por pago, salida exacta `Las cuentas están a cero.` con código 0 si no hay pagos, errores de uso y de lectura con código 1, sin escribir nada) y verificar con `pnpm typecheck`
- [x] 3.2 Añadir la fila `["liquidar"]` a la tabla de órdenes de `src/cli.ts` y verificar que `CUENTAS_DIR=$(mktemp -d) pnpm cuentas ayuda` muestra `liquidar "<grupo>"`
- [x] 3.3 Añadir `tests/liquidar.test.ts` (a través de `ejecutar`, con carpeta temporal en `CUENTAS_DIR`) con los escenarios de "Orden liquidar", "Cuentas ya a cero" (salida exactamente `Las cuentas están a cero.`), "Liquidar no cambia los datos" (fichero idéntico byte a byte y salida igual en dos ejecuciones) y "Errores de la orden liquidar"; incluir el caso −6/−5/+2/+4/+5 construido con gastos de un solo participante. Verificar que `pnpm test` pasa

## 4. Verificación de conjunto

- [x] 4.1 Ejecutar `pnpm typecheck` y `pnpm test` sin errores
- [x] 4.2 Probar a mano con `CUENTAS_DIR` en una carpeta temporal: crear "Piso Lavapiés" con Ana, Bea y Carlos, anotar la cena de 10,00 € que paga Ana, ejecutar `pnpm cuentas liquidar "Piso Lavapiés"` y comprobar que muestra `Bea paga 3,33 € a Ana` y `Carlos paga 3,33 € a Ana`

## Workflow follow-up

- Archivar el cambio con `openspec archive liquidar-cuentas` cuando se haya revisado.
