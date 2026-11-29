# Build Brief: reparto desigual

Feature `reparto-desigual` de `feature_list.json`. Las reglas están en `docs/domain-model.md` (reglas 4 y 13–16) y los términos en `CONTEXT.md` (`Forma de reparto`, `Porcentaje`, `Peso`).

## Problem

`gasto anotar` solo sabe repartir a partes iguales. Hay gastos que no se reparten así: una habitación más grande, alguien que come el doble, un porcentaje pactado.

## Current Workaround / Existing System

Anotar varios gastos parciales o compensar a mano con pagos. Así se pierde el concepto único y hay que hacer cuentas fuera de la CLI.

## Target Users

Los mismos de siempre: quien lleva las cuentas del grupo desde la terminal. No hay roles ni permisos nuevos.

## Goals

- `gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20` y `--partes Ana=2,Bea=1` (pesos).
- Los participantes son los que aparecen en la lista.
- Las partes son exactas en céntimos y suman el importe (regla 5), con los sobrantes repartidos según la regla 16.
- El mensaje de confirmación tiene el mismo formato que con partes iguales: las partes por orden alfabético, sin mostrar porcentajes ni pesos.
- Los ficheros de grupo de antes se siguen leyendo, y sus gastos cuentan como a partes iguales.

## Non-Goals

- Porcentajes o pesos con decimales.
- Repartir por importes fijos (`Ana=12,50`).
- Combinar `--participantes` con `--porcentajes` o `--partes`.
- Editar la forma de reparto de un gasto ya anotado (los gastos no se editan).
- Mostrar porcentajes o pesos en la confirmación o en otros listados.

## MVP Slice

1. Dominio: una función pura que calcula las partes de un gasto con cualquier forma de reparto. Sustituye a `repartirIgual` o la amplía, y con pesos iguales da lo mismo que la regla 4. `anotarGasto` valida las reglas 14 y 15.
2. CLI: `gasto anotar` lee `--porcentajes` y `--partes` (`Nombre=entero`, separados por comas). La línea de uso y la ayuda muestran `[--participantes Ana,Bea | --porcentajes Ana=50,Bea=50 | --partes Ana=2,Bea=1]`.
3. Almacén: cada gasto mantiene `participantes` y gana un campo opcional `reparto`, por ejemplo `{ "tipo": "partes" | "porcentajes", "pesos": [..] }`, con los valores en el orden de `participantes`. Si falta, el reparto es a partes iguales. `leerGrupo` valida el campo y, si no es válido, devuelve `ilegible`.

## Errores (todos con código 1, sin guardar nada)

| Caso | Mensaje (orientativo salvo el indicado) |
| --- | --- |
| Dos o más de `--participantes`, `--porcentajes`, `--partes` | `Usa solo una de --participantes, --porcentajes o --partes.` + línea `Uso:` |
| Porcentajes que no suman 100 | Exacto: `Los porcentajes suman 90 % y tienen que sumar 100 %.` |
| Valor 0, negativo, con decimales (`33,5`) o que no es un número | Indica el nombre y que el valor tiene que ser un entero mayor que cero |
| Entrada sin la forma `Nombre=número` (`Ana`, `Ana=`, `=2`) | `"Ana" no tiene la forma Nombre=número.` |
| Nombre que no es miembro | `"Dani" no es miembro del grupo "Piso".` (como hoy) |
| Nombre repetido (`Ana=1,ana=2`) | `Ana aparece más de una vez entre los participantes.` (como hoy) |

## Validation Plan

- Tests de dominio para la regla 16 con los escenarios de `docs/domain-model.md`: 1,00 € con Ana=1 y Bea=2, 1,01 € con 50/30/20, empate en 0,01 €, y que con pesos iguales salga lo mismo que con `repartirIgual` para varios importes.
- Tests de propiedad sencillos: las partes suman siempre el importe y nadie recibe más de un céntimo de más.
- Tests de CLI a través de `ejecutar`, con `CUENTAS_DIR` temporal: los dos repartos, cada error de la tabla, el JSON guardado y la lectura de un fichero sin `reparto`.

## Success Criteria

`pnpm typecheck` y `pnpm test` pasan. `pnpm cuentas gasto anotar "Piso" "Cena" --importe 1,00 --pagador Ana --partes Ana=1,Bea=2` responde con `Partes: Ana 0,33 € y Bea 0,67 €.` y lo guarda.

## Code Quality Baseline

- Lint: none for now. El proyecto no tiene linter y esta feature no lo justifica.
- Format check: none for now, por el mismo motivo.
- Type check: `pnpm typecheck` (`tsc --noEmit`, estricto).
- Tests: `pnpm test` (vitest).
- Enforced by: el campo `verification` de `feature_list.json`. No hay pre-commit ni CI.

## Notes

Es una CLI sin interfaz visual, así que no hace falta `DESIGN.md`. Tampoco hay decisiones difíciles de revertir que pidan un ADR: el campo `reparto` es opcional y compatible con los ficheros de antes.
