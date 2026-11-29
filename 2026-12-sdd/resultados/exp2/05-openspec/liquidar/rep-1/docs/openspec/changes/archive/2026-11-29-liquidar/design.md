# Design

## Context

- Ver `proposal.md` (Why) y `specs/liquidacion/spec.md` para el comportamiento.
- Hoy no existe ningún cálculo de saldos: `src/dominio/gasto.ts` tiene `repartirIgual` y `compararNombres`, y `src/almacen.ts` lee un `GrupoConGastos` validado. No hay pagos registrados ni gastos borrados en el modelo de datos todavía.
- Capas (`ARCHITECTURE.md`): el dominio es puro y no importa Node; la orden une almacén y dominio; la CLI se prueba con `ejecutar`.
- Encontrar el mínimo de pagos en general es NP-difícil: es partir los saldos distintos de cero en el mayor número posible de subconjuntos que suman cero. Con `n` saldos distintos de cero y `k` subconjuntos, el mínimo es `n − k`.

## Goals / Non-Goals

**Goals:**
- Mínimo exacto de pagos propuestos (regla 10), no una aproximación.
- Resultado determinista y testeable con funciones puras.
- Que la futura feature de pagos solo tenga que tocar el cálculo de saldos.

**Non-Goals:**
- Guardar la liquidación o registrar sus pagos.
- Minimizar el dinero movido o preferir unos pagos sobre otros más allá del desempate determinista.
- Escalar a grupos de más de 20 miembros con saldo.

## Decisions

### 1. Dos módulos de dominio nuevos
- `src/dominio/saldo.ts`: `calcularSaldos(grupo: GrupoConGastos): Saldo[]` con `Saldo = { miembro, centimos }`, en el orden de `grupo.miembros`. Suma lo pagado y resta las partes de `repartirIgual`. Cuando lleguen los pagos, se añaden aquí (regla 8) sin tocar la liquidación.
- `src/dominio/liquidacion.ts`: `liquidar(saldos: readonly Saldo[]): Liquidacion`, con `Liquidacion = { ok: true; pagos: PagoPropuesto[] } | { ok: false; error: string }` y `PagoPropuesto = { deudor, acreedor, centimos }`. Recibe saldos, no el grupo: así se prueba con saldos hechos a mano (incluido el caso que tumba al voraz).
- Alternativa descartada: todo en `gasto.ts`. Mezclaría reglas distintas en un módulo que ya crece.

### 2. Algoritmo exacto por subconjuntos (bitmask)
1. Quedarse con los saldos distintos de cero y ordenarlos con `compararNombres` (regla 13). Si hay más de `MAXIMO_CON_SALDO = 20`, devolver el error del límite.
2. Calcular `suma[mask]` incrementalmente (`suma[mask] = suma[mask sin su bit más bajo] + saldo de ese bit`) y `grupos[mask]` = máximo número de subconjuntos disjuntos de suma cero que cubren `mask`: `grupos[mask] = max_i grupos[mask sin i] + (suma[mask] === 0 ? 1 : 0)`. Con `Float64Array` (sumas) e `Int8Array` (grupos) de tamaño `2^n` (1 M entradas para n = 20; unos 20 M pasos).
3. Reconstruir la partición desde la máscara completa quitando en cada paso el índice más bajo que mantiene el óptimo; un subconjunto se cierra cada vez que la suma de lo pendiente es cero. El desempate por índice más bajo (= alfabético) hace la partición determinista.
4. Liquidar cada subconjunto de `m` miembros con `m − 1` pagos como máximo: emparejar el deudor de mayor deuda con el acreedor de mayor saldo (empates por orden alfabético) y pagar el mínimo de los dos; cada paso deja al menos a uno a cero. Como el subconjunto no tiene subconjuntos propios de suma cero (si los tuviera, la partición no sería máxima), salen exactamente `m − 1`.
5. Ordenar todos los pagos de mayor a menor importe; con el mismo importe, por deudor con `compararNombres`, y si coincide, por acreedor. El orden de salida es independiente del orden en que se generan, así que no afecta al mínimo.

- Alternativa descartada: voraz global de mayor a mayor. Es simple pero no da el mínimo (el escenario Ana/Bea/Carlos/Dani/Eva de la spec da 4 pagos en vez de 3), así que incumple la regla 10.
- Alternativa descartada: búsqueda con retroceso sin límite. Sin cota de tiempo clara; el límite explícito de 20 es más honesto.

### 3. Sumas en céntimos enteros
Todos los importes son enteros seguros (`leerGrupo` ya valida `importeCentimos`). Las sumas parciales podrían pasar de ±2³¹, así que `suma` usa `Float64Array`, que guarda enteros exactos hasta 2⁵³, en vez de `Int32Array`. Nunca se calcula con decimales de euro (regla 1).

### 4. Orden `src/ordenes/liquidar.ts`
- `USO_LIQUIDAR = 'liquidar "<grupo>"'`; `leerArgumentos(args, [])` para rechazar cualquier opción; mismos mensajes que `gasto anotar` para falta/sobra de argumento, grupo inexistente o ilegible (se puede extraer la lectura del grupo y `detalle` a un helper común en `src/ordenes/` si queda limpio, sin cambiar los mensajes de `gasto anotar`).
- Llama a `calcularSaldos` y `liquidar`; con lista vacía devuelve exactamente `Las cuentas están a cero.` con código 0; si no, una línea por pago con `formatearImporte`, unidas con `\n`.
- No llama a `guardarGrupo`.
- Fila en `ORDENES` de `src/cli.ts`: `palabras: ["liquidar"]`, descripción "propone los pagos que dejan las cuentas a cero".

## Risks / Trade-offs

- [Grupos grandes] Más de 20 miembros con saldo dan error en lugar de liquidación → Límite explícito y mensaje claro; en el MVP los grupos son pisos, viajes y cenas. Se puede subir más adelante con un algoritmo mejor sin cambiar el resto de la spec.
- [Coste en el peor caso] n = 20 son ~20 M operaciones y unos 12 MB de arrays → aceptable para una CLI; un test con 20 miembros lo vigila.
- [Llegada de pagos] La feature de pagos cambia los saldos → queda aislado en `calcularSaldos`; la liquidación no cambia.
