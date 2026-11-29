# Build Brief: reparto desigual

Feature `reparto-desigual` de `feature_list.json`. Vocabulario en `CONTEXT.md`; reglas 14–17 en `docs/domain-model.md`.

## Problem

`gasto anotar` solo reparte a partes iguales. En muchos gastos reales no es así: una habitación más grande, alguien que come el doble o un porcentaje pactado. Hoy hay que hacer la cuenta a mano o partir el gasto en varios.

## Current Workaround / Existing System

Anotar a partes iguales y compensar después con pagos, o anotar varios gastos con distintos participantes.

## Target Users

Los mismos de la CLI: cualquier miembro de un grupo que anota un gasto desde la terminal. La feature no cambia el acceso; no hay cuentas ni permisos.

## Goals

- `gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20` y `--partes Ana=2,Bea=1` (pesos).
- Los participantes son exactamente los de la lista.
- El reparto es determinista y en céntimos enteros, y las partes suman el importe (reglas 5 y 15).
- La confirmación es la de siempre: `Gasto N anotado en "<grupo>": "<concepto>", <importe>, pagado por <pagador>. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.` Las partes van en orden alfabético y no se menciona la forma de reparto.
- Los ficheros de grupo anteriores se siguen leyendo, y sus gastos son a partes iguales.

## Non-Goals

- Porcentajes o pesos con decimales, y porcentajes o pesos iguales a 0.
- Repartir por importes fijos por participante (`Ana=5,00`).
- Combinar formas de reparto en un mismo gasto, o `--participantes` con porcentajes o pesos.
- Editar la forma de reparto de un gasto ya anotado (los gastos no se editan).
- Mostrar porcentajes o pesos en listados: no hay listado de gastos todavía.

## MVP Slice

1. Dominio: una función pura de reparto por pesos con mayores restos y desempate alfabético. Los porcentajes son pesos que suman 100, y el reparto a partes iguales sale con pesos iguales (regla 17), así que el resultado coincide con `repartirIgual`.
2. Dominio: `anotarGasto` admite la forma de reparto, valida las reglas 14 y 16 y resuelve los nombres a los del grupo.
3. CLI: `gasto anotar` lee `--porcentajes` y `--partes`, rechaza combinaciones y entradas mal formadas, y actualiza su `Uso:` y la ayuda.
4. Almacén: el gasto guarda un campo opcional `reparto` (`{ "forma": "porcentajes" | "pesos", "pesos": [<entero>, ...] }`). Si falta, el gasto es a partes iguales. `participantes` se sigue guardando, en el orden de la lista, y `pesos` es una lista paralela a `participantes` (la spec `docs/specs/reparto-desigual.md` cambió el objeto por nombre por una lista: evita claves como `__proto__` y no repite nombres). `leerGrupo` valida el campo y devuelve `ilegible` si no cumple las reglas 14.

## Decisions

- **Peso en el dominio, `--partes` en la CLI**: evita confundirlo con `Parte`, que es un importe.
- **Mayores restos** para los céntimos sobrantes, con desempate alfabético (regla 15).
- **Solo enteros > 0**: la coma decimal de la regla 1 chocaría con la coma que separa la lista.
- **Se guarda la intención (forma y pesos), no los importes**: hay una sola función de reparto, que es la única fuente de las partes.

## Errors (código 1)

| Caso | Mensaje |
| --- | --- |
| Dos de `--participantes`, `--porcentajes` y `--partes` | `Usa solo una de --participantes, --porcentajes o --partes.`, más la línea `Uso:` |
| Entrada mal formada (`Ana`, `Ana=`, `=2`, `Ana=dos`, `Ana=33,5`, `Ana=0`) | `"<entrada>" no es válido: escribe Nombre=número entero mayor que 0.` |
| Porcentajes que no suman 100 | `Los porcentajes suman 90 % y tienen que sumar 100 %.` |
| Nombre que no es miembro / repetido / vacío | Los mismos mensajes que con `--participantes` |

Nota: `Ana=33,5` dentro de la lista se separa por comas en `Ana=33` y `5`, así que el error lo señala la entrada `5`. Ver `docs/risks-and-open-questions.md`.

## Validation Plan

- Tests de dominio para las reglas 14–17, con los ejemplos de `docs/domain-model.md`: 1,00 € con pesos 1 y 2; 100,00 € con 50/30/20; empates de resto; un solo participante; pesos iguales iguales a `repartirIgual`.
- Tests de `ejecutar` para cada fila de la tabla de errores, para la confirmación y para un gasto desigual que se lee bien después de guardarlo.
- Test del almacén: un fichero sin `reparto` se lee a partes iguales; un `reparto` inválido devuelve `ilegible`.

## Success Criteria

`pnpm typecheck` y `pnpm test` pasan; con `CUENTAS_DIR` temporal, `pnpm cuentas gasto anotar ... --partes Ana=1,Bea=2 --importe 1,00` confirma `Partes: Ana 0,33 € y Bea 0,67 €.`

## Code Quality Baseline

- Lint: none for now: el proyecto no tiene linter configurado y la feature no lo justifica.
- Format check: none for now: no hay formateador configurado.
- Type check: `pnpm typecheck` (TypeScript estricto).
- Tests: `pnpm test` (vitest).
- Enforced by: verificación de la feature en `feature_list.json`; no hay pre-commit ni CI.

## Visual Design

No aplica: es una CLI sin interfaz visual. No se crea `DESIGN.md`.
