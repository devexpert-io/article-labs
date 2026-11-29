# Diseño: Liquidar las cuentas de un grupo

## Arquitectura

Se sigue `ARCHITECTURE.md` y el procedimiento de su sección "Añadir una orden".

- `src/dominio/saldo.ts` (nuevo): `calcularSaldos(grupo: GrupoConGastos): Saldo[]`, con `Saldo = { miembro: string; centimos: number }`. Devuelve un saldo por miembro, en el orden de `grupo.miembros`, sumando el importe de cada gasto a su pagador y restando a cada participante su parte de `repartirIgual`. Es una función pura y solo importa de `src/dominio/`.
- `src/dominio/liquidacion.ts` (nuevo): `liquidar(saldos: readonly Saldo[]): Liquidacion`, con `PagoPropuesto = { paga: string; recibe: string; centimos: number }` y `Liquidacion = { ok: true; pagos: PagoPropuesto[] } | { ok: false; error: string }`. Es una función pura, devuelve los pagos propuestos ya ordenados y exporta `MAXIMO_DE_MIEMBROS_CON_SALDO = 16`.
- `src/ordenes/liquidar.ts` (nuevo): la orden `liquidar`, del tipo `Orden`, y `USO_LIQUIDAR = 'liquidar "<grupo>"'`. Hace esto:
  1. Lee los argumentos con `leerArgumentos(args, [])`.
  2. Lee el grupo con `leerGrupo` y llama a `calcularSaldos` y a `liquidar`.
  3. Redacta las líneas con `formatearImporte`.
  4. No llama a `guardarGrupo` ni a `guardarGrupoNuevo`.
- `src/cli.ts`: una fila nueva en `ORDENES` con `palabras: ["liquidar"]`, `uso: USO_LIQUIDAR` y `descripcion: "propone los pagos que dejan las cuentas a cero"`.

## Librerías

No se añade ninguna. Solo TypeScript y la biblioteca estándar de Node, como pide `AGENTS.md`.

## Datos

No cambia el formato de los ficheros. La orden solo lee el fichero del grupo con `leerGrupo`, así que acepta los ficheros sin `gastos` (se leen con la lista vacía). Los saldos y la liquidación no se guardan (`docs/domain-model.md`, "Core Concepts").

## Seguridad y restricciones

- Todos los importes se calculan en céntimos enteros (regla 1). En ningún paso se usan decimales.
- La ruta del fichero sale de `leerGrupo`, que usa `claveDeNombre`, así que ningún nombre puede apuntar fuera de la carpeta de datos.
- Si más de 16 miembros tienen saldo distinto de cero, no se calcula nada: así el tiempo de cálculo queda acotado (R8).
- Los errores del usuario no son excepciones: la orden devuelve `codigo: 1` con un mensaje. Las excepciones del sistema al leer se convierten en `El grupo "<nombre>" no se puede leer: <detalle>.`, igual que en `gasto anotar`.

## Decisiones de implementación

- D1. El saldo solo cuenta los gastos (pagado en gastos menos partes). Los pagos quedan fuera porque el grupo todavía no los guarda. — Motivo: el usuario delegó la decisión. El modelo de datos actual (`ARCHITECTURE.md`, "Datos") no tiene pagos. — Afecta a: R1
- D2. Cálculo exacto con programación dinámica sobre subconjuntos. — Motivo: el usuario exige el menor número de pagos de verdad y acepta probar combinaciones porque los grupos son pequeños. — Afecta a: R2
  1. Se quedan los miembros con saldo distinto de cero, ordenados con `compararNombres` (regla 13): son n.
  2. Para cada máscara de bits de esos miembros, `mejor[mascara]` es el máximo de `mejor[mascara sin i]` sobre los i de la máscara, más 1 si la suma de saldos de la máscara es 0. `mejor[0] = 0`.
  3. El número mínimo de pagos es `n - mejor[todos]`.
- D3. Los subgrupos se reconstruyen de forma determinista. — Motivo: hacer que la salida sea reproducible y se pueda probar con valores exactos. — Afecta a: R2, R3
  1. Se parte de la máscara completa y en cada paso se quita el miembro de menor índice (el primero alfabéticamente) que cumpla `mejor[mascara sin i] + (suma(mascara) === 0 ? 1 : 0) === mejor[mascara]`.
  2. Las máscaras de suma cero que se recorren cortan la secuencia de miembros quitados en subgrupos. Cada subgrupo suma cero.
- D4. Dentro de cada subgrupo, el miembro con el saldo más negativo paga al que tiene el más positivo el menor de los dos valores absolutos, hasta que todos quedan a cero. Los empates de saldo se deshacen con `compararNombres`. — Motivo: en un subgrupo que suma cero esto da como mucho k−1 pagos para k miembros, así que el total es como mucho `n - mejor[todos]`, que es el mínimo. El usuario delegó el resto del desempate. — Afecta a: R2
- D5. `liquidar` devuelve los pagos propuestos ordenados por `centimos` de mayor a menor, después por `paga` con `compararNombres` y después por `recibe` con `compararNombres`. — Motivo: el usuario fija el orden por importe y después por quien paga. El tercer criterio lo decide el diseño por delegación. — Afecta a: R3
- D6. Si la lista de pagos propuestos está vacía, la orden devuelve exactamente `Las cuentas están a cero.` con código 0. Si no, devuelve las líneas `${paga} paga ${formatearImporte(centimos)} a ${recibe}` unidas con `\n` y sin cabecera. — Motivo: lo pide el usuario. — Afecta a: R3, R4
- D7. Si hay más de `MAXIMO_DE_MIEMBROS_CON_SALDO` (16) miembros con saldo distinto de cero, `liquidar` devuelve `{ ok: false, error: "La liquidación no se puede calcular con más de 16 miembros con saldo distinto de cero." }` y la orden lo muestra con código 1. — Motivo: el usuario delegó el límite. Con 16, la tabla tiene 65 536 entradas y el cálculo es instantáneo. — Afecta a: R8
- D8. Los mensajes de error siguen a `gasto anotar` y `grupo crear`. — Motivo: el usuario fija el del grupo inexistente y delega los demás. Se copian los de las órdenes existentes para que sean coherentes. — Afecta a: R6, R7
  - Grupo inexistente: `No existe un grupo con el nombre "${normalizarNombre(nombre)}".`
  - Fichero ilegible: `El grupo "${normalizarNombre(nombre)}" no se puede leer: ${detalle}.`
  - Errores de uso (`Falta el nombre del grupo.`, `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.`, el error de `leerArgumentos`): el mensaje y después `\nUso: pnpm cuentas liquidar "<grupo>"`.
