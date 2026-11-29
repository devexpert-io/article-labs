# Tasks

## 1. Cálculo de saldos en el dominio

- [x] 1.1 Crear `src/dominio/saldo.ts` con `calcularSaldos(grupo: GrupoConGastos)` que devuelve `{ miembro, centimos }[]` de mayor a menor saldo y, a igual saldo, por `compararNombres` (regla 13), usando `repartirIgual`; verificar con `pnpm typecheck`
- [x] 1.2 Añadir `tests/saldo.test.ts` con los escenarios de la spec (cena entre todos, miembro que no participa, pagador que no participa, un solo participante que es el pagador, varios gastos, grupo sin gastos, 10,02 € entre cuatro) y que la suma es 0 en cada caso, más el orden: de mayor a menor saldo, empates por orden alfabético sin mayúsculas ni tildes e independiente del orden de creación; verificar con `pnpm test`
- [x] 1.3 Añadir `formatearSaldo(centimos)` en `src/dominio/dinero.ts` (`+6,66 €`, `-3,33 €`, `0,00 €`) sin cambiar `formatearImporte`, con sus casos en `tests/dinero.test.ts`; verificar con `pnpm test`

## 2. Lectura compartida del grupo para las órdenes

- [x] 2.1 Extraer de `src/ordenes/gasto-anotar.ts` la lectura del grupo con sus mensajes (`No existe un grupo…`, `… no se puede leer: …`) a un módulo de `src/ordenes/` y hacer que `gasto anotar` lo use; verificar que `tests/gasto-anotar.test.ts` pasa sin cambios con `pnpm test`

## 3. Orden `saldos`

- [x] 3.1 Crear `src/ordenes/saldos.ts` con `USO_SALDOS = 'saldos "<grupo>"'` y la función `saldos` (sin opciones en `leerArgumentos`, un posicional, salida `Nombre: saldo` por línea unida con `\n`); verificar con `pnpm typecheck`
- [x] 3.2 Añadir la fila `["saldos"]` a `ORDENES` en `src/cli.ts` con la descripción "muestra el saldo de cada miembro del grupo", y en `tests/cli.test.ts` comprobar que la ayuda incluye `saldos "<grupo>"`; verificar con `pnpm test`
- [x] 3.3 Añadir `tests/saldos.test.ts` que, a través de `ejecutar` y con `CUENTAS_DIR` temporal, cubre los escenarios de la orden: salida exacta con gastos, ceros sin signo, de mayor a menor saldo, empate de saldo por orden alfabético sin mayúsculas ni tildes (`Ángel` antes que `Bea`, ambos con -2,51 €), todos a cero en orden alfabético, nombre del grupo sin mayúsculas ni tildes, el fichero no cambia, falta el grupo, argumento de más, opción desconocida, grupo inexistente sin crear la carpeta y fichero ilegible; verificar con `pnpm test`

## 4. Comprobación final

- [x] 4.1 Ejecutar `pnpm typecheck` y `pnpm test` sin errores
- [x] 4.2 Probar a mano con `CUENTAS_DIR` en una carpeta temporal: `pnpm cuentas grupo crear "Piso Lavapiés" --miembros Carlos,Bea,Ana`, `pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10 --pagador Ana`, `pnpm cuentas gasto anotar "Piso Lavapiés" Taxi --importe 20 --pagador Bea --participantes Bea,Carlos`, `pnpm cuentas saldos "Piso Lavapiés"` muestra `Bea: +6,67 €`, `Ana: +6,66 €`, `Carlos: -13,33 €` en ese orden; y `pnpm cuentas ayuda` lista la orden

## Workflow follow-up

- Archivar el cambio cuando esté revisado, para que `openspec/specs/saldos/spec.md` quede como spec principal.
