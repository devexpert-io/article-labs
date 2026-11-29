# Design

## Context

- El grupo se lee con `leerGrupo` (`src/almacen.ts`) y llega como `GrupoConGastos`. Todavía no hay pagos registrados ni cálculo de saldos: esta change añade el saldo y la liquidación.
- El reparto de un gasto ya existe en `repartirIgual` (`src/dominio/gasto.ts`), con los céntimos sobrantes por orden alfabético (`compararNombres`). El saldo tiene que salir de ahí para coincidir con las partes que muestra `gasto anotar`.
- `src/dominio/` son funciones puras sin módulos de Node; las órdenes unen almacén y dominio y devuelven `{ salida, codigo }` (ver `ARCHITECTURE.md`).
- Requisitos: `specs/liquidacion/spec.md`.

## Goals / Non-Goals

**Goals:**
- Liquidación exacta (mínimo número de pagos), no una aproximación.
- Resultado determinista y fácil de probar con saldos dados directamente.

**Non-Goals:**
- Rendimiento para grupos grandes: se acota a 20 miembros con saldo distinto de cero.
- Mostrar los saldos en la CLI.

## Decisions

### 1. Saldos en `src/dominio/saldo.ts`

`calcularSaldos(grupo: GrupoConGastos): Saldo[]` con `Saldo = { miembro: string; centimos: number }`, uno por miembro en el orden de `grupo.miembros`. Para cada gasto: `+importeCentimos` al pagador y `-parte` a cada participante según `repartirIgual`. Todo en enteros, así que la suma es exactamente cero por la regla 5.

Va en su propio módulo porque el saldo es un concepto del dominio por sí mismo y la futura orden de pagos y una posible orden `saldos` lo reutilizarán. Cuando existan pagos, se suman aquí (regla 8) sin tocar la liquidación.

### 2. Algoritmo exacto: particiones de suma cero

Si los `n` miembros con saldo no nulo se reparten en `k` subconjuntos disjuntos que suman cero cada uno, se liquidan con `n - k` pagos (cada subconjunto de `m` miembros necesita `m - 1`), y ninguna liquidación puede usar menos. Así que minimizar pagos = maximizar `k`.

Programación dinámica sobre máscaras de bits de los miembros con saldo no nulo:
- `suma[m] = suma[m sin su bit más bajo] + saldo de ese miembro`.
- `mejor[m] = max_i mejor[m sin i] + (suma[m] === 0 ? 1 : 0)`.
- `mejor[todos]` es `k`. Coste `O(2^n · n)` en tiempo y `O(2^n)` en memoria (`Float64Array` para sumas, que siguen siendo enteros seguros, y `Uint8Array` para `mejor`).

Para reconstruir los subconjuntos se parte de la máscara completa y se quita cada vez el bit `i` de menor índice con `mejor[m sin i] + (suma[m] === 0 ? 1 : 0) === mejor[m]`. Los miembros quitados entre dos máscaras de suma cero consecutivas (la completa incluida, y la vacía al final) forman un subconjunto que suma cero. Recorrer siempre los índices en orden fijo hace el resultado determinista.

Alternativas:
- *Voraz (mayor deudor con mayor acreedor)*: simple y `O(n log n)`, pero no da el mínimo (ver el escenario "Agrupar quien se compensa ahorra pagos": da 4 en vez de 3). Descartado: incumple la regla 10.
- *Búsqueda con vuelta atrás*: exacta también, pero su coste es peor y menos predecible que la DP.

### 3. Pagos dentro de cada subconjunto

Dentro de un subconjunto que suma cero se empareja voraz: el que más debe paga al que más le deben `min(deuda, crédito)`, y se repite. Cada pago deja al menos a uno de los dos a cero, así que salen como mucho `m - 1` pagos; como el subconjunto del óptimo no contiene otro de suma cero, salen exactamente `m - 1`. Empates de importe se deshacen con `compararNombres`.

### 4. Orden y forma del resultado

`liquidar(saldos: Saldo[]): ResultadoDeLiquidacion` en `src/dominio/liquidacion.ts`, con `{ ok: true; pagos: PagoPropuesto[] } | { ok: false; error: string }` y `PagoPropuesto = { paga: string; recibe: string; centimos: number }`. Recibe saldos, no el grupo, para probar el algoritmo con saldos inventados. Los miembros se ordenan con `compararNombres` antes de construir las máscaras, y los pagos finales se ordenan de mayor a menor importe; a igual importe, por quien paga y luego por quien recibe, con `compararNombres`.

Si los saldos no suman cero, devuelve error (no debería pasar; protege la DP de un bucle sin sentido). Si hay más de 20 miembros con saldo no nulo, devuelve el error de la spec.

### 5. Orden `src/ordenes/liquidar.ts` y lectura compartida

`leerArgumentos(args, [])` rechaza cualquier opción; un único posicional obligatorio. La lectura del grupo con sus tres errores (`no-existe`, `ilegible`, excepción del sistema) se mueve de `gasto-anotar.ts` a una función `abrirGrupo(carpeta, nombre)` en `src/ordenes/grupo-leido.ts` que devuelve `{ ok: true; grupo } | { ok: false; resultado }`, y la usan las dos órdenes. Así los mensajes son idénticos. Salida: `pagos.map(p => \`${p.paga} paga ${formatearImporte(p.centimos)} a ${p.recibe}\`).join("\n")`, o exactamente `Las cuentas están a cero.` (código 0, con `exito`) si la lista está vacía. No llama a `guardarGrupo`.

En `src/cli.ts`, fila `{ palabras: ["liquidar"], uso: USO_LIQUIDAR, descripcion: "propone los pagos que dejan las cuentas a cero" }`.

## Risks / Trade-offs

- [Coste exponencial] → límite de 20 miembros con saldo no nulo (≈1 M máscaras, unos 9 MB y milisegundos). Los miembros con saldo cero no cuentan. Superarlo da un error claro en lugar de una respuesta que incumple la regla 10.
- [Mover la lectura del grupo puede cambiar los mensajes de `gasto anotar`] → los tests existentes de `gasto anotar` comprueban esos mensajes y tienen que seguir pasando sin cambios.
- [Varias liquidaciones mínimas posibles] → se elige una de forma determinista; la spec solo fija el número de pagos, el orden de las líneas y que el resultado sea estable.

## Open Questions

- Si algún día hace falta liquidar grupos con más de 20 miembros con saldo, se puede subir el límite o añadir un modo aproximado explícito sin cambiar el resto.
