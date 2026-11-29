# Spec: orden `saldos`

Muestra el saldo de cada miembro de un grupo, una línea por miembro con su nombre y su saldo.

```bash
pnpm cuentas saldos "Piso Lavapiés"
```

```text
Ana: +6,66 €
Bea: -3,33 €
Carlos: -3,33 €
```

Términos según `CONTEXT.md`, reglas según `docs/domain-model.md` y capas según `ARCHITECTURE.md`.

## Comportamiento

### Uso

- Uso: `saldos "<grupo>"`. Descripción en la ayuda: `muestra el saldo de cada miembro del grupo`.
- Es una orden de una sola palabra (`palabras: ["saldos"]`) y va como tercera fila de la tabla `ORDENES` de `src/cli.ts`, después de `gasto anotar`. La ayuda sale de esa tabla.
- Tiene un solo argumento posicional, el nombre del grupo, y no acepta ninguna opción: `leerArgumentos(args, [])`.

### Cálculo del saldo (reglas 8 y 9)

- El saldo de un miembro es lo que ha pagado en gastos menos la suma de sus partes en todos los gastos en los que participa.
- Las partes se calculan con `repartirIgual(importeCentimos, participantes)` de `src/dominio/gasto.ts`, la misma función que usa `gasto anotar`. Así los céntimos sobrantes van a los mismos participantes (reglas 4, 5 y 13). Las partes no se guardan: se recalculan cada vez.
- Todo se calcula en céntimos enteros (regla 1).
- Los saldos suman siempre cero, porque las partes de cada gasto suman su importe.
- Un miembro que no ha pagado ni participado en ningún gasto tiene saldo 0.
- El saldo no se guarda en ningún sitio: se calcula cada vez y la orden no escribe nada.

### Salida

- Si va bien: `codigo: 0` y una línea por miembro, `<miembro>: <saldo>`, separadas por `\n`, sin cabecera y sin salto de línea al final.
- Los miembros salen de mayor a menor saldo: primero aquel a quien más le deben y al final quien más debe.
- Si dos miembros tienen el mismo saldo, van por orden alfabético sin distinguir mayúsculas ni tildes, como en la regla 13: "Ángel" antes que "Bea" y "carlos" después. Es la comparación de `compararNombres` de `src/dominio/gasto.ts`.
- El orden en que se crearon los miembros del grupo no cuenta. Un grupo sin gastos sale entero por orden alfabético, porque todos los saldos son cero.
- El nombre del miembro sale tal como está guardado.
- Formato del saldo:
  - Positivo (le deben): `+` delante del importe, por ejemplo `+6,66 €`.
  - Negativo (debe): `-3,33 €`.
  - Cero: `0,00 €`, sin signo.
  - El importe se escribe con `formatearImporte` de `src/dominio/dinero.ts`: euros, coma, dos decimales, espacio y `€`.

### Errores

Todos devuelven `codigo: 1`, ninguno lanza una excepción y ninguno crea ni cambia ficheros.

| Caso | Salida |
|---|---|
| Sin nombre de grupo | `Falta el nombre del grupo.\nUso: pnpm cuentas saldos "<grupo>"` |
| Más de un posicional, por ejemplo `saldos Piso Lavapiés` | `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.\nUso: pnpm cuentas saldos "<grupo>"` |
| Cualquier opción, por ejemplo `--miembro Ana` | `Opción desconocida: --miembro\nUso: pnpm cuentas saldos "<grupo>"` |
| El grupo no existe | `No existe un grupo con el nombre "<nombre normalizado>".` |
| `leerGrupo` devuelve `ilegible` | `El grupo "<nombre normalizado>" no se puede leer: <detalle>.` |
| `leerGrupo` lanza un error del sistema | `El grupo "<nombre escrito>" no se puede leer: <mensaje del error>.` |

- El "nombre normalizado" es `normalizarNombre(nombre escrito)`: sin espacios al principio ni al final y con los espacios seguidos dejados en uno.
- Los errores de uso llevan la línea `Uso:` y los errores de datos no, igual que en `gasto anotar`.

## Diseño

- `src/dominio/saldo.ts`, puro, sin módulos de Node:
  - `interface Saldo { miembro: string; centimos: number }`.
  - `calcularSaldos(grupo: GrupoConGastos): Saldo[]`: parte de un `Map` con cada miembro a 0. Por cada gasto, suma `importeCentimos` al pagador y resta a cada participante su parte de `repartirIgual`. Devuelve los saldos ya ordenados: de mayor a menor `centimos` y, si hay empate, con `compararNombres(a.miembro, b.miembro)`. La orden no vuelve a ordenarlos.
  - `formatearSaldo(centimos: number): string`: `+` y `formatearImporte` si es mayor que cero, y solo `formatearImporte` en otro caso.
- `src/ordenes/saldos.ts`: exporta `USO_SALDOS = 'saldos "<grupo>"'` y `saldos: Orden`. Lee los argumentos, lee el grupo con `leerGrupo` (de `src/almacen.ts`), llama a `calcularSaldos` y redacta las líneas. No contiene reglas de dominio.
- `src/cli.ts`: importa `saldos` y `USO_SALDOS` y añade su fila a `ORDENES`.
- `ARCHITECTURE.md`: la lista de ficheros de `src/dominio/` menciona `saldo.ts (saldos de los miembros)`.
- El fichero del grupo no cambia de formato. Un grupo guardado sin `gastos` se lee con la lista vacía, así que todos sus saldos son cero.

## Decisiones

- **Formato de línea `Nombre: ±importe`.** El encargo solo pedía "nombre y saldo". El signo explícito `+` sigue la notación de `docs/domain-model.md` ("Ana +6,66 €") y deja claro quién recibe y quién paga. El cero va sin signo.
- **Orden de los miembros: de mayor a menor saldo**, con quien más le deben primero. Los empates se deshacen por orden alfabético según la regla 13, para que la salida no dependa del orden en que se crearon los miembros del grupo. El orden se decide en el dominio (`calcularSaldos`), no en la orden.
- **Sin cabecera ni resumen**: solo las líneas de los miembros, como pide el encargo.
- **Sin pagos todavía.** El MVP aún no permite registrar pagos ni borrar gastos, así que el saldo sale solo de los gastos. Cuando existan los pagos, `calcularSaldos` tendrá que sumar lo que cada miembro ha pagado a otros y restar lo que ha recibido (regla 8). Cuando se puedan borrar gastos, tendrá que ignorar los borrados.
- **Lectura del grupo y mensajes de error copiados de `gasto anotar`**, para que las dos órdenes respondan igual al mismo problema. Por ahora la lectura está duplicada en las dos órdenes y no en un módulo común.

## Casos límite

- Grupo sin gastos, o con un fichero creado antes de que existieran los gastos: todos los saldos `0,00 €`, por orden alfabético.
- Varios miembros con el mismo saldo, positivo, negativo o cero: entre ellos van por orden alfabético sin mayúsculas ni tildes.
- Un pagador que no participa en un gasto suma el importe entero y no tiene parte.
- Un miembro que no participa en un gasto no ve cambiar su saldo por ese gasto.
- Un gasto con un solo participante que además es el pagador no cambia ningún saldo.
- Un importe que no se divide exacto: el céntimo sobrante va al primero por orden alfabético, sin mayúsculas ni tildes. Por ejemplo, la cena de 10,00 € que paga Ana entre los tres deja a Ana con +6,66 € porque su parte es 3,34 €.
- El nombre del grupo se busca sin mayúsculas, tildes ni signos: `saldos "piso lavapies"` encuentra `Piso Lavapiés`.
- Si no existe la carpeta de datos, la orden no la crea.

## Cómo se prueba

`pnpm typecheck` y `pnpm test`. Los tests usan una carpeta temporal en `CUENTAS_DIR` (con `mkdtempSync` y `rmSync` en `beforeEach` y `afterEach`) y nunca la `.cuentas/` del repo.

### `tests/saldo.test.ts` (dominio, sin ficheros)

Grupo `Piso Lavapiés` con los miembros `["Carlos", "Ana", "Bea"]`, desordenados a propósito para comprobar que el orden de creación no cuenta:

- Sin gastos: `[Ana 0, Bea 0, Carlos 0]`, por orden alfabético.
- Cena de 1000 céntimos que paga Ana entre Ana, Bea y Carlos: `[Ana 666, Bea -333, Carlos -333]`. Bea y Carlos empatan y van por orden alfabético.
- Taxi de 2000 céntimos que paga Bea entre Bea y Carlos, y otro de 900 que paga Ana entre Bea y Carlos: `[Ana 900, Bea 550, Carlos -1450]`.
- Taxi de 2000 céntimos que paga Bea entre Bea y Carlos, sin más gastos: `[Bea 1000, Ana 0, Carlos -1000]`. El orden va por saldo y no por nombre: Bea va antes que Ana.
- Café de 150 céntimos que paga Ana solo para Ana: todos los saldos a 0, en el orden `[Ana, Bea, Carlos]`.
- Regla 13 en los empates: miembros `["carlos", "Bea", "Ángel"]` sin gastos dan `[Ángel, Bea, carlos]`.
- Regla 9: 40 gastos variados entre 4 miembros, con distintos pagadores y número de participantes. Los saldos suman 0.
- `formatearSaldo`: `666 → "+6,66 €"`, `-333 → "-3,33 €"` y `0 → "0,00 €"`.

### `tests/saldos.test.ts` (CLI, a través de `ejecutar`)

- Crear `Piso Lavapiés` con Ana, Bea y Carlos y pedir sus saldos: `{ codigo: 0, salida: "Ana: 0,00 €\nBea: 0,00 €\nCarlos: 0,00 €" }`.
- Anotar una cena de 10,00 € que paga Ana: `"Ana: +6,66 €\nBea: -3,33 €\nCarlos: -3,33 €"`. Después, un taxi de 20 € que paga Bea entre Bea y Carlos: `"Bea: +6,67 €\nAna: +6,66 €\nCarlos: -13,33 €"`. Bea pasa delante de Ana porque le deben más.
- `saldos "piso lavapies"` responde con `codigo: 0`.
- Crear `Viaje a Oporto` con `Bea,carlos,Ángel`, sin gastos: `"Ángel: 0,00 €\nBea: 0,00 €\ncarlos: 0,00 €"`. Los empates van por orden alfabético y no por el orden de creación.
- Un grupo que no existe da `{ codigo: 1, salida: 'No existe un grupo con el nombre "Viaje a Oporto".' }` y la carpeta de datos sigue sin existir.
- Un fichero `piso-lavapies.json` con `{ nombre` da `codigo: 1` y una salida que cumple `/^El grupo "Piso Lavapiés" no se puede leer: .+\.$/`. No aparece ningún fichero más.
- Errores de uso (sin grupo, un argumento de más, la opción `--miembro`): `codigo: 1`, el mensaje correspondiente y la línea `Uso: pnpm cuentas saldos "<grupo>"`.
- `ayuda` incluye `saldos "<grupo>"`.

### A mano

```bash
export CUENTAS_DIR=$(mktemp -d)
pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10 --pagador Ana
pnpm cuentas saldos "Piso Lavapiés"   # Ana: +6,66 € / Bea: -3,33 € / Carlos: -3,33 €
pnpm cuentas ayuda | grep saldos
```
