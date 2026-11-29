# Build Brief

Feature: `ver-saldos` de `feature_list.json`. Conceptos y reglas en `docs/domain-model.md`. Términos en `CONTEXT.md`.

## Problem

Hoy se pueden crear grupos y anotar gastos, pero ningún miembro puede ver cómo van las cuentas: a quién le deben y quién debe.

## Current Workaround / Existing System

`gasto anotar` muestra las partes de cada gasto, pero no hay ninguna orden que muestre el total. Para saber el saldo de cada miembro habría que sumar a mano todos los gastos del fichero del grupo.

## Target Users

Los miembros de un grupo que usan la CLI en la misma máquina. No hay cuentas ni permisos: quien puede ejecutar la CLI ve todos los grupos de su carpeta de datos.

## Goals

- Nueva orden `saldos "<grupo>"`, por ejemplo `pnpm cuentas saldos "Piso Lavapiés"`.
- Muestra el saldo de cada miembro del grupo: una línea por miembro con su nombre y su saldo.
- Calcula el saldo con la regla 8. Los saldos suman cero (regla 9).

## Non-Goals

- Registrar pagos y contarlos en el saldo: es otra feature. Esta deja el cálculo preparado para sumarlos.
- La liquidación y los pagos propuestos.
- Mostrar de dónde sale cada saldo (gasto a gasto) o filtrar por miembro.
- Salida en formato para máquinas (JSON, CSV).
- Cambiar el fichero del grupo: `saldos` solo lee, nunca escribe.

## MVP Slice

Salida de referencia, con la cena de `docs/domain-model.md` (Ana paga 10,00 € entre Ana, Bea y Carlos) y una Dani que no participa:

```text
Saldos de "Cena":
  Ana     +6,66 €
  Dani     0,00 €
  Bea     -3,33 €
  Carlos  -3,33 €
```

- Una cabecera, `Saldos de "<nombre del grupo>":`, con el nombre tal como está guardado. Debajo, una línea por miembro, y están todos los miembros del grupo.
- Formato del saldo: un positivo lleva `+` y un negativo `-`, con `formatearImporte`. Cero sale como `0,00 €`, sin signo. No se añade ninguna palabra como "debe" o "le deben".
- Orden: de mayor a menor saldo. Si dos miembros tienen el mismo saldo, van por orden alfabético según la regla 13 (`compararNombres`).
- Los nombres se rellenan hasta el más largo para que los importes queden en columna, alineados a la derecha.
- En un grupo sin gastos, todos salen con `0,00 €`, en orden alfabético.
- Errores: siguen el patrón de `gasto anotar`. Todos devuelven `codigo: 1`, y los de uso llevan detrás la línea `Uso:`.
  - Falta el nombre del grupo.
  - Sobra un argumento. Si el nombre tiene espacios, se pide escribirlo entre comillas.
  - Una opción desconocida, que la rechaza `leerArgumentos`.
  - No existe un grupo con ese nombre.
  - El grupo no se puede leer, con el motivo.
- Arquitectura: el cálculo va en una función pura de `src/dominio/` que recibe el grupo y devuelve un saldo por miembro en céntimos. La orden va en `src/ordenes/saldos.ts` y se registra con una fila en la tabla de `src/cli.ts`, con la palabra `saldos`.

## Validation Plan

- Tests unitarios del cálculo del saldo:
  - La cena de 10,00 € que paga Ana entre Ana, Bea y Carlos da +666, -333 y -333.
  - Si el pagador no participa, se lleva el importe entero a su favor.
  - Un gasto de un solo participante que es el propio pagador no cambia ningún saldo.
  - Un grupo sin gastos da todos los saldos a cero.
  - En todos los casos, los saldos suman cero (regla 9).
- Tests de la orden a través de `ejecutar`, con `CUENTAS_DIR` apuntando a una carpeta temporal:
  - La salida de referencia exacta, con el orden y los empates.
  - El cero sin signo.
  - Cada uno de los errores, con `codigo: 1`.
  - El fichero del grupo no cambia después de ejecutar la orden.
- A mano: `pnpm cuentas ayuda` muestra la orden nueva, y `pnpm cuentas saldos "<grupo>"` funciona con `CUENTAS_DIR` apuntando a una carpeta temporal.

## Success Criteria

- `pnpm typecheck` y `pnpm test` pasan.
- La salida de referencia coincide carácter a carácter.
- La regla 9 está cubierta por tests.

## Code Quality Baseline

- Lint: ninguno por ahora. El proyecto no tiene linter y esta feature no lo introduce.
- Format check: ninguno por ahora, por el mismo motivo.
- Type check: `pnpm typecheck` (`tsc --noEmit`, TypeScript estricto).
- Tests: `pnpm test` (vitest).
- Enforced by: a mano antes de dar la feature por terminada, como dice `AGENTS.md`. No hay pre-commit ni CI.

## Notes

- Diseño visual: no aplica, porque es una CLI de texto.
- La futura liquidación reutilizará la misma función de saldo.
