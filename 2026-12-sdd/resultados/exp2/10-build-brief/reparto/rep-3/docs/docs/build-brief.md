# Build Brief: reparto desigual

Feature `reparto-desigual` de `feature_list.json`. Los conceptos y las reglas están en `CONTEXT.md` y `docs/domain-model.md` (reglas 14 a 17). Aquí está el alcance.

## Problem

Hasta ahora un gasto solo se reparte a partes iguales. En la realidad muchos gastos no son así: una habitación más grande en el piso, alguien que come el doble o una compra que se reparte 50/30/20.

## Current Workaround / Existing System

Anotar varios gastos a partes iguales con distintos participantes para aproximar el reparto, o hacer las cuentas fuera de la CLI.

## Target Users

Los miembros de un grupo que anotan gastos desde la terminal. No cambia nada de acceso: la CLI es local y no hay cuentas.

## Goals

- `gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20` y `--partes Ana=2,Bea=1`.
- Los participantes son exactamente los nombres de la lista, resueltos contra los miembros del grupo como en `--participantes`.
- El mensaje de confirmación tiene el mismo formato que ahora: `Partes: Ana 6,67 € y Bea 3,33 €`, por orden alfabético, con importes y sin pesos.
- El reparto se guarda en el gasto y las partes se recalculan siempre igual.

## Non-Goals

- Repartir por importes fijos (`Ana=12,50`).
- Porcentajes o partes con decimales, y peso cero como forma de decir "no participa".
- Combinar `--participantes` con `--porcentajes` o `--partes`.
- Editar el reparto de un gasto ya anotado: se borra y se anota de nuevo, como hasta ahora.
- Mostrar los pesos en la confirmación o en otras órdenes.

## MVP Slice

1. Dominio (función pura): calcular las partes de un gasto según su reparto (reglas 4, 16 y 17). La misma función sirve para la confirmación y para los futuros saldos.
2. Dominio: validar y resolver la lista de pesos (reglas 7, 14 y 15).
3. CLI: `--porcentajes` y `--partes` en `gasto anotar`. `--participantes`, `--porcentajes` y `--partes` son excluyentes: si vienen dos, es un error de uso con `codigo: 1`.
4. Almacén: campo opcional `reparto` en cada gasto, validado por `leerGrupo`.

### Formato de la lista

`Nombre=peso` separados por comas. Los nombres se normalizan como en `--participantes`. Si hay un elemento sin `=`, un nombre vacío o un peso que no es un entero mayor que cero, el gasto no se anota y el error dice qué elemento falla.

### Datos

Cada gasto puede tener `reparto: { "tipo": "porcentajes" | "partes", "pesos": number[] }`, con `pesos` en el mismo orden que `participantes`. Si falta `reparto`, el gasto es a partes iguales, así que los ficheros anteriores se leen sin cambios. `leerGrupo` devuelve `ilegible` si el tipo es desconocido, si no hay un peso por participante, si algún peso no es un entero mayor que cero o si los porcentajes no suman 100. Hay que actualizar la sección Datos de `ARCHITECTURE.md` al implementarlo.

## Validation Plan

- Tests del dominio para las reglas 14 a 17, incluidos los ejemplos de `docs/domain-model.md` y los casos límite: parte de 0,00 €, empate de restos y pesos iguales que coinciden con la regla 4.
- Tests de `gasto anotar` a través de `ejecutar` con `CUENTAS_DIR` temporal: los dos repartos, la confirmación, errores de uso (opciones combinadas, porcentajes que no suman 100, pesos no válidos, nombres repetidos o que no son miembros) y releer el fichero guardado.
- Test de almacén: un fichero sin `reparto` se lee como partes iguales y un `reparto` corrupto da `ilegible`.

## Success Criteria

- `pnpm cuentas gasto anotar "Piso" "Cena" --importe 10 --pagador Ana --partes Ana=2,Bea=1` confirma `Partes: Ana 6,67 € y Bea 3,33 €`.
- Las partes siempre suman el importe (regla 5).
- Los grupos creados antes de la feature siguen funcionando.

## Code Quality Baseline

- Lint: none for now. El proyecto no tiene linter. Se revisará cuando haya más colaboradores.
- Format check: none for now, por el mismo motivo.
- Type check: `pnpm typecheck` (`tsc --noEmit`, estricto).
- Tests: `pnpm test` (vitest).
- Enforced by: a mano antes de dar la feature por terminada (`verification` en `feature_list.json`). No hay `init.sh`, pre-commit ni CI.

## Notes

La feature no tiene interfaz visual, así que no se crea `DESIGN.md`.
