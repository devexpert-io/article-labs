# Design

## Context

Ver `proposal.md` (Why). Lo que hay hoy y condiciona el enfoque:

- `src/dominio/gasto.ts` ya tiene `repartirIgual(importeCentimos, participantes)`, que devuelve las partes en céntimos con los sobrantes por orden alfabético (reglas 4, 5 y 13). Las partes no se guardan: se recalculan.
- `src/almacen.ts` tiene `leerGrupo`, que devuelve `leido | no-existe | ilegible` y lee con `gastos: []` los ficheros que no tienen ese campo.
- `src/dominio/dinero.ts` tiene `formatearImporte`, que da `-3,34 €` para negativos pero no pone `+` a los positivos.
- `src/ordenes/gasto-anotar.ts` ya resuelve la lectura del grupo y sus mensajes de error (`No existe un grupo…`, `… no se puede leer: …`).
- No hay pagos todavía: el fichero del grupo solo tiene `nombre`, `miembros` y `gastos`.

## Goals / Non-Goals

**Goals:**
- Cálculo de saldos como función pura en `src/dominio/`, probado con las reglas 8 y 9 y los escenarios de `docs/domain-model.md`.
- Orden de solo lectura que sigue el patrón de las otras (`Orden`, `leerArgumentos`, fila en la tabla de `src/cli.ts`).
- Dejar el cálculo listo para sumar los pagos cuando existan, sin tener que cambiar la orden.

**Non-Goals:**
- Registrar pagos o leerlos del fichero.
- Liquidación.
- Cambiar el formato de los ficheros de datos.

## Decisions

### `calcularSaldos(grupo)` en `src/dominio/saldo.ts`
Recibe un `GrupoConGastos` y devuelve `{ miembro, centimos }[]` ordenada de mayor a menor saldo y, a igual saldo, con `compararNombres` (regla 13). Empieza con un mapa a cero por miembro; por cada gasto suma `importeCentimos` al pagador y resta a cada participante su parte de `repartirIgual`. Como `repartirIgual` garantiza que las partes suman el importe, la suma total es cero por construcción (regla 9); el test lo comprueba igualmente.

- Alternativa: calcular dentro de la orden. Descartada: `ARCHITECTURE.md` pone las reglas en funciones puras del dominio, y la liquidación reutilizará este cálculo.
- Alternativa: devolver un `Map`. Descartada: una lista ordenada fija el orden de salida en el dominio y es más fácil de comparar en los tests.
- Cuando haya pagos, se amplía el tipo de entrada y el bucle (regla 8, segunda mitad); la firma para la orden no cambia.

### Orden de las líneas: de mayor a menor saldo, empates por regla 13
Primero a quien más le deben y al final quien más debe; a igual saldo, por orden alfabético sin mayúsculas ni tildes, con `compararNombres` de `src/dominio/gasto.ts`, que ya aplica la regla 13. El orden de `grupo.miembros` no influye. Así la salida es determinista aunque cambie el orden de creación.

- La ordenación vive en `calcularSaldos` (dominio) y no en la orden: es una regla de presentación de los saldos que la futura liquidación también aprovechará (acreedores primero), y se prueba con funciones puras.
- Alternativa: el orden de creación de los miembros. Descartada por decisión del usuario.

### Formato `Nombre: +6,66 €`
- Signo `+` explícito en positivos para distinguir "le deben" de "debe" de un vistazo, como en los escenarios de `docs/domain-model.md`; cero sin signo (`0,00 €`).
- Se añade `formatearSaldo(centimos)` en `src/dominio/dinero.ts`, que antepone `+` a `formatearImporte` cuando el valor es positivo. No se cambia `formatearImporte`, que usan los mensajes de `gasto anotar`.
- Sin línea de cabecera ni alineado en columnas: la petición pide una línea por miembro con nombre y saldo, y así la salida se puede procesar con herramientas de texto.

### Lectura del grupo y errores
Mismos mensajes que `gasto anotar` para `no-existe`, `ilegible` y excepción de lectura, y mismos mensajes de uso que `grupo crear` para falta/sobra de argumento. No se crea la carpeta de datos (`leerGrupo` no la crea). La función `detalle(error)` y el manejo de la lectura están hoy dentro de `gasto-anotar.ts`; para no duplicarlos, se mueve un `leerGrupoParaOrden(carpeta, nombre)` que devuelve el grupo o un `Resultado` de fallo a un módulo compartido de `src/ordenes/` (por ejemplo `src/ordenes/lectura.ts`), y `gasto anotar` pasa a usarlo sin cambiar sus mensajes.

- Alternativa: copiar el bloque en la orden nueva. Aceptable por tamaño, pero con dos órdenes que leen grupos (y más por venir) compensa compartirlo. Los tests existentes de `gasto anotar` protegen que el comportamiento no cambie.

### Registro en la CLI
Fila `{ palabras: ["saldos"], uso: 'saldos "<grupo>"', descripcion: "muestra el saldo de cada miembro del grupo" }` en `ORDENES`. Al ser de una sola palabra, `ordenEscrita` no necesita cambios.

## Risks / Trade-offs

- [El formato de salida queda como contrato de los tests y de quien lo procese] → Se fija en la spec; cualquier cambio posterior será explícito.
- [Al llegar los pagos el saldo cambiará de significado práctico] → La spec ya dice que, mientras no haya pagos, el saldo solo depende de los gastos; la feature de pagos modificará ese requisito.
- [Mover la lectura compartida toca `gasto anotar`] → Refactor sin cambio de mensajes, cubierto por sus tests actuales; si complica, se puede dejar duplicado.
