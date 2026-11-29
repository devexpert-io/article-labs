# Proposal

## Why

Hoy `gasto anotar` solo reparte un gasto a partes iguales (regla 4 de `docs/domain-model.md`). En la práctica muchos gastos no se reparten así: una habitación más grande, alguien que come el doble o un acuerdo de "tú pones el 60 %". Sin reparto desigual, el grupo tiene que hacer las cuentas fuera de la CLI o anotar varios gastos falsos.

## What Changes

- `gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20`: cada participante paga ese porcentaje del importe. Los porcentajes son enteros mayores que cero y suman exactamente 100.
- `gasto anotar` acepta `--partes Ana=2,Bea=1`: cada participante paga en proporción a sus partes (Ana el doble que Bea). Las partes son enteros mayores que cero.
- Con cualquiera de las dos opciones, los participantes son exactamente los miembros de la lista. Los nombres se resuelven como los de `--participantes` (sin mayúsculas ni tildes) y no pueden repetirse.
- `--porcentajes`, `--partes` y `--participantes` son excluyentes entre sí: solo se puede usar una.
- Cada participante recibe su parte exacta redondeada hacia abajo. Los céntimos que sobran van de uno en uno a quien más ha perdido al redondear (mayor resto). Si empatan, por orden alfabético, como en el reparto a partes iguales. Las partes siguen sumando exactamente el importe.
- El mensaje de confirmación tiene el mismo formato que hoy: `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`
- El fichero del grupo guarda, en los gastos desiguales, cómo se reparten. Los gastos ya guardados (sin ese dato) se siguen leyendo como repartidos a partes iguales. No hay cambios incompatibles.
- La ayuda de `gasto anotar` muestra las opciones nuevas.

## Capabilities

### New Capabilities

- `reparto-de-gastos`: cómo `gasto anotar` reparte el importe de un gasto entre sus participantes (a partes iguales, por porcentajes o por partes), cómo se tratan los céntimos sobrantes y cómo se confirma el reparto.

### Modified Capabilities

<!-- Ninguna: todavía no hay specs en openspec/specs/. -->

## Impact

- `src/dominio/gasto.ts`: nueva forma de reparto en el tipo `Gasto`, función de reparto ponderado, validación de porcentajes y partes en `anotarGasto`.
- `src/ordenes/gasto-anotar.ts`: opciones `--porcentajes` y `--partes`, lectura de la lista `Nombre=número`, uso actualizado y mensaje con las partes calculadas.
- `src/almacen.ts`: validar el dato de reparto al leer y aceptar los ficheros que no lo tienen.
- `src/cli.ts`: descripción de la orden en la ayuda.
- `docs/domain-model.md`, `ARCHITECTURE.md`, `CONTEXT.md`: reglas de reparto desigual, formato del fichero y términos nuevos.
- Tests: `tests/gasto.test.ts`, `tests/gasto-anotar.test.ts` y, si hace falta, los de lectura del almacén.
- Sin dependencias nuevas.
