# Diseño: Liquidar las cuentas de un grupo

## Arquitectura

Se sigue `ARCHITECTURE.md` (dominio puro ← orden ← `cli.ts`):

- `src/dominio/saldo.ts` (nuevo): `calcularSaldos(grupo: GrupoConGastos): Saldo[]`, con `Saldo = { miembro: string; centimos: number }`. Devuelve un saldo por miembro, en el orden de `grupo.miembros`. Usa `repartirIgual` de `gasto.ts`.
- `src/dominio/liquidacion.ts` (nuevo): `liquidar(saldos: readonly Saldo[]): Liquidacion`, con `Liquidacion = { ok: true; pagos: PagoPropuesto[] } | { ok: false; error: string }` y `PagoPropuesto = { paga: string; recibe: string; centimos: number }`. Devuelve los pagos propuestos ya ordenados (R3). También exporta `MAXIMO_DE_MIEMBROS_CON_SALDO = 20`.
- `src/ordenes/liquidar.ts` (nuevo): la orden `liquidar`. Exporta `USO_LIQUIDAR = 'liquidar "<grupo>"'` y `liquidar: Orden`. Lee los argumentos con `leerArgumentos(args, [])`, lee el grupo con `leerGrupo`, llama a `calcularSaldos` y a `liquidar`, y redacta las líneas con `formatearImporte`. No llama a `guardarGrupo` ni a `guardarGrupoNuevo`.
- `src/cli.ts`: una fila nueva en `ORDENES`, después de `gasto anotar`, con `palabras: ["liquidar"]`, `uso: USO_LIQUIDAR`, `descripcion: "propone los pagos que dejan las cuentas a cero"`.
- `ARCHITECTURE.md`: añadir `saldo.ts` y `liquidacion.ts` a la lista de ficheros de `src/dominio/`.

## Librerías

No se añade ninguna. Solo TypeScript y la biblioteca estándar de Node, como pide `AGENTS.md`.

## Datos

No hay cambios en el formato de los datos. La orden solo lee el fichero del grupo con `leerGrupo` (que ya acepta ficheros sin `gastos`) y no escribe nada. Como todavía no hay pagos registrados, el saldo solo usa los gastos. Cuando exista la feature de registrar pagos, ampliará `calcularSaldos`.

## Seguridad y restricciones

- Todo se calcula en céntimos enteros, sin decimales (regla 1).
- La ruta del grupo sale de `leerGrupo` (y por tanto de `claveDeNombre`), nunca del texto del usuario tal cual.
- El algoritmo exacto recorre los 2^n subconjuntos de los n miembros con saldo distinto de cero. Con n ≤ 20 son como mucho 1 048 576 subconjuntos, que se calculan en una fracción de segundo. Si n > 20, `liquidar` devuelve el error de R7 y no calcula nada.
- Los errores del usuario no son excepciones: la orden devuelve `codigo: 1`. Los errores del sistema al leer se tratan igual que en `gasto anotar`: `El grupo "<nombre>" no se puede leer: <detalle>.`

## Decisiones de implementación

- D1. El saldo de cada miembro es la suma de los `importeCentimos` de los gastos que pagó menos la suma de sus partes según `repartirIgual(gasto.importeCentimos, gasto.participantes)`. — Motivo: reglas 4 y 8; las partes no se guardan y se recalculan con `repartirIgual` (`ARCHITECTURE.md`). — Afecta a: R1
- D2. `liquidar` se queda solo con los saldos distintos de cero y los ordena con `compararNombres`. Si son 0, devuelve `pagos: []`. Si son más de `MAXIMO_DE_MIEMBROS_CON_SALDO`, devuelve `{ ok: false, error: "No se puede calcular la liquidación: hay <n> miembros con saldo distinto de cero y el máximo es 20." }`. — Motivo: el usuario delegó el límite; fallar con claridad es mejor que proponer una lista que no sea la más corta (regla 10). — Afecta a: R4, R7
- D3. El mínimo exacto se calcula con programación dinámica sobre subconjuntos. Llamamos `i` al índice de cada miembro en la lista ordenada de D2 y `m` a cada subconjunto, escrito como máscara de bits. `suma[m]` es la suma de los saldos de `m`. `grupos[0] = 0`, y para cada `m > 0`, `grupos[m] = max(grupos[m sin i] para cada i de m) + (suma[m] === 0 ? 1 : 0)`. `grupos[todos]` es el mayor número k de subconjuntos disjuntos que suman cero, y el mínimo de pagos propuestos es n − k. Las sumas se guardan en un `Float64Array` (enteros exactos hasta 2^53) y `grupos` en un `Uint8Array`. — Motivo: el usuario pidió el mínimo exacto probando combinaciones; es el método estándar para el problema, y en un subconjunto de m miembros que suma cero bastan m − 1 pagos. — Afecta a: R2
- D4. Para reconstruir los subconjuntos se parte de `m = todos` y se repite hasta `m = 0`: se quita el miembro `i` de menor índice (orden alfabético) para el que `grupos[m sin i]` es el máximo. Cada vez que el `m` restante (incluido el inicial) tiene `suma[m] === 0`, se cierra un subconjunto. Ese subconjunto lo forman los miembros quitados desde ese `m` hasta llegar al siguiente `m` con suma cero, o hasta `m = 0`. — Motivo: hace la salida determinista y comprobable con tests. — Afecta a: R2, R3
- D5. Dentro de cada subconjunto, mientras queden saldos distintos de cero, el miembro que más debe (saldo más negativo) paga al miembro al que más le deben (saldo más positivo) el menor de los dos valores absolutos. Los empates se resuelven por orden alfabético (`compararNombres`). Así cada pago deja a cero al menos un saldo, y el último deja dos, de modo que un subconjunto de m miembros genera como mucho m − 1 pagos. — Motivo: el usuario delegó cómo emparejar; este criterio es sencillo, determinista y no añade pagos al mínimo de D3. — Afecta a: R2
- D6. Los pagos propuestos se ordenan por `centimos` de mayor a menor, después por `compararNombres(paga)` y después por `compararNombres(recibe)`. — Motivo: orden pedido por el usuario; el último criterio solo hace el orden total. — Afecta a: R3
- D7. Salida de la orden: sin cabecera, una línea por pago `${paga} paga ${formatearImporte(centimos)} a ${recibe}`, unidas con `"\n"`. Si no hay pagos, exactamente `Las cuentas están a cero.`. En los dos casos el código es 0. — Motivo: el formato de línea y el mensaje de cuentas a cero los fijó el usuario; la cabecera se delegó y se omite para que la salida sea solo la lista pedida. — Afecta a: R2, R4
- D8. Los mensajes de error de la orden copian los de `gasto anotar`: `Falta el nombre del grupo.`, `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.`, `No existe un grupo con el nombre "<nombre normalizado>".` y `El grupo "<nombre normalizado>" no se puede leer: <detalle>.`. Los errores de uso (incluidos los de `leerArgumentos`) añaden `\nUso: pnpm cuentas liquidar "<grupo>"`. — Motivo: coherencia con las órdenes existentes. — Afecta a: R6
- D9. La orden no llama a ninguna función de escritura del almacén. — Motivo: regla 10, la liquidación no se guarda. — Afecta a: R5
- D10. Se deja fuera la orden de saldos y el registro de pagos. — Motivo: el usuario delegó la decisión; son features independientes y esta solo necesita el cálculo del saldo en el dominio. — Afecta a: R1
- D11. Tests: `tests/saldo.test.ts` y `tests/liquidacion.test.ts` prueban las funciones puras (R1, R2, R3, R7, incluida la propiedad de que, aplicados los pagos propuestos, todos los saldos quedan a cero y hay n − k pagos). `tests/liquidar.test.ts` prueba la orden a través de `ejecutar`, con una carpeta temporal en `CUENTAS_DIR` (R2–R8), siguiendo el patrón de `tests/gasto-anotar.test.ts`. — Motivo: convenciones de `AGENTS.md`. — Afecta a: R1–R8
