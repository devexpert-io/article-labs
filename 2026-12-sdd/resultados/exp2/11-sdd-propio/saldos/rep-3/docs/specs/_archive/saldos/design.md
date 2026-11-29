# Diseño: Ver los saldos de un grupo

## Arquitectura

Siguiendo `ARCHITECTURE.md` ("Añadir una orden"):

- `src/dominio/saldo.ts` (nuevo): función pura `calcularSaldos(grupo: GrupoConGastos): Saldo[]`, con `Saldo = { miembro: string; centimos: number }`. Para cada gasto suma `importeCentimos` al pagador y resta a cada participante su parte, calculada con `repartirIgual` de `src/dominio/gasto.ts`. Devuelve un saldo por cada miembro de `grupo.miembros` (también los que no aparecen en ningún gasto), ordenados de mayor a menor `centimos` y, con el mismo valor, con `compararNombres` de `src/dominio/gasto.ts`. No importa módulos de Node ni de otras capas.
- `src/dominio/dinero.ts` (modificado): nueva función pura `formatearSaldo(centimos: number): string`, que añade `+` delante de `formatearImporte` cuando el valor es positivo y lo deja tal cual si es cero o negativo (`666` → `"+6,66 €"`, `0` → `"0,00 €"`, `-333` → `"-3,33 €"`).
- `src/ordenes/saldos.ts` (nuevo): orden `saldos` del tipo `Orden`, con la constante `USO_SALDOS = 'saldos "<grupo>"'`. Lee los argumentos con `leerArgumentos(args, [])`, lee el grupo con `leerGrupo`, llama a `calcularSaldos` y redacta una línea `${miembro} ${formatearSaldo(centimos)}` por saldo, unidas con `\n`. No llama nunca a `guardarGrupo` ni a `guardarGrupoNuevo`.
- `src/cli.ts` (modificado): nueva fila en `ORDENES` con `palabras: ["saldos"]`, `uso: USO_SALDOS`, `descripcion: "muestra el saldo de cada miembro del grupo"` y `ejecutar: saldos`, después de la de `gasto anotar`.

## Librerías

No se añade ninguna. Solo TypeScript y la biblioteca estándar de Node; los tests usan `vitest`, que ya está en `devDependencies`.

## Datos

No cambia el formato de los ficheros. La orden solo lee el fichero del grupo con `leerGrupo`, que ya acepta ficheros sin el campo `gastos` (los lee con la lista vacía). Los saldos no se guardan.

## Seguridad y restricciones

- Todos los cálculos en céntimos enteros (regla 1); nunca se divide fuera de `repartirIgual`.
- La ruta del fichero sale de `leerGrupo` → `rutaDelGrupo` → `claveDeNombre`, así que el nombre escrito no puede apuntar fuera de la carpeta de datos.
- Los errores del usuario no son excepciones: la orden devuelve `codigo: 1` con el mensaje.
- Los tests usan una carpeta temporal en `CUENTAS_DIR` y prueban la CLI a través de `ejecutar`.

## Decisiones de implementación

- D1. Formato de línea `<nombre> <saldo>` separado por un espacio, sin columnas alineadas ni dos puntos (`Ana +6,66 €`) — Motivo: es el formato que dio el usuario y el de los ejemplos de `docs/domain-model.md` — Afecta a: R1, R2
- D2. Signo `+` en positivos, `-` en negativos y sin signo en cero, mediante `formatearSaldo` en `src/dominio/dinero.ts` — Motivo: respuesta del usuario; el cero no es ni positivo ni negativo. Va junto a `formatearImporte` porque es formateo de importes — Afecta a: R2
- D3. Orden de mayor a menor saldo y, en empate, `compararNombres` (regla 13); el orden se aplica en `calcularSaldos` — Motivo: respuesta del usuario; el orden es una regla, así que va en el dominio y se prueba con funciones puras — Afecta a: R3, R4
- D4. Sin cabecera: la salida son solo las líneas de los miembros — Motivo: el encargo pide "una línea por miembro"; el usuario dejó la decisión abierta y así la salida se puede procesar línea a línea — Afecta a: R1
- D5. El saldo se calcula solo con gastos; los pagos quedan fuera hasta que exista su feature, que ampliará `calcularSaldos` — Motivo: los pagos no existen en el código ni en los datos; el usuario dejó la decisión abierta — Afecta a: R1
- D6. Los mensajes de error del grupo son los mismos que en `gasto anotar`: `No existe un grupo con el nombre "<nombre normalizado>".`, `El grupo "<nombre normalizado>" no se puede leer: <detalle>.` y, si `leerGrupo` lanza, el mismo mensaje con el texto del error. Los de uso siguen el patrón de `grupo crear` (`Falta el nombre del grupo.`, `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.`) seguidos de `Uso: pnpm cuentas saldos "<grupo>"` — Motivo: coherencia con las órdenes existentes — Afecta a: R6, R7
- D7. Las funciones `detalle` y `falloDeUso` se definen localmente en `src/ordenes/saldos.ts`, igual que en las órdenes existentes; no se refactorizan las otras órdenes — Motivo: no ampliar el alcance — Afecta a: R6, R7
- D8. Tests nuevos: `tests/saldo.test.ts` para `calcularSaldos` y `formatearSaldo` (funciones puras) y `tests/saldos.test.ts` para la orden a través de `ejecutar`, con el mismo patrón de carpeta temporal que `tests/gasto-anotar.test.ts` — Motivo: convenciones de `AGENTS.md` — Afecta a: R1–R9
