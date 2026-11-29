# Proposal

## Why

Hoy `gasto anotar` solo reparte a partes iguales (regla 4), pero muchos gastos de un grupo no se reparten así: una habitación más grande, alguien que come el doble o una compra donde cada uno se lleva una proporción distinta. Sin reparto desigual, el grupo tiene que partir el gasto a mano en varios gastos o aceptar saldos que no son los reales.

## What Changes

- `gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20`: reparte el importe según el porcentaje de cada participante. Los porcentajes son enteros mayores que cero y suman 100.
- `gasto anotar` acepta `--partes Ana=2,Bea=1`: reparte el importe en proporción al número de partes de cada participante (Ana paga el doble que Bea). El número de partes es un entero mayor que cero.
- En los dos casos, los participantes son exactamente los miembros que aparecen en la lista. Los nombres se resuelven como los de `--participantes` (mayúsculas, tildes, espacios) y no pueden repetirse.
- `--participantes`, `--porcentajes` y `--partes` son excluyentes: si aparecen dos a la vez, la orden falla sin guardar nada.
- Con porcentajes o partes, cada participante recibe su parte redondeada hacia abajo y cada céntimo que sobra va a quien tiene mayor resto (quien más ha perdido al redondear); solo si empatan, por orden alfabético, como en la regla 4. Las partes siguen sumando exactamente el importe (regla 5).
- El mensaje de confirmación muestra las partes con el mismo formato y orden que el reparto a partes iguales.
- El fichero del grupo guarda, en los gastos repartidos de forma desigual, cómo se repartieron. Los gastos guardados antes, sin ese dato, se siguen leyendo como repartidos a partes iguales.
- La ayuda y el uso de `gasto anotar` muestran las opciones nuevas.

## Capabilities

### New Capabilities
- `reparto-de-gastos`: cómo se calculan las partes de un gasto al anotarlo con `gasto anotar` — a partes iguales, por porcentajes o por partes — y cómo se valida y confirma ese reparto.

### Modified Capabilities

_Ninguna: `openspec/specs/` está vacío; el comportamiento actual de `gasto anotar` solo está descrito en `docs/domain-model.md` y en los tests._

## Impact

- `src/dominio/gasto.ts`: reparto ponderado en céntimos enteros junto a `repartirIgual`, validación de porcentajes y partes, y el reparto en el tipo `Gasto`.
- `src/ordenes/gasto-anotar.ts`: opciones nuevas, exclusión mutua y mensaje de confirmación con las partes del reparto elegido.
- `src/almacen.ts`: validar el campo nuevo del gasto y aceptar los ficheros que no lo tienen.
- `src/cli.ts`: descripción de la orden en la ayuda.
- `docs/domain-model.md`, `CONTEXT.md` y `ARCHITECTURE.md`: reglas y términos nuevos (reparto por porcentajes y por partes) y formato del fichero.
- Tests nuevos en `tests/gasto.test.ts` y `tests/gasto-anotar.test.ts`. Sin dependencias nuevas.
