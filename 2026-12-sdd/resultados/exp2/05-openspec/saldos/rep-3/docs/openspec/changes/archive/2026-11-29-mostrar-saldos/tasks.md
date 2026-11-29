# Tasks

## 1. Dominio: formato y cálculo de saldos

- [x] 1.1 Añadir `formatearSaldo(centimos)` a `src/dominio/dinero.ts` (`+` si es positivo, `formatearImporte` si es negativo o cero) y probarlo en `tests/dinero.test.ts` con 666 → `+6,66 €`, -333 → `-3,33 €`, 0 → `0,00 €` y 5 → `+0,05 €`; verificar con `pnpm test`
- [x] 1.2 Crear `src/dominio/saldo.ts` con `calcularSaldos(grupo: GrupoConGastos)`, que devuelve `{ miembro, centimos }[]` usando `repartirIgual` y ordenada de mayor a menor saldo, con los empates por `compararNombres` (regla 13), sin importar Node ni otras capas
- [x] 1.3 Crear `tests/saldo.test.ts` con los escenarios del requisito "Cálculo del saldo de cada miembro" (cena, taxi, pagador que no participa, único participante, varios gastos, sin gastos) y del requisito "suman cero" (10,02 € entre Ángel, Bea, carlos y Dani), comprobando además que la suma es 0 en todos, y casos de orden: de mayor a menor saldo, empate resuelto alfabéticamente aunque el grupo se creara en otro orden, empate sin distinguir mayúsculas ni tildes (Ángel antes que Bea) y todos a cero por orden alfabético; verificar con `pnpm test`

## 2. Orden `saldos`

- [x] 2.1 Crear `src/ordenes/saldos.ts` con `USO_SALDOS = 'saldos "<grupo>"'` y la función `saldos`: `leerArgumentos(args, [])`, un único posicional, lectura con `leerGrupo` y los mismos mensajes que `gasto anotar`, y salida `Nombre: saldo` por línea unida con `\n`
- [x] 2.2 Añadir la fila `["saldos"]` a la tabla `ORDENES` de `src/cli.ts` con la descripción "muestra el saldo de cada miembro de un grupo"; verificar con `pnpm typecheck`
- [x] 2.3 Crear `tests/saldos.test.ts` (a través de `ejecutar`, con `CUENTAS_DIR` en una carpeta temporal) con los escenarios de "Orden saldos", "Orden de las líneas de saldos" y "Errores de la orden saldos": salida exacta con la cena, salida exacta con el taxi (`Bea`, `Ana`, `Carlos`), salida exacta del viaje a Oporto (`Dani`, `carlos`, `Ángel`, `Bea`), grupo sin gastos, nombre escrito de otra forma, fichero sin cambios tras la orden, falta el grupo, sobra un argumento, opción desconocida, grupo que no existe y fichero no JSON; verificar con `pnpm test`
- [x] 2.4 Añadir a `tests/cli.test.ts` que la ayuda incluye `saldos "<grupo>"` y su descripción; verificar con `pnpm test`
- [x] 2.5 Actualizar `ARCHITECTURE.md` para que la lista de `src/dominio/` incluya `saldo.ts` (cálculo de saldos); verificar leyendo la sección "Capas"

## 3. Verificación de conjunto

- [x] 3.1 Ejecutar `pnpm typecheck` y `pnpm test` y comprobar que pasan sin errores
- [x] 3.2 Probar a mano con `CUENTAS_DIR` en una carpeta temporal: `pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos`, `pnpm cuentas gasto anotar "Piso Lavapiés" Taxi --importe 20,00 --pagador Bea --participantes Bea,Carlos`, `pnpm cuentas saldos "Piso Lavapiés"` y comprobar que muestra, en este orden, `Bea: +10,00 €`, `Ana: 0,00 €` y `Carlos: -10,00 €`; y que `pnpm cuentas ayuda` lista la orden

## Workflow follow-up

- Archivar el cambio con `openspec archive mostrar-saldos` cuando se haya revisado la implementación.
