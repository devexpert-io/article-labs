# Build Brief

Feature actual: `ver-saldos` de `feature_list.json`. Los conceptos y las reglas están en `docs/domain-model.md`, y los términos en `CONTEXT.md`.

## Problem

Ya se pueden crear grupos y anotar gastos, pero no hay forma de ver cómo van las cuentas. Para saber quién debe y a quién le deben, hay que sumar a mano los gastos y las partes.

## Current Workaround / Existing System

Abrir el fichero JSON del grupo en la carpeta de datos y calcular las partes y los saldos a mano.

## Target Users

Cualquier persona del grupo que usa la CLI para llevar las cuentas. No hay cuentas de usuario ni permisos: quien tiene acceso a la carpeta de datos puede ver todos los grupos.

## Goals

- La orden `saldos "<grupo>"` muestra el saldo de cada miembro del grupo, una línea por miembro.
- Los saldos cumplen las reglas 8 y 9 de `docs/domain-model.md`: se calculan en céntimos enteros y suman cero.

## Non-Goals

- Liquidación y pagos propuestos: será otra feature.
- Registrar pagos. La regla 8 ya cuenta con ellos, pero el fichero del grupo todavía no los guarda (ver `docs/risks-and-open-questions.md`).
- Borrar gastos.
- Ver el detalle de cada saldo (qué gastos y qué partes lo forman), filtrar miembros o sacar la salida en otros formatos como JSON o CSV.
- Guardar los saldos: se calculan cada vez.

## MVP Slice

Orden `pnpm cuentas saldos "<grupo>"`, que lee el grupo, calcula los saldos con una función pura del dominio y los muestra.

### Salida

- Sin título: una línea por miembro, y salen todos los miembros, también los que tienen saldo cero.
- Cada línea tiene el nombre del miembro tal como se guardó y su saldo en euros con dos decimales.
- Signo: `+` delante de los positivos (le deben) y `-` delante de los negativos (debe). Un saldo cero sale `0,00 €`, sin signo.
- Orden: de mayor a menor saldo, así que primero sale a quien más le deben. Si dos saldos son iguales, van por orden alfabético con la comparación de la regla 13 (`compararNombres`).
- Alineación: los nombres a la izquierda y rellenados hasta el más largo, y los importes alineados a la derecha para que las comas caigan en la misma columna. Entre las dos columnas van al menos dos espacios.

Ejemplo: cena de 10,00 € pagada por Ana entre Ana, Bea y Carlos, y taxi de 6,00 € pagado por Ana entre Bea y Carlos.

```text
Ana     +12,66 €
Bea      -6,33 €
Carlos   -6,33 €
```

Un grupo sin gastos muestra a todos los miembros con `0,00 €`, por orden alfabético.

### Errores

Siguen el mismo patrón que `gasto anotar`: `codigo: 1` y un mensaje claro, sin excepciones.

- Falta el nombre del grupo, sobra un argumento o se pasa una opción desconocida: el mensaje de error más la línea `Uso: pnpm cuentas saldos "<grupo>"`.
- El grupo no existe: `No existe un grupo con el nombre "<grupo>".`
- El fichero no se puede leer o no es válido: `El grupo "<grupo>" no se puede leer: <motivo>.`

La orden no escribe nada en la carpeta de datos.

## Validation Plan

- Tests del dominio para la función que calcula los saldos: los escenarios de `docs/domain-model.md` (cena de 10,00 € → +6,66 / -3,33 / -3,33), el pagador que no participa, un gasto con un solo participante que es el pagador, un grupo sin gastos y que los saldos sumen cero.
- Tests de la CLI a través de `ejecutar`, con una carpeta temporal en `CUENTAS_DIR`: salida exacta con la alineación, el orden por saldo con desempate alfabético (incluido un nombre con tilde), el saldo cero sin signo, el grupo que no existe, el fichero ilegible, que falte el grupo o sobre un argumento, y que la orden salga en `ayuda`.
- Prueba a mano con `pnpm cuentas saldos "<grupo>"` sobre una carpeta temporal.

## Success Criteria

- `pnpm typecheck` y `pnpm test` pasan.
- Con los gastos del ejemplo, la salida coincide carácter a carácter con la de arriba.

## Code Quality Baseline

- Lint: none for now. El proyecto no tiene linter configurado, y añadirlo no es parte de esta feature.
- Format check: none for now, por el mismo motivo.
- Type check: `pnpm typecheck` (`tsc --noEmit`, TypeScript estricto).
- Tests: `pnpm test` (vitest).
- Enforced by: a mano antes de dar la feature por terminada, como dice `feature_list.json`. No hay `init.sh`, pre-commit ni CI.

## Notes

- Visual design: no aplica, porque es una CLI. No se crea `DESIGN.md`.
- Las capas son las de `ARCHITECTURE.md`: el cálculo va en `src/dominio/`, la orden en `src/ordenes/saldos.ts` y su fila en la tabla de `src/cli.ts`.
