# Diseño: Liquidar las cuentas de un grupo

## Arquitectura

Sigue las capas de `ARCHITECTURE.md`. Ninguna capa importa de otra que tenga por encima.

- `src/dominio/saldo.ts` (nuevo): `calcularSaldos(grupo: GrupoConGastos): Saldo[]`, con `Saldo = { miembro: string; centimos: number }`. Devuelve un saldo por cada miembro, en el orden de `grupo.miembros`. Suma el importe de cada gasto a su pagador y resta a cada participante la parte que le da `repartirIgual` (`src/dominio/gasto.ts`). Es una función pura.
- `src/dominio/liquidacion.ts` (nuevo): `liquidar(saldos: readonly Saldo[]): Liquidacion`, con `PagoPropuesto = { paga: string; recibe: string; centimos: number }` y `Liquidacion = { ok: true; pagos: PagoPropuesto[] } | { ok: false; error: string }`. Es una función pura, sin módulos de Node. Exporta además la constante `MAXIMO_DE_MIEMBROS_CON_SALDO = 20`.
- `src/ordenes/liquidar.ts` (nuevo): la orden `liquidar`, del tipo `Orden`. Exporta `USO_LIQUIDAR = 'liquidar "<grupo>"'`. Hace lo siguiente:
  1. Lee los argumentos con `leerArgumentos(args, [])`.
  2. Lee el grupo con `leerGrupo` y trata `no-existe`, `ilegible` y las excepciones igual que `src/ordenes/gasto-anotar.ts`.
  3. Llama a `calcularSaldos` y a `liquidar`.
  4. Redacta las líneas con `formatearImporte`.
  
  No llama a `guardarGrupo` ni a `guardarGrupoNuevo`.
- `src/cli.ts`: añade una fila a `ORDENES` con `palabras: ["liquidar"]`, `uso: USO_LIQUIDAR`, `descripcion: "propone los pagos que dejan las cuentas a cero"` y `ejecutar: liquidar`.
- `ARCHITECTURE.md`: en la lista de `src/dominio/` se añaden `saldo.ts` (saldos) y `liquidacion.ts` (liquidación).

## Librerías

No se añade ninguna. Solo TypeScript y la biblioteca estándar, como pide `AGENTS.md`.

## Datos

No cambia el formato de los ficheros. La orden solo lee el fichero del grupo con `leerGrupo` y nunca escribe. Los saldos y la liquidación no se guardan (`docs/domain-model.md`, "Core Concepts"). Los ficheros sin `gastos` se leen con la lista vacía, como ya hace `leerGrupo`, y su liquidación sale vacía.

## Seguridad y restricciones

- Todos los importes van en céntimos enteros. Solo se formatean a euros al redactar la salida (regla 1).
- La ruta del fichero sale de `claveDeNombre` dentro de `leerGrupo`. La orden no construye rutas.
- El algoritmo exacto es exponencial en el número de miembros con saldo distinto de cero. Con más de 20, `liquidar` devuelve un error en lugar de calcular. Con 20 son unos 2^20 subconjuntos, del orden de un segundo como mucho.
- Los errores del usuario no son excepciones. La orden devuelve `codigo: 1` con el mensaje.

## Decisiones de implementación

- D1. El saldo de un miembro es la suma de los importes de los gastos que pagó menos la suma de sus partes, con las partes de `repartirIgual`. No hay pagos registrados que sumar porque el grupo aún no los guarda. — Motivo: regla 8 y alcance de la spec (respuesta 5 del usuario). — Afecta a: R1
- D2. El mínimo exacto se calcula así:
  1. Se descartan los miembros con saldo cero.
  2. Se ordenan los demás con `compararNombres` y se numeran de 0 a n-1. El bit i de una máscara representa al miembro i.
  3. Se calcula `suma[máscara]` y `dp[máscara]` para todas las máscaras: `dp[máscara]` es el mayor número de subgrupos de suma cero en que se puede dividir esa máscara. Su valor es `max_i dp[máscara sin i]`, más 1 si `suma[máscara] === 0`.
  4. El número de pagos propuestos es `n - dp[todos]`.

  — Motivo: regla 10 y respuesta 1 del usuario (mínimo exacto, probando combinaciones). — Afecta a: R3
- D3. Para elegir entre varias liquidaciones igual de cortas, la partición se reconstruye así. Se toma el primer miembro pendiente en orden alfabético. Entre las máscaras de los pendientes que lo contienen, suman cero y cumplen `dp[resto] === dp[pendientes] - 1`, se elige la de menos miembros y, si empatan, la de menor valor numérico. Se repite con el resto. — Motivo: la elección queda a criterio del diseño (respuesta 2 del usuario), y así no depende del orden de los gastos ni de los miembros en el fichero. — Afecta a: R5
- D4. Dentro de cada subgrupo, el miembro con el saldo más negativo paga al que tiene el saldo más positivo el menor de los dos valores absolutos, y se repite hasta dejar el subgrupo a cero. Los empates se deciden por `compararNombres`. Como el subgrupo no contiene otro subgrupo de suma cero, salen exactamente k-1 pagos propuestos para k miembros. — Motivo: completa D2 sin perder el mínimo. — Afecta a: R3, R5
- D5. Los pagos propuestos se ordenan por `centimos` de mayor a menor, después por `compararNombres(paga)` y por último por `compararNombres(recibe)`. — Motivo: respuesta 2 del usuario. El último criterio deja el orden totalmente definido. — Afecta a: R4, R5
- D6. La salida es una línea por pago propuesto, `${paga} paga ${formatearImporte(centimos)} a ${recibe}`, unidas con `\n`, sin cabecera. Si no hay ningún pago propuesto, la salida es exactamente `Las cuentas están a cero.`, con código 0. — Motivo: el formato lo pide el encargo, el mensaje lo dio el usuario en la respuesta 3, y quitar la cabecera es la decisión que dejó a criterio del diseño (respuesta 4). — Afecta a: R2, R6
- D7. Con más de `MAXIMO_DE_MIEMBROS_CON_SALDO` (20) miembros con saldo distinto de cero, `liquidar` devuelve `{ ok: false }`. La orden compone el mensaje `No se puede liquidar "<grupo>": tiene <n> miembros con saldo distinto de cero y el máximo es 20.` con el nombre guardado del grupo. Para eso el dominio devuelve el error con el número de miembros, y la orden le añade el nombre. — Motivo: el límite quedó a criterio del diseño (respuesta 1 del usuario) y los grupos son pequeños. — Afecta a: R9
- D8. Los mensajes de error de uso y de lectura copian el patrón de `gasto-anotar.ts`: `falloDeUso` añade `\nUso: pnpm cuentas liquidar "<grupo>"`, y el nombre del grupo que no existe se muestra con `normalizarNombre`. — Motivo: coherencia con las órdenes existentes. — Afecta a: R8
- D9. La orden no escribe nada, ni siquiera crea la carpeta de datos. — Motivo: regla 10 ("calcularla no cambia nada") y respuesta 5 del usuario. — Afecta a: R7
