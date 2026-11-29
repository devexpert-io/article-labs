# Build Brief: ver los saldos (`ver-saldos`)

## Problem

Con `grupo crear` y `gasto anotar` se pueden anotar gastos, pero no hay forma de ver cómo va cada miembro. Para saber quién debe y a quién le deben, hay que sumar las partes a mano.

## Current Workaround / Existing System

Cada `gasto anotar` muestra las partes de ese gasto. El saldo de cada miembro hay que calcularlo sumando todos los gastos del fichero del grupo.

## Target Users

Los miembros de un grupo (piso, viaje, cena) que usan la CLI para llevar las cuentas. No hay cuentas de usuario ni permisos: quien tiene acceso a la carpeta de datos ve todos los grupos.

## Goals

- La orden `saldos "<grupo>"` muestra el saldo de cada miembro del grupo, una línea por miembro con su nombre y su saldo.
- El saldo se calcula como dice la regla 8 de `docs/domain-model.md`, en céntimos enteros, y los saldos suman cero (regla 9).

## Non-Goals

- Liquidación o pagos propuestos: es otra feature.
- Registrar pagos o borrar gastos: todavía no existen. Cuando existan, esas features tendrán que actualizar el cálculo del saldo.
- Cabecera, total, colores u opciones de formato (`--json`, etc.).
- Ver el saldo de un solo miembro o el desglose de cada saldo.

## MVP Slice

`pnpm cuentas saldos "Piso Lavapiés"`. Si Ana pagó una cena de 10,00 € entre Ana, Bea y Carlos, la salida es:

```text
Ana     +6,66 €
Bea     -3,33 €
Carlos  -3,33 €
```

Formato de salida:

- Solo una línea por miembro: sin cabecera, sin total y sin notas.
- Cada línea tiene el nombre del miembro tal como se guardó, relleno con espacios hasta el nombre más largo, dos espacios y el saldo.
- El saldo lleva el formato de `formatearImporte` y signo siempre visible: `+6,66 €` y `-3,33 €`. Un saldo cero sale como `0,00 €`, sin signo.
- Las líneas van de mayor a menor saldo, empezando por el miembro al que más le deben. Si dos miembros tienen el mismo saldo, van por orden alfabético, con la comparación de la regla 13 (`compararNombres`).
- Si el grupo no tiene gastos, salen todos los miembros con `0,00 €`.

Errores (`codigo: 1` y un mensaje claro, siguiendo el patrón de `gasto anotar`):

- Falta el nombre del grupo, sobra algún argumento o se pasa una opción: el mensaje explica el problema y muestra el uso.
- El grupo no existe.
- El fichero del grupo no se puede leer.

Leer los saldos no cambia nada: la orden no escribe en la carpeta de datos.

## Validation Plan

- Tests del dominio, con funciones puras: el escenario de la cena, el taxi con un miembro que no participa, un pagador que no es participante, un grupo sin gastos, y que los saldos sumen cero.
- Tests de la CLI a través de `ejecutar`, con `CUENTAS_DIR` en una carpeta temporal: la salida exacta, el orden con empates, la alineación, el signo, el cero y los errores. Además, comprobar que el fichero del grupo no cambia y que la orden sale en `ayuda`.
- Prueba a mano: `pnpm cuentas ayuda` y `pnpm cuentas saldos`, con `CUENTAS_DIR` en una carpeta temporal.

## Success Criteria

- La salida del ejemplo coincide carácter a carácter.
- `pnpm typecheck` y `pnpm test` pasan.

## Code Quality Baseline

- Lint: ninguno por ahora. El proyecto no tiene linter, y añadirlo no forma parte de esta feature.
- Format check: ninguno por ahora, por el mismo motivo.
- Type check: `pnpm typecheck` (`tsc --noEmit`, modo estricto).
- Tests: `pnpm test` (vitest).
- Enforced by: la `verification` de `feature_list.json`. No hay pre-commit ni CI.

## Notes

- El cálculo del saldo va en `src/dominio/` como función pura (regla 8). La orden va en `src/ordenes/saldos.ts` y tiene una fila en la tabla de `src/cli.ts` (ver `ARCHITECTURE.md`).
- El signo `+` y la alineación son cosa de la presentación, así que van en la orden y no en el dominio.
