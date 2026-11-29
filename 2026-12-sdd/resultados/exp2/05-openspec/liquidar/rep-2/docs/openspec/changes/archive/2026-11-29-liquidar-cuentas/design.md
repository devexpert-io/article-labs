# Design

## Context

Motivación en `proposal.md`; comportamiento en `specs/liquidacion/spec.md`.

Estado actual observado en `src/`:

- El dominio tiene `grupo.ts`, `dinero.ts` (`formatearImporte` ya da `3,33 €`) y `gasto.ts` (`repartirIgual`, `compararNombres`, `GrupoConGastos`). No hay cálculo de saldos.
- Todavía no existen pagos registrados ni gastos borrados: el fichero del grupo solo tiene `nombre`, `miembros` y `gastos`. El saldo de la regla 8 se reduce por ahora a "pagado en gastos menos partes".
- `gasto-anotar.ts` ya resuelve la lectura del grupo (no existe / ilegible / error del sistema) con mensajes que la spec reutiliza.

## Goals / Non-Goals

**Goals:**
- Liquidación exacta: el menor número de pagos de verdad, no una aproximación.
- Resultado determinista e independiente del orden de los miembros en el fichero.
- Dominio puro y probado; la orden solo lee, llama al dominio y redacta.

**Non-Goals:**
- Registrar pagos, borrar gastos o mostrar saldos con una orden propia (`saldos`). El cálculo de saldos queda listo para que esas features lo reutilicen.
- Optimizar el importe total movido o el número de personas a las que paga cada uno: solo cuenta el número de pagos.

## Decisions

### 1. Saldos en `src/dominio/saldo.ts`

`calcularSaldos(grupo: GrupoConGastos): Map<string, number>` con una entrada por miembro (también los de saldo cero), en céntimos. Por cada gasto: `+importe` al pagador y `-parte` a cada participante con `repartirIgual`. Es la única fuente de saldos; cuando lleguen los pagos registrados se suman aquí (`+importe` a quien paga, `-importe` a quien recibe) y `liquidar` no cambia.

Alternativa descartada: calcular saldos dentro de la liquidación. Mezclaría dos reglas y la futura orden `saldos` tendría que duplicarlo.

### 2. Algoritmo exacto por subconjuntos que suman cero

Con `k` miembros de saldo distinto de cero, la liquidación mínima tiene `k − m` pagos, donde `m` es el mayor número de subgrupos disjuntos que suman cero en que se pueden partir. Cada subgrupo de tamaño `t` se liquida con `t − 1` pagos, y no se puede hacer con menos.

`calcularLiquidacion(saldos: ReadonlyMap<string, number>): PagoPropuesto[]` en `src/dominio/liquidacion.ts`:

1. Quitar los saldos cero y ordenar los miembros con `compararNombres` (determinismo).
2. Programación dinámica sobre máscaras de bits: `suma[mascara]` y `mejor[mascara]` = máximo de subgrupos que suman cero en una partición de `mascara`. `mejor[m] = max(mejor[m sin el bit i]) + (suma[m] === 0 ? 1 : 0)`. Coste `O(2^k · k)`.
3. Reconstruir la partición desde la máscara completa, eligiendo siempre el bit de menor índice que conserva el óptimo, para que los subgrupos salgan siempre iguales.
4. Dentro de cada subgrupo, emparejar: el deudor con más deuda paga al acreedor con más saldo el mínimo de los dos, hasta dejarlo a cero; los empates se deciden por `compararNombres`. Como el subgrupo no contiene otro subgrupo que sume cero, esto da exactamente `t − 1` pagos.
5. Ordenar los pagos propuestos de mayor a menor `centimos`; a igualdad de importe, por quien paga con `compararNombres`, y si también coincide quien paga, por quien recibe con `compararNombres`. Este último criterio solo existe para que el orden sea total y la salida no dependa del orden de la partición.

Alternativa descartada: el emparejamiento voraz directo sobre todo el grupo. Es más simple, pero no da el mínimo: con saldos −6, −5, +2, +4, +5 propone 4 pagos en lugar de 3 (escenario de la spec).

`PagoPropuesto` es `{ deQuien: string; aQuien: string; centimos: number }`; los nombres son los guardados en el grupo.

### 3. Orden `src/ordenes/liquidar.ts`

Sigue el patrón de `gasto-anotar.ts`: `leerArgumentos(args, [])`, un único posicional, `leerGrupo` con los mismos mensajes de "no existe" / "ilegible" / error del sistema, y `falloDeUso` con `USO_LIQUIDAR = 'liquidar "<grupo>"'`. No llama a ninguna función de escritura del almacén. Redacta cada pago como `${deQuien} paga ${formatearImporte(centimos)} a ${aQuien}` y los une con `\n`; si la lista está vacía, devuelve exactamente `Las cuentas están a cero.` con código 0.

Fila nueva en la tabla de `src/cli.ts` con `palabras: ["liquidar"]` y descripción "propone los pagos que dejan las cuentas a cero".

La lectura del grupo con sus tres casos queda duplicada entre `gasto-anotar.ts` y `liquidar.ts`. Se acepta en este cambio; si aparece una tercera orden que lee grupos, se extrae a `src/ordenes/`.

## Risks / Trade-offs

- [Coste exponencial en el número de miembros con saldo distinto de cero] → Con 20 miembros son ~2·10⁷ operaciones sobre arrays tipados, por debajo de un segundo; los grupos del dominio (piso, viaje, cena) son mucho menores. Se usan `Int32Array`/`Uint8Array` en lugar de objetos. Si algún día hace falta, se puede añadir un límite con mensaje claro sin cambiar el contrato para grupos normales.
- [Hay varias liquidaciones mínimas posibles y la elegida podría parecer arbitraria] → La spec solo exige mínimo y estable; el desempate fijo por orden alfabético la hace reproducible y testeable.
- [Los saldos aún no incluyen pagos registrados] → Documentado como fuera de alcance; el punto de extensión es `calcularSaldos`.

## Migration Plan

No hay cambios en los ficheros de datos ni en órdenes existentes. Se despliega con el siguiente commit; para retirarlo basta con quitar la fila de la tabla de órdenes.
