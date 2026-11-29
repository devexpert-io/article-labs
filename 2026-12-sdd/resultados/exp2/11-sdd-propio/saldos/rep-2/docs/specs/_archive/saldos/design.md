# Diseño: Saldos de un grupo

## Arquitectura

Sigue las capas de `ARCHITECTURE.md` y los pasos de "Añadir una orden":

- `src/dominio/saldo.ts` (nuevo): función pura `calcularSaldos(grupo: GrupoConGastos): Saldo[]`, con `Saldo = { miembro: string; centimos: number }`. Para cada miembro suma lo que ha pagado en gastos y resta sus partes, calculadas con `repartirIgual` de `src/dominio/gasto.ts`. Devuelve los saldos ya ordenados: de mayor a menor céntimos y, si empatan, con `compararNombres` (regla 13). No importa módulos de Node ni de otras capas.
- `src/dominio/dinero.ts` (se modifica): función pura `formatearSaldo(centimos: number): string`. Pone `+` delante de los positivos y usa `formatearImporte` para el resto: `666 → "+6,66 €"`, `-333 → "-3,33 €"` y `0 → "0,00 €"`.
- `src/ordenes/saldos.ts` (nuevo): orden `saldos` del tipo `Orden` y la constante `USO_SALDOS = 'saldos "<grupo>"'`. Lee los argumentos con `leerArgumentos(args, [])`, lee el grupo con `leerGrupo`, llama a `calcularSaldos` y redacta la salida. No contiene reglas de dominio.
- `src/cli.ts` (se modifica): nueva fila en `ORDENES` con `palabras: ["saldos"]`, `uso: USO_SALDOS` y `descripcion: "muestra el saldo de cada miembro del grupo"`, después de `gasto anotar`.

## Librerías

No se añade ninguna. Solo TypeScript y la biblioteca estándar de Node, como ya usa el repositorio.

## Datos

No cambia el formato de los ficheros. La orden solo lee mediante `leerGrupo`, que ya acepta ficheros sin `gastos` (los lee con la lista vacía y todos los saldos salen a cero). No se llama a `guardarGrupo` ni a `guardarGrupoNuevo`.

## Seguridad y restricciones

- Todos los importes se calculan en céntimos enteros (regla 1). La única conversión a euros es la de `formatearSaldo`, al redactar la salida.
- La ruta del fichero sale de `leerGrupo` y `rutaDelGrupo`, que usan `claveDeNombre`. El nombre que escribe el usuario no se usa tal cual.
- Los errores del usuario se devuelven con `codigo: 1` y un mensaje, nunca como excepción. Los errores del sistema al leer se capturan como en `gasto anotar`: `El grupo "<nombre>" no se puede leer: <detalle>.`

## Decisiones de implementación

- D1. El saldo se calcula solo con los gastos: lo pagado menos las partes. No se lee ningún campo `pagos`, porque hoy no existe en los datos ni en `leerGrupo`. La feature de pagos ampliará `calcularSaldos`. — Motivo: el usuario delegó la decisión, y leer un formato que no existe sería inventarlo. — Afecta a: R1, R4
- D2. Salida: la cabecera `Saldos de "<nombre guardado>":` y después una línea por miembro, `  <Miembro>: <saldo>`, con dos espacios de sangría y sin alinear columnas. Las líneas se unen con `\n`, sin salto final, como el resto de órdenes. — Motivo: el usuario delegó la cabecera y el formato salvo el signo, y así la salida es fácil de leer y de comprobar en los tests. — Afecta a: R1, R2, R5
- D3. Signo: `+` para los positivos, `-` para los negativos y nada para el cero, con `formatearSaldo` en `src/dominio/dinero.ts`, junto a `formatearImporte`. — Motivo: lo pidió el usuario, y el formateo de importes ya vive en `dinero.ts`. — Afecta a: R2
- D4. Orden: de mayor a menor céntimos. Si empatan, `compararNombres` de `src/dominio/gasto.ts`, que ya aplica la regla 13. El orden lo decide `calcularSaldos`, no la orden de la CLI. — Motivo: lo pidió el usuario, y ordenar es una regla de presentación del dominio que se prueba sin la CLI. — Afecta a: R3
- D5. Los errores de uso y de lectura copian los textos y la estructura de `gasto anotar` y `grupo crear`: `Falta el nombre del grupo.`, `Sobra el argumento "<x>". Si el nombre tiene espacios, escríbelo entre comillas.`, `Opción desconocida: --<x>` (de `leerArgumentos`), cada uno seguido de `\nUso: pnpm cuentas saldos "<grupo>"`. También `No existe un grupo con el nombre "<nombre normalizado>".` y `El grupo "<nombre normalizado>" no se puede leer: <detalle>.` — Motivo: coherencia con las órdenes que ya existen. — Afecta a: R6, R7
- D6. Tests: `tests/saldo.test.ts` para `calcularSaldos` (R1, R3 y R4), `tests/dinero.test.ts` amplía las pruebas con `formatearSaldo` (R2) y `tests/saldos.test.ts` prueba la orden a través de `ejecutar` con una carpeta temporal en `CUENTAS_DIR` (R1–R9). — Motivo: `AGENTS.md` y `ARCHITECTURE.md`. — Afecta a: R1–R9
