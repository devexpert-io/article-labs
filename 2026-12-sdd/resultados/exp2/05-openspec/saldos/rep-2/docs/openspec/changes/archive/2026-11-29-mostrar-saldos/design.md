# Design

## Context

Ver proposal.md (Why) y specs/saldos/spec.md (requisitos). Estado actual relevante:

- `src/dominio/gasto.ts` ya tiene `repartirIgual(importeCentimos, participantes)`, que devuelve las partes con los céntimos sobrantes repartidos por orden alfabético, y el tipo `GrupoConGastos`.
- `src/dominio/dinero.ts` tiene `formatearImporte`, que admite negativos (`-334 → "-3,34 €"`) pero no pone `+`.
- `src/almacen.ts` tiene `leerGrupo`, que devuelve `leido`, `no-existe` o `ilegible` y ya valida que pagadores y participantes sean miembros. Los ficheros sin `gastos` se leen con la lista vacía.
- `src/ordenes/gasto-anotar.ts` contiene la lectura del grupo con sus tres mensajes de error (excepción del sistema, no existe, ilegible). `saldos` necesita exactamente esos mismos mensajes.
- Todavía no hay pagos en el modelo de datos.

## Goals / Non-Goals

**Goals:**
- Una función pura de dominio que calcule los saldos de un grupo y sea el punto único donde se añadirán los pagos.
- Mensajes de error idénticos a los de `gasto anotar` para el mismo problema con el grupo.

**Non-Goals:**
- Pagos y liquidación: features posteriores.
- Alinear los nombres en columnas o añadir cabecera o totales a la salida.
- Cambios en el formato de los ficheros de datos.

## Decisions

### 1. `calcularSaldos` en un módulo nuevo `src/dominio/saldo.ts`
`calcularSaldos(grupo: GrupoConGastos): Saldo[]`, con `Saldo = { miembro: string; centimos: number }`. Arranca cada miembro a 0 con un `Map`, suma `importeCentimos` al pagador y resta a cada participante su parte de `repartirIgual`. Así el reparto es el mismo que muestra `gasto anotar` y la suma cero (regla 9) sale de la regla 5 sin código extra.

Devuelve la lista ya ordenada: de mayor a menor `centimos` y, si empatan, con `compararNombres` de `gasto.ts`, que compara por `claveDeNombre` (sin mayúsculas ni tildes, regla 13). El orden de `grupo.miembros` no influye. Dos miembros nunca tienen la misma clave (regla 3), así que el orden queda totalmente determinado.

- Alternativa: ordenar en la orden `saldos`. Se descarta porque es una regla de dominio que se prueba con funciones puras, y la liquidación también partirá de los saldos ordenados de mayor a menor.

- Alternativa: ponerla en `gasto.ts`. Se descarta porque el saldo dependerá también de los pagos; un módulo propio evita que `gasto.ts` crezca con conceptos ajenos.
- Las claves del `Map` son los nombres tal como están guardados: `leerGrupo` ya garantiza que pagador y participantes coinciden literalmente con `miembros`.

### 2. `formatearSaldo` en `src/dominio/dinero.ts`
`formatearSaldo(centimos)` devuelve `"+" + formatearImporte(centimos)` si es positivo y `formatearImporte(centimos)` en otro caso (`0,00 €` sin signo, negativos con `-`). Se mantiene `formatearImporte` sin cambios porque lo usan los mensajes de gastos, donde el `+` no tiene sentido.

- Alternativa: una opción `conSigno` en `formatearImporte`. Se descarta: dos funciones con nombre claro se leen mejor que un booleano.

### 3. Lectura del grupo compartida en `src/ordenes/grupo-guardado.ts`
Se extrae de `gasto-anotar.ts` una función `cargarGrupo(carpeta, nombre)` que devuelve `{ ok: true; grupo } | { ok: false; resultado: Resultado }` con los tres mensajes actuales, y `gasto anotar` pasa a usarla. Así `saldos` no duplica los mensajes y ambos fallan igual.

- Alternativa: copiar el bloque en `saldos.ts`. Se descarta: son dos órdenes ya y vendrán más (pagos, liquidación) que leen el grupo.
- La función vive en `src/ordenes/` y no en `almacen.ts` porque redacta mensajes para el usuario, que es responsabilidad de las órdenes según ARCHITECTURE.md.
- Los tests actuales de `gasto anotar` (escenario 12 y "no existe") protegen el refactor: tienen que seguir pasando sin tocarlos.

### 4. Orden `src/ordenes/saldos.ts`
`USO_SALDOS = 'saldos "<grupo>"'`. Lee argumentos con `leerArgumentos(args, [])`, de modo que cualquier opción da `Opción desconocida`. Exige exactamente un posicional, con los mismos mensajes de `grupo crear` para "falta" y "sobra". Carga el grupo, llama a `calcularSaldos` y, sin reordenar, une con `\n` las líneas `${miembro} ${formatearSaldo(centimos)}`. Nueva fila en `ORDENES` de `src/cli.ts` con palabras `["saldos"]` y descripción "muestra el saldo de cada miembro del grupo".

- `saldos` es una orden de una sola palabra; `ordenEscrita` en `cli.ts` ya lo maneja, así que no cambia.

## Risks / Trade-offs

- [El refactor de la lectura del grupo cambia `gasto anotar`] → Sus tests existentes cubren los tres caminos de error; se ejecutan antes y después del cambio.
- [El formato `+6,66 €` se fija ahora y la liquidación podría querer otro] → El formato del saldo está aislado en `formatearSaldo`; la liquidación muestra pagos propuestos con `formatearImporte`.
- [Al añadir pagos habrá que acordarse de sumarlos en el saldo] → `calcularSaldos` es el único sitio que calcula saldos y su comentario remite a la regla 8 completa.
