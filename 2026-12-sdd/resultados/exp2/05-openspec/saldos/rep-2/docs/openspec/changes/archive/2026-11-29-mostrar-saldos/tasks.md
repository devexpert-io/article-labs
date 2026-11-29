# Tasks

## 1. Dominio: cálculo y formato del saldo

- [x] 1.1 Añadir `formatearSaldo` a `src/dominio/dinero.ts` (`+` si es positivo, sin signo en cero, `-` si es negativo) y probarlo en `tests/dinero.test.ts` con 666, -1333, 0 y -5 céntimos; verificar con `pnpm test`
- [x] 1.2 Crear `src/dominio/saldo.ts` con `calcularSaldos(grupo)` usando `repartirIgual`, que devuelva los saldos de mayor a menor y los empates ordenados con `compararNombres` (regla 13); comentario que remita a las reglas 8 y 13 y diga que los pagos se sumarán aquí
- [x] 1.3 Crear `tests/saldo.test.ts` con los escenarios de "Cálculo del saldo de cada miembro" (cena de Ana, céntimo sobrante con Carlos pagando, varios gastos, pagador que no participa, único participante el pagador, grupo sin gastos), uno de suma cero con varios importes que dejan sobrantes y los de orden: de mayor a menor con miembros creados como Carlos, Ana, Bea, y empates con Dani, carlos, Bea, Ángel (salen Ángel, Bea, carlos); verificar con `pnpm test`
- [x] 1.4 Actualizar la línea de `src/dominio/` en `ARCHITECTURE.md` para incluir `saldo.ts (saldos de los miembros)`; verificar leyendo el diagrama de capas

## 2. Lectura del grupo compartida entre órdenes

- [x] 2.1 Extraer de `src/ordenes/gasto-anotar.ts` a `src/ordenes/grupo-guardado.ts` la función `cargarGrupo(carpeta, nombre)` con los tres mensajes actuales (no se puede leer por error del sistema, no existe, ilegible) y hacer que `gasto anotar` la use; verificar que `tests/gasto-anotar.test.ts` pasa sin cambios y `pnpm typecheck` no da errores

## 3. Orden `saldos`

- [x] 3.1 Crear `src/ordenes/saldos.ts` con `USO_SALDOS = 'saldos "<grupo>"'`: `leerArgumentos(args, [])`, un único posicional (mensajes "Falta el nombre del grupo." y "Sobra el argumento ... entre comillas." con línea de uso), `cargarGrupo`, `calcularSaldos` y una línea `Nombre saldo` por miembro unidas con `\n`
- [x] 3.2 Añadir la fila `["saldos"]` con descripción "muestra el saldo de cada miembro del grupo" a `ORDENES` en `src/cli.ts`; añadir a `tests/cli.test.ts` que la ayuda contiene `saldos "<grupo>"`; verificar con `pnpm test`
- [x] 3.3 Crear `tests/saldos.test.ts` que pruebe a través de `ejecutar` con `CUENTAS_DIR` temporal: salida exacta `Ana +6,66 €\nBea -3,33 €\nCarlos -3,33 €` y código 0; salida exacta `Bea +20,00 €\nCarlos -7,00 €\nAna -13,00 €` en un grupo creado como Carlos, Ana, Bea; empates `Dani +7,50 €\nÁngel -2,50 €\nBea -2,50 €\ncarlos -2,50 €`; grupo sin gastos creado como Carlos, Ana, Bea con `Ana 0,00 €\nBea 0,00 €\nCarlos 0,00 €`; nombre escrito `piso lavapies`; el fichero no cambia; verificar con `pnpm test`
- [x] 3.4 Añadir a `tests/saldos.test.ts` los errores: sin grupo, argumento de más, `--moneda USD`, grupo inexistente (sin crear la carpeta de datos) y fichero ilegible (JSON roto y pagador que no es miembro), todos con código 1 y el fichero intacto; verificar con `pnpm test`

## 4. Verificación integrada

- [x] 4.1 Ejecutar `pnpm typecheck` y `pnpm test` sin errores
- [x] 4.2 Probar a mano con `CUENTAS_DIR` en una carpeta temporal: `pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos`, `pnpm cuentas gasto anotar "Piso Lavapiés" "Cena" --importe 10 --pagador Ana`, `pnpm cuentas saldos "Piso Lavapiés"` y `pnpm cuentas ayuda`; comprobar que la salida coincide con la spec y que no se ha tocado `.cuentas/` del repo

## Workflow follow-up

- Archivar el cambio cuando se haya revisado la implementación.
