# Tasks

## 1. Saldos (dominio)

- [x] 1.1 Crear `src/dominio/saldo.ts` con `Saldo` y `calcularSaldos(grupo)` (regla 8, partes con `repartirIgual`), sin importar Node ni otras capas; verificar con `pnpm typecheck`
- [x] 1.2 Añadir `tests/saldo.test.ts` con los escenarios de la spec (cena entre tres, pagador que no participa, gasto del pagador consigo mismo, grupo sin gastos) y una comprobación de que los saldos suman cero (regla 9); verificar con `pnpm test`

## 2. Liquidación (dominio)

- [x] 2.1 Crear `src/dominio/liquidacion.ts` con `PagoPropuesto`, `MAXIMO_CON_SALDO = 20` y `liquidar(saldos)`: partición máxima en subconjuntos de suma cero por bitmask, reparto de mayor a mayor dentro de cada subconjunto, pagos ordenados de mayor a menor importe y, con el mismo importe, por deudor (y después acreedor) con `compararNombres` (design.md, decisión 2); verificar con `pnpm typecheck`
- [x] 2.2 Añadir `tests/liquidacion.test.ts` con saldos hechos a mano: lista vacía si todo es cero, Ana/Bea/Carlos/Dani/Eva da 3 pagos (no 4), orden de mayor a menor importe, desempate alfabético de quien paga sin tildes ni mayúsculas, todos los importes mayores que cero, aplicar los pagos deja todo a cero, mismo resultado en dos llamadas, 20 con saldo funciona y 21 devuelve el error del límite; verificar con `pnpm test`
- [x] 2.3 Añadir a `tests/liquidacion.test.ts` una comprobación de mínimo contra fuerza bruta en casos pequeños generados (hasta 6 saldos), comparando el número de pagos con `n − k` calculado por enumeración de particiones; verificar con `pnpm test`

## 3. Orden liquidar (CLI)

- [x] 3.1 Crear `src/ordenes/liquidar.ts` con `USO_LIQUIDAR` y la función `liquidar` del tipo `Orden`: lectura de argumentos sin opciones, mensajes de falta/sobra de argumento, grupo inexistente o ilegible iguales a los de `gasto anotar`, mensaje exacto `Las cuentas están a cero.` con código 0, una línea por pago con `formatearImporte`, y sin llamar a `guardarGrupo`; si se extrae un helper común de lectura del grupo, verificar que `tests/gasto-anotar.test.ts` sigue pasando
- [x] 3.2 Añadir la fila `["liquidar"]` a `ORDENES` en `src/cli.ts` con su uso y la descripción "propone los pagos que dejan las cuentas a cero"; ampliar `tests/cli.test.ts` para que la ayuda incluya `liquidar "<grupo>"`; verificar con `pnpm test`
- [x] 3.3 Añadir `tests/liquidar.test.ts` que pruebe a través de `ejecutar` con `CUENTAS_DIR` temporal todos los escenarios de `specs/liquidacion/spec.md`: formato exacto de las líneas, orden de mayor a menor importe y desempate por quien paga, nombre del grupo escrito de otra forma, falta/sobra de argumento, opción desconocida, grupo inexistente, fichero roto, cuentas a cero (sin gastos y con gastos que se compensan), caso que tumba al voraz, determinismo, fichero byte a byte igual y misma lista de ficheros tras liquidar, límite de 20 y 21; verificar con `pnpm test`

## 4. Documentación y verificación final

- [x] 4.1 Actualizar `ARCHITECTURE.md` (lista de `src/dominio/` con `saldo.ts` y `liquidacion.ts`); verificar que los nombres coinciden con los ficheros creados
- [x] 4.2 Ejecutar `pnpm typecheck` y `pnpm test` en verde, y probar a mano con `CUENTAS_DIR` en una carpeta temporal: `pnpm cuentas grupo crear`, `pnpm cuentas gasto anotar` y `pnpm cuentas liquidar` muestran `Bea paga 3,33 € a Ana` en el escenario de la cena

## Workflow follow-up

- Archivar el cambio (`openspec archive liquidar`) cuando la implementación esté revisada.
