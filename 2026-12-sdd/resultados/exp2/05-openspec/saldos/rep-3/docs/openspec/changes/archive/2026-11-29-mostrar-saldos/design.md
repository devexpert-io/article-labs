# Design

## Context

Ver `proposal.md` para la motivación y `specs/saldos/spec.md` para el comportamiento.

Estado actual relevante:
- `src/dominio/gasto.ts` ya tiene `repartirIgual` (regla 4) y el tipo `GrupoConGastos`.
- `src/dominio/dinero.ts` tiene `formatearImporte`, que admite negativos (`-334 → "-3,34 €"`) pero no pone `+` a los positivos.
- `src/almacen.ts` expone `leerGrupo`, que devuelve `leido`, `no-existe` o `ilegible`; un fichero sin `gastos` se lee con la lista vacía.
- `src/ordenes/gasto-anotar.ts` ya resuelve la lectura del grupo y sus mensajes de error (`No existe un grupo con el nombre "…".`, `El grupo "…" no se puede leer: …`).
- El grupo todavía no guarda pagos ni gastos borrados.

## Goals / Non-Goals

**Goals:**
- Un cálculo de saldos puro y probado contra las reglas 8 y 9 y los escenarios de `docs/domain-model.md`.
- Una orden de solo lectura que sigue la receta de "Añadir una orden" de `ARCHITECTURE.md`.

**Non-Goals:**
- Pagos y gastos borrados: no existen en los datos. La función se diseña para que añadirlos sea sumar términos, pero no se adelanta ningún campo.
- Cambiar el formato de los ficheros o la salida de las órdenes que ya existen.

## Decisions

### 1. `calcularSaldos(grupo)` en `src/dominio/saldo.ts`
Función pura que recibe un `GrupoConGastos` y devuelve `{ miembro, centimos }[]` ya ordenada para mostrar (decisión 2). Para cada gasto suma el importe al pagador y resta a cada participante la parte que le da `repartirIgual`. Reutilizar `repartirIgual` garantiza que las partes son las mismas que muestra `gasto anotar` y que suman el importe (regla 5), y de ahí que los saldos sumen cero (regla 9) sin ajustes.
- Alternativa descartada: calcular en la orden. Rompe la regla de que el dominio va en funciones puras y no se podría probar sin la CLI.
- Alternativa descartada: devolver un `Map`. La salida necesita una lista ordenada.

### 2. Orden de salida: de mayor a menor saldo, empates por orden alfabético
`calcularSaldos` ordena la lista por `centimos` de mayor a menor y, si empatan, con `compararNombres` de `src/dominio/gasto.ts`, que ya aplica la regla 13 (sin mayúsculas ni tildes). Así primero sale a quien más le deben y el orden no depende de cómo se creó el grupo. El orden es una regla de presentación, pero vive en el dominio para probarlo como función pura y para que la futura liquidación pueda reutilizar la misma lista.
- Alternativa descartada: ordenar en la orden de la CLI. Funcionaría, pero dejaría una regla sin test de dominio.
- Alternativa descartada: una función `ordenarSaldos` aparte. Hoy solo hay un consumidor; si alguien necesita los saldos en otro orden, se separa entonces.
- Como la clave de comparación es total (saldo y después nombre, y los nombres de un grupo no comparten clave por la regla 3), el resultado no depende de la estabilidad de `sort`.

### 3. Formato con signo: `formatearSaldo` en `src/dominio/dinero.ts`
Nueva función pura junto a `formatearImporte`: `+` delante si es positivo, `formatearImporte` tal cual si es negativo o cero. No se cambia `formatearImporte`, porque lo usa `gasto anotar` para importes y partes, donde el `+` no tiene sentido.

### 4. Línea `Nombre: saldo`, sin cabecera ni alineación
Cumple "una línea por miembro con su nombre y su saldo" de la forma más simple y fácil de probar con igualdad exacta. Las líneas se unen con `\n`, sin salto final, como el resto de salidas de `ejecutar`.
- Alternativa descartada: columnas alineadas con `padEnd`. Se ve mejor con nombres de distinta longitud, pero los nombres con tildes o caracteres anchos desalinean igualmente y complica los tests. Se puede añadir después sin cambiar el cálculo.

### 5. Lectura del grupo: mismos mensajes que `gasto anotar`
La orden replica el bloque de lectura de `gasto-anotar.ts` (try/catch de `leerGrupo` y los estados `no-existe` e `ilegible`) con los mismos textos. Son pocas líneas y extraer un helper común tocaría una orden ya probada; si una tercera orden lo necesita, se extrae a `src/ordenes/` entonces.

### 6. Argumentos
`leerArgumentos(args, [])`: ninguna opción permitida, así cualquier `--algo` da `Opción desconocida`. Exactamente un posicional (el grupo). Errores de uso con `falloDeUso`, que añade `Uso: pnpm cuentas saldos "<grupo>"`.

### 7. Fila en la tabla de `src/cli.ts`
`palabras: ["saldos"]`, `uso: USO_SALDOS`, `descripcion: "muestra el saldo de cada miembro de un grupo"`. Es una orden de una palabra, así que `ordenEscrita` no cambia.

## Risks / Trade-offs

- [Cuando lleguen los pagos, `calcularSaldos` tendrá que incluirlos] → El fichero de la función cita la regla 8 completa y deja claro que hoy solo cuenta gastos; el test de "suman cero" seguirá protegiendo el invariante.
- [Lógica de lectura duplicada entre dos órdenes] → Aceptado a propósito (decisión 5); los tests de ambas órdenes fijan los mismos mensajes.
- [Un fichero editado a mano con un participante que no es miembro] → `leerGrupo` ya lo rechaza como `ilegible`, así que `calcularSaldos` puede suponer datos válidos.
