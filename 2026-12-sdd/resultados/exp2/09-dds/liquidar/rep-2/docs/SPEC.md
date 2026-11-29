# Spec: orden `liquidar`

Propone la **liquidación** de un grupo: la lista con el menor número de **pagos propuestos** que deja todos los saldos a cero (regla 10 de `docs/domain-model.md`). Calcularla no cambia nada: no se escribe ningún fichero.

Términos según `CONTEXT.md`: `Miembro`, `Saldo`, `Liquidación`, `Pago propuesto`. Nunca "usuario" ni "deuda".

## Uso

```text
pnpm cuentas liquidar "<grupo>"
```

- Un único argumento posicional: el nombre del grupo. Se resuelve como siempre, con `claveDeNombre`: `piso lavapies` encuentra `Piso Lavapiés`.
- No admite opciones. Se leen con `leerArgumentos(args, [])`, así que cualquier `--algo` es una opción desconocida.
- Fila en la tabla `ORDENES` de `src/cli.ts`:
  - palabras: `["liquidar"]`
  - uso: `liquidar "<grupo>"` (constante `USO_LIQUIDAR`)
  - descripción: `propone la lista más corta de pagos para dejar las cuentas a cero`

## Salida

Todas las salidas con `codigo: 0` salvo los errores, que tienen `codigo: 1`.

**Con pagos propuestos**: una línea por pago, separadas por `\n`, sin cabecera ni línea final vacía, en el orden del paso 5 de la liquidación (de mayor a menor importe):

```text
Bea paga 3,33 € a Ana
Carlos paga 3,33 € a Ana
```

Formato: `<quién paga> paga <importe> a <quién recibe>`. El importe sale de `formatearImporte` (`3,33 €`). Los nombres se escriben como están guardados en el grupo.

**Sin pagos** (todos los saldos a cero, incluido un grupo sin gastos), con `codigo: 0`:

```text
Las cuentas están a cero.
```

Exactamente ese texto: sin el nombre del grupo ni nada más.

**Errores** (`codigo: 1`):

| Caso | Mensaje |
|---|---|
| Sin argumentos | `Falta el nombre del grupo.` + uso |
| Más de un posicional (`liquidar Piso Lavapiés`) | `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.` + uso |
| Cualquier opción (`--miembros Ana`) | `Opción desconocida: --miembros` + uso |
| Grupo que no existe | `No existe un grupo con el nombre "<nombre normalizado>".` |
| Fichero ilegible | `El grupo "<nombre normalizado>" no se puede leer: <detalle>.` (p. ej. `no es JSON válido`) |
| Error del sistema al leer | `El grupo "<nombre tal cual>" no se puede leer: <mensaje del error>.` |

"+ uso" significa una segunda línea: `Uso: pnpm cuentas liquidar "<grupo>"`. Los errores de grupo no llevan línea de uso. El nombre normalizado es el de `normalizarNombre` (`"  Viaje "` → `Viaje`).

## Saldos

`calcularSaldos(grupo: GrupoConGastos): Saldo[]` en `src/dominio/saldo.ts`, con `Saldo = { miembro, centimos }`.

- Para cada gasto: el pagador suma el importe y cada participante resta su parte, calculada con `repartirIgual` (así los céntimos sobrantes van igual que al anotar).
- Devuelve un saldo por miembro, en el orden de `grupo.miembros`, también los que están a cero.
- **Decisión**: en el repo todavía no se pueden registrar pagos, así que los saldos salen solo de los gastos. Cuando existan, se suman aquí según la regla 8: quien paga sube su saldo y quien recibe lo baja.

## Liquidación

`liquidar(saldos: readonly Saldo[]): PagoPropuesto[]` en `src/dominio/liquidacion.ts`, con `PagoPropuesto = { paga, recibe, centimos }`. Función pura: no cambia los saldos que recibe.

### Por qué el algoritmo da el mínimo

Sean *n* los miembros con saldo distinto de cero. Si se pueden repartir en *k* bloques disjuntos que suman cero cada uno, bastan *n − k* pagos: cada bloque de *m* miembros se salda con *m − 1*. Y ninguna liquidación usa menos, porque los pagos forman un grafo cuyas componentes conexas son bloques de suma cero. El mínimo es, por tanto, *n − (máximo número de bloques de suma cero)*.

El método de "el que más debe paga al que más le deben" no basta: con Ana +5,00, Bea +3,00, Carlos −5,00 y Dani −3,00 propone 3 pagos, y el mínimo es 2 (Carlos → Ana, Dani → Bea).

### Pasos

1. Quitar los saldos a cero y ordenar el resto por nombre con `compararNombres` (sin mayúsculas ni tildes).
2. Si quedan como mucho `MAXIMO_PARA_MINIMO_EXACTO = 20`, partirlos en el mayor número de bloques de suma cero con programación dinámica sobre subconjuntos (máscaras de bits):
   - `suma[m]`: suma de los saldos del subconjunto `m`.
   - `mejor[m] = max_{i ∈ m} mejor[m sin i] + (suma[m] == 0 ? 1 : 0)`, con `mejor[0] = 0`. Se guarda en `quitado[m]` el `i` elegido (el de índice más bajo si hay empate, para que el resultado sea determinista).
   - Reconstrucción: desde la máscara completa, se quitan los miembros siguiendo `quitado`. Cada vez que la máscara restante suma cero, se cierra un bloque con los miembros quitados desde el último cierre.
   - Memoria: 2^20 entradas (`Float64Array` + dos `Int8Array`, unos 10 MB). Tiempo: unos 20 millones de pasos. Es aceptable.
3. Si quedan más de 20: **decisión**: un único bloque con todos. El resultado sigue dejando todo a cero, pero puede no ser mínimo. Se eligió esto en lugar de un error. Cambiarlo a error es un cambio pequeño si se prefiere.
4. Saldar cada bloque: en cada paso, ordenar sus miembros por saldo (y por nombre si empatan). El de saldo más negativo paga al de saldo más positivo `min(lo que debe, lo que le deben)`. Se repite hasta que no quede saldo negativo. Cada pago deja a cero al menos a uno de los dos y el último a los dos, así que un bloque de *m* miembros da como mucho *m − 1* pagos.
5. Ordenar todos los pagos de mayor a menor importe. Si dos pagos tienen el mismo importe, por orden alfabético de quien paga, con `compararNombres`. Si también coincide quien paga (un miembro que paga lo mismo a dos), por orden alfabético de quien recibe, para que el resultado sea siempre el mismo.

Todo en céntimos enteros (regla 1): ningún paso usa decimales.

## Capas

Según `ARCHITECTURE.md`:

- `src/dominio/saldo.ts` y `src/dominio/liquidacion.ts`: reglas, sin imports de Node.
- `src/ordenes/liquidar.ts`: lee los argumentos, carga el grupo, llama a `calcularSaldos` y a `liquidar`, y redacta la salida.
- `src/ordenes/cargar-grupo.ts`: `cargarGrupo(contexto, nombre)` devuelve `{ ok: true, grupo }` o `{ ok: false, resultado }` con los mensajes de grupo que no existe o ilegible. También exporta `detalle(error)`. Sale de la lectura que antes tenía `gasto anotar` dentro, y `gasto anotar` la usa ahora sin cambiar sus mensajes.
- `ARCHITECTURE.md` incluye `saldo.ts`, `liquidacion.ts` y `cargar-grupo.ts` en el esquema de capas.

## Casos límite

- Grupo sin gastos o con todos los saldos a cero: liquidación vacía y el mensaje `Las cuentas están a cero.`, con código 0.
- Pagos con el mismo importe: van por orden alfabético de quien paga y, si es el mismo, de quien recibe.
- Gasto que paga un miembro solo para sí mismo: ningún saldo cambia y no hay pagos.
- Céntimos sobrantes: los saldos salen de `repartirIgual`, así que la liquidación cuadra al céntimo (cena de 10,00 € de Ana: 3,33 € de Bea y 3,33 € de Carlos, aunque la parte de Ana sea 3,34 €).
- Parejas de saldos opuestos y bloques de más de dos miembros: se aprovechan para ahorrar pagos.
- Ningún pago propuesto es de cero céntimos ni de un miembro a sí mismo.
- Si se aplicaran los pagos propuestos, todos los saldos quedarían a cero y una liquidación nueva saldría vacía.
- Más de 20 miembros con saldo: pagos válidos, pero puede que no mínimos (ver la decisión del paso 3).
- La orden nunca escribe: el fichero del grupo queda igual, byte a byte.

## Pruebas

`pnpm typecheck` y `pnpm test`. Siempre con una carpeta temporal en `CUENTAS_DIR`.

`tests/liquidacion.test.ts` (dominio, funciones puras):

- `calcularSaldos`: cena de 10,00 € que paga Ana entre los tres → Ana +666, Bea −333, Carlos −333. Grupo sin gastos → todo a cero.
- `liquidar`:
  - saldos a cero → `[]`;
  - cena de Ana → Bea paga 333 a Ana y Carlos paga 333 a Ana, en ese orden (mismo importe: alfabético por quien paga);
  - orden por importe: Ana +100, Bea +500, Carlos −100, Dani −500 → primero Dani → Bea 500 y después Carlos → Ana 100, aunque Carlos vaya antes que Dani por orden alfabético;
  - mismo importe y mismo pagador: Ana −600, Bea +300, Carlos +300 → Ana paga 300 a Bea y después Ana paga 300 a Carlos;
  - Ana +500, Bea +300, Carlos −500, Dani −300 → exactamente 2 pagos: Carlos → Ana 500 y Dani → Bea 300;
  - bloques que no son parejas: Ana +600, Bea −400, Carlos −200, Dani +700, Eva −350, Fer −350 → 4 pagos que lo dejan todo a cero;
  - propiedad sobre 300 casos pseudoaleatorios (generador lineal congruente con semilla fija, de 2 a 8 miembros, saldos que suman cero): todos los pagos son enteros positivos entre miembros distintos, aplicarlos deja todo a cero, una liquidación nueva sale vacía y el número de pagos es igual al mínimo calculado por fuerza bruta (*n* menos el máximo de bloques disjuntos de suma cero);
  - no cambia los saldos que recibe;
  - con 20 miembros con saldo (10 parejas opuestas) sigue saliendo el mínimo exacto: 10 pagos.

`tests/liquidar.test.ts` (la orden, a través de `ejecutar`):

- cena de 10,00 € de Ana en Ana, Bea y Carlos → `"Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana"`, código 0;
- menor número de pagos con Ana, Bea, Carlos y Dani: Súper 10,00 € de Ana solo para Carlos, Gasolina 6,00 € de Bea para Dani, Pan 4,00 € de Carlos para Dani y Vino 4,00 € de Dani para Carlos → `"Carlos paga 10,00 € a Ana\nDani paga 6,00 € a Bea"`;
- grupo sin gastos, escrito `piso lavapies` → exactamente `Las cuentas están a cero.`, código 0;
- orden por importe en la salida: Ana, Bea, Carlos y Dani; Café 1,00 € de Ana solo para Carlos y Hotel 5,00 € de Bea solo para Dani → `"Dani paga 5,00 € a Bea\nCarlos paga 1,00 € a Ana"`;
- el fichero del grupo no cambia tras liquidar;
- grupo inexistente (`"  Viaje "`), fichero con `{` y los tres errores de uso de la tabla de arriba, con sus mensajes exactos;
- `liquidar "<grupo>"` aparece en la ayuda.

Prueba a mano:

```bash
export CUENTAS_DIR=$(mktemp -d)
pnpm cuentas grupo crear "Piso" --miembros Ana,Bea,Carlos
pnpm cuentas gasto anotar Piso Cena --importe 10 --pagador Ana
pnpm cuentas liquidar Piso
# Bea paga 3,33 € a Ana
# Carlos paga 3,33 € a Ana
```
