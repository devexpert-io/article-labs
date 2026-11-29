# Propuesta

## Why

Hoy `gasto anotar` solo reparte a partes iguales (regla 4 de `docs/domain-model.md`). Muchos gastos de un grupo no son así: una habitación más grande, alguien que come el doble o una compra en la que cada miembro pone un porcentaje distinto. Sin reparto desigual, el grupo tiene que partir el gasto a mano en varios gastos o aceptar saldos que no reflejan lo acordado.

## What Changes

- `gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20`: cada participante paga ese porcentaje del importe. Los porcentajes son enteros mayores que cero y suman exactamente 100.
- `gasto anotar` acepta `--partes Ana=2,Bea=1`: el importe se reparte en proporción a las partes (Ana paga el doble que Bea). Las partes son enteros mayores que cero.
- Con cualquiera de las dos opciones, los participantes son exactamente los miembros de la lista; los nombres se resuelven igual que en `--participantes` (sin distinguir mayúsculas, tildes ni signos) y no pueden repetirse.
- `--porcentajes`, `--partes` y `--participantes` son excluyentes entre sí: solo se puede usar una.
- Cada céntimo que no sale exacto va a quien más ha perdido al redondear hacia abajo y, si empatan, por orden alfabético, de modo que las partes siguen sumando exactamente el importe (regla 5).
- El mensaje de confirmación es el mismo que con el reparto a partes iguales: `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`, por orden alfabético.
- El fichero del grupo guarda cómo se repartió cada gasto desigual. Los gastos ya guardados, sin ese dato, siguen leyéndose como repartidos a partes iguales.
- La ayuda y `docs/domain-model.md` describen los nuevos repartos.

Fuera de alcance: editar el reparto de un gasto ya anotado, porcentajes con decimales, importes fijos por participante y mostrar el tipo de reparto en el mensaje.

## Capabilities

### New Capabilities
- `reparto-de-gastos`: cómo se reparte el importe de un gasto entre sus participantes al anotarlo (a partes iguales, por porcentajes o por partes), qué datos de reparto se aceptan y qué partes muestra la confirmación.

### Modified Capabilities

Ninguna: todavía no hay specs en `openspec/specs/`.

## Impact

- `src/dominio/gasto.ts`: nuevo reparto ponderado, validación de porcentajes y partes, y el dato de reparto en `Gasto`.
- `src/ordenes/gasto-anotar.ts`: opciones `--porcentajes` y `--partes`, uso y mensaje de confirmación.
- `src/almacen.ts`: validar el campo nuevo y aceptar ficheros sin él.
- `src/cli.ts`: descripción de la orden en la ayuda.
- `docs/domain-model.md` y `ARCHITECTURE.md`: reglas y formato del fichero.
- Tests nuevos en `tests/gasto.test.ts` y `tests/gasto-anotar.test.ts`. Sin dependencias nuevas.
