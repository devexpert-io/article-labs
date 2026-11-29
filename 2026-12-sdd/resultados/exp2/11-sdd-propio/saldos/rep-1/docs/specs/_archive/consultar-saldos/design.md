# Diseño: Consultar saldos

## Arquitectura

Siguiendo `ARCHITECTURE.md` ("Añadir una orden"):

- `src/dominio/saldo.ts` (nuevo): reglas 8, 9 y 13 en funciones puras. No importa módulos de Node ni de otras capas.
  - `interface Saldo { miembro: string; centimos: number }`.
  - `calcularSaldos(grupo: GrupoConGastos): Saldo[]`: un saldo por miembro del grupo. Por cada gasto, suma `importeCentimos` al pagador y resta a cada participante su parte de `repartirIgual` (`src/dominio/gasto.ts`). Devuelve los saldos ya ordenados de mayor a menor `centimos` y, si hay empate, con `compararNombres` (`src/dominio/gasto.ts`).
- `src/dominio/dinero.ts` (modificado): nueva función `formatearSaldo(centimos)`. Antepone `+` a `formatearImporte(centimos)` si `centimos > 0`; si no, devuelve `formatearImporte(centimos)` tal cual (`-3,33 €` o `0,00 €`). `formatearImporte` no cambia.
- `src/ordenes/saldos.ts` (nuevo): la orden `saldos`, del tipo `Orden`. Exporta `USO_SALDOS = 'saldos "<grupo>"'`. Lee los argumentos con `leerArgumentos(args, [])`, lee el grupo con `leerGrupo`, llama a `calcularSaldos` y redacta la salida. No llama a `guardarGrupo` ni a `guardarGrupoNuevo`.
- `src/cli.ts` (modificado): nueva fila de la tabla `ORDENES` con `palabras: ["saldos"]`, `uso: USO_SALDOS`, `descripcion: "muestra el saldo de cada miembro del grupo"` y `ejecutar: saldos`.
- `src/almacen.ts`: no cambia.

## Librerías

No se añade ninguna. Solo TypeScript y la biblioteca estándar de Node, como pide `AGENTS.md`. Los tests usan `vitest`, que ya está en `devDependencies`.

## Datos

Sin cambios en el formato de los ficheros. La orden solo lee el fichero del grupo con `leerGrupo`, que ya trata como lista vacía un fichero sin `gastos`. El saldo no se guarda (`docs/domain-model.md`: "Saldo: se calcula... No se guarda").

## Seguridad y restricciones

- Todos los cálculos van en céntimos enteros (regla 1). Las partes salen de `repartirIgual`, así que suman exactamente el importe (regla 5) y los saldos suman cero (regla 9).
- La ruta del fichero sale de `rutaDelGrupo`/`claveDeNombre` dentro de `leerGrupo`, nunca del texto escrito tal cual.
- Un error del usuario no lanza excepción: la orden devuelve `codigo: 1` con el mensaje. Si `leerGrupo` lanza un error del sistema, se captura y se devuelve `El grupo "<nombre>" no se puede leer: <detalle>.` con código 1, igual que en `gasto anotar`.
- La orden no escribe en la carpeta de datos (R10).

## Decisiones de implementación

- D1. El saldo solo tiene en cuenta los gastos. La feature de pagos ampliará `calcularSaldos` con la parte de pagos de la regla 8 — Motivo: hoy no existen pagos en el modelo de datos, y el usuario dejó la decisión en nuestras manos — Afecta a: R1, R5.
- D2. La salida es una cabecera `Saldos de "<grupo.nombre>":` y, por cada saldo, `"  " + miembro.padEnd(anchoNombres) + "  " + formatearSaldo(centimos).padStart(anchoSaldos)`. `anchoNombres` es la longitud del nombre más largo y `anchoSaldos` la del saldo formateado más ancho. Las líneas se unen con `\n`, sin salto final, como en las demás órdenes — Motivo: el usuario dejó en nuestras manos la cabecera y las columnas; con la cabecera se ve el nombre del grupo tal como está guardado (R6) y con las columnas los saldos se comparan de un vistazo — Afecta a: R1, R2, R3, R4, R6.
- D3. Signo: `+` en los positivos, `-` en los negativos y nada en el cero, con `formatearSaldo` en `dinero.ts` — Motivo: decisión del usuario; el formateo de importes vive en `dinero.ts` — Afecta a: R2.
- D4. Orden: `centimos` descendente y, si hay empate, `compararNombres` (sin mayúsculas ni tildes, regla 13). La ordenación va en `calcularSaldos`, en el dominio — Motivo: decisión del usuario; es una regla del dominio, no de presentación — Afecta a: R3, R4.
- D5. Los mensajes de error repiten los de `gasto anotar` y `grupo crear`: `Falta el nombre del grupo.`, `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.`, `Opción desconocida: --<x>` (de `leerArgumentos`), todos seguidos de `\nUso: pnpm cuentas saldos "<grupo>"`. También `No existe un grupo con el nombre "<normalizarNombre(nombre)>".` y `El grupo "<normalizarNombre(nombre)>" no se puede leer: <detalle>.`. No se refactoriza `gasto-anotar.ts` para compartir código — Motivo: coherencia con las órdenes que ya existen, sin tocar código que esta feature no necesita — Afecta a: R7, R8, R9.
- D6. Los tests de dominio van en `tests/saldo.test.ts` (y `formatearSaldo` en `tests/dinero.test.ts`). Los de la orden van en `tests/saldos.test.ts`, a través de `ejecutar` y con una carpeta temporal en `CUENTAS_DIR`, como `tests/gasto-anotar.test.ts`. La ayuda se prueba en `tests/cli.test.ts` — Motivo: convenciones de `AGENTS.md` y de los tests que ya existen — Afecta a: R1–R11.
