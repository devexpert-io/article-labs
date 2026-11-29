# SPEC: orden `saldos`

Muestra el saldo de cada miembro de un grupo, una línea por miembro con su nombre y su saldo.

```text
$ pnpm cuentas saldos "Piso Lavapiés"
Ana     +6,66 €
Bea     -3,33 €
Carlos  -3,33 €
```

Esta especificación basta para reconstruir la feature desde cero sobre el proyecto tal como está antes de ella: con `grupo crear` y `gasto anotar` ya hechos y sin pagos. Usa los términos de `CONTEXT.md` y las reglas numeradas de `docs/domain-model.md`.

## 1. Uso

```text
pnpm cuentas saldos "<grupo>"
```

- Es una orden de **una sola palabra** (`saldos`), no del tipo `grupo saldos`.
- Tiene un único argumento posicional, el nombre del grupo, y no admite ninguna opción.
- Solo lee: nunca crea, cambia ni sobrescribe ficheros de datos.

## 2. Qué es el saldo

Regla 8 del modelo de dominio, sin la parte de pagos, porque los pagos aún no existen:

> saldo de un miembro = lo que ha pagado como pagador de gastos − la suma de sus partes en los gastos donde participa

- Positivo: le deben. Negativo: debe. Cero: está al día.
- Las partes **no están guardadas**: se recalculan con `repartirIgual(importeCentimos, participantes)`, que aplica las reglas 4, 5 y 13 (los céntimos sobrantes van de uno en uno a los participantes por orden alfabético, sin distinguir mayúsculas ni tildes). Así el saldo coincide con las partes que mostró `gasto anotar`.
- Todo se calcula en céntimos enteros (regla 1), nunca con decimales.
- Los saldos de un grupo suman siempre exactamente cero (regla 9). Se cumple porque las partes de cada gasto suman su importe.
- El saldo no se guarda. Se recalcula cada vez a partir de los gastos del fichero.
- **Decisión: preparado para pagos.** Cuando existan, la misma función tendrá que sumar lo que el miembro ha pagado a otros y restar lo que ha recibido. La salida de la orden no cambia.

## 3. Formato de la salida

Si todo va bien, devuelve `codigo: 0` y una `salida` con una línea por miembro, separadas por `\n` y sin línea final vacía.

- **Orden de las líneas:** de mayor a menor saldo. Primero va el miembro al que más le deben y al final el que más debe.
  - Si dos miembros tienen el mismo saldo, van por orden alfabético sin distinguir mayúsculas ni tildes, como en la regla 13. Se usa la misma comparación que el reparto (`compararNombres`, por `claveDeNombre`): `Ángel` va antes que `Bea` y `carlos` después de `Bea`.
  - Dos miembros nunca tienen la misma clave (regla 3), así que el orden queda siempre determinado.
  - *Decisión:* el orden en que se escribieron los miembros al crear el grupo **no** influye en la salida.
- **Nombre:** el del miembro tal como está guardado (por ejemplo, `Ángel` o `bea` en minúscula si así se escribió). Se rellena con espacios por la derecha (`padEnd`) hasta la longitud del nombre más largo del grupo.
- **Separador:** dos espacios entre la columna de nombres y la de importes.
- **Importe:** se escribe con `formatearImporte`, que da euros con coma decimal, dos decimales y ` €` al final (por ejemplo, `6,66 €`).
  - Saldo positivo: se le antepone `+` (`+6,66 €`). *Decisión: el signo explícito deja claro a quién le deben.*
  - Saldo negativo: `-` (`-3,33 €`), que ya pone `formatearImporte`.
  - Saldo cero: `0,00 €`, **sin signo**.
- **Alineación:** los importes, ya con su signo, se rellenan con espacios por la izquierda (`padStart`) hasta la longitud del más largo, así que quedan alineados a la derecha.
- Las longitudes se miden con `.length` de JavaScript. Los nombres están guardados en NFC, así que cada letra con tilde cuenta como un carácter.
- No hay cabecera, ni total, ni nombre del grupo en la salida.

Ejemplos exactos:

```text
Ana     0,00 €
Bea     0,00 €
Carlos  0,00 €
```

```text
Bea      +6,67 €
Ana      +6,66 €
Carlos  -13,33 €
```

## 4. Búsqueda del grupo y errores

Los errores no son excepciones: la orden devuelve `codigo: 1` y un mensaje, como el resto de órdenes. Las comprobaciones se hacen en este orden:

1. **Opciones**, con `leerArgumentos(args, [])`: cualquier `--algo` es desconocida.
   `Opción desconocida: --miembros` + uso.
2. **Falta el grupo** (ningún posicional):
   `Falta el nombre del grupo.` + uso.
3. **Sobra un argumento** (más de un posicional). Se nombra el segundo:
   `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.` + uso.
4. **El grupo no existe:**
   `No existe un grupo con el nombre "<nombre normalizado>".`
5. **El fichero no se puede leer** (`leerGrupo` devuelve `ilegible`):
   `El grupo "<nombre normalizado>" no se puede leer: <detalle>.` Por ejemplo: `...: no es JSON válido.`
6. **Error inesperado del sistema** al leer (una excepción de `leerGrupo`, como un permiso denegado):
   `El grupo "<nombre tal como se escribió>" no se puede leer: <error.message>.`

En los tres errores de uso, el "+ uso" es una segunda línea: `\nUso: pnpm cuentas saldos "<grupo>"`.

"Nombre normalizado" es el de `normalizarNombre`: NFC, sin espacios al principio ni al final y con los espacios seguidos reducidos a uno.

El grupo se busca con `leerGrupo(carpetaDeDatos, nombre)`, que construye la ruta con `claveDeNombre`. Por eso `saldos "viaje a oporto"` encuentra `Viaje a Oporto`: no se distinguen mayúsculas, tildes, espacios ni signos (reglas 3 y 11). El nombre escrito nunca se usa tal cual en una ruta.

*Decisión:* estos mensajes de lectura son exactamente los que ya daba `gasto anotar`. Para no duplicarlos, se sacan a un módulo común (sección 6) que usan las dos órdenes.

## 5. Casos límite

| Caso | Resultado |
|---|---|
| Grupo recién creado, sin gastos, o con un fichero antiguo sin el campo `gastos` | Todos los miembros con `0,00 €`, por orden alfabético |
| Grupo creado con `--miembros Carlos,bea,Ángel`, sin gastos | `Ángel`, `bea` y `Carlos`, en ese orden |
| Cena de 10,00 € que paga Ana entre Ana, Bea y Carlos | Ana `+6,66 €`, Bea `-3,33 €`, Carlos `-3,33 €`. Bea y Carlos empatan y van por orden alfabético |
| La cena anterior más un taxi de 20,00 € que paga Bea entre Bea y Carlos | Bea `+6,67 €`, Ana `+6,66 €`, Carlos `-13,33 €`. El taxi no cambia el saldo de Ana, pero Bea pasa delante por un céntimo |
| Pagador que no participa (Carlos invita a Ana y Bea a 30,00 €) | Carlos `+30,00 €`, Ana `-15,00 €`, Bea `-15,00 €` |
| Gasto con un solo participante que es el propio pagador | Ningún saldo cambia |
| Céntimos sobrantes | El saldo refleja el céntimo de más que da `repartirIgual` |
| Ejecutar `saldos` varias veces | Misma salida cada vez; el fichero queda idéntico byte a byte |
| Nombre del grupo con otras mayúsculas o tildes | Encuentra el grupo; los nombres se muestran como se guardaron |
| `saldos` sin argumentos | Error de uso "Falta el nombre del grupo." |
| `saldos Piso Lavapiés` sin comillas | Error de uso "Sobra el argumento "Lavapiés"..." |

Un grupo siempre tiene al menos 2 miembros (`leerGrupo` lo valida), así que la salida nunca está vacía. Los pagadores y participantes de los gastos ya vienen validados como miembros.

## 6. Diseño

Sigue `ARCHITECTURE.md`: el dominio son funciones puras, las órdenes unen las piezas y solo `almacen.ts` toca ficheros.

- **`src/dominio/saldo.ts`**, puro y sin módulos de Node:
  - `interface Saldo { miembro: string; centimos: number }`
  - `calcularSaldos(grupo: GrupoConGastos): Saldo[]`: un saldo por miembro, ordenados de mayor a menor saldo y, si empatan, con `compararNombres` de `gasto.ts` (regla 13). *Decisión:* el orden se decide en el dominio, no en la orden, para que la regla se pruebe con una función pura. Parte de 0 para cada miembro. Por cada gasto suma `importeCentimos` al pagador y resta a cada participante su parte de `repartirIgual`.
- **`src/ordenes/grupo-guardado.ts`**, común a las órdenes que trabajan sobre un grupo existente:
  - `leerGrupoGuardado(carpetaDeDatos, nombre)` devuelve `{ ok: true, grupo }` o `{ ok: false, resultado }`, donde `resultado` es el `Resultado` de error de los puntos 4, 5 y 6 de la sección 4.
  - `detalleDeError(error: unknown): string`: `error.message` si es un `Error` y `String(error)` si no.
  - `gasto-anotar.ts` pasa a usar estas dos funciones en lugar de su lectura y su `detalle` propios, sin cambiar su comportamiento.
- **`src/ordenes/saldos.ts`**:
  - `export const USO_SALDOS = 'saldos "<grupo>"'`
  - `saldos(args, contexto): Resultado`, del tipo `Orden`. Valida según la sección 4, lee con `leerGrupoGuardado`, calcula con `calcularSaldos` y da formato según la sección 3.
- **`src/cli.ts`**: una fila nueva en `ORDENES`, después de `gasto anotar`, con `palabras: ["saldos"]`, `uso: USO_SALDOS` y `descripcion: "muestra el saldo de cada miembro del grupo"`. La ayuda sale de esa tabla.
- **`ARCHITECTURE.md`**: en el diagrama de capas, añadir `saldo.ts` a `src/dominio/` y `src/ordenes/grupo-guardado.ts` a las piezas de `src/ordenes/`.
- No hay cambios en el formato de los ficheros de datos ni en `almacen.ts`.

## 7. Cómo se prueba

Verificación: `pnpm typecheck` y `pnpm test`. Todos los tests anteriores tienen que seguir pasando, también los de `gasto anotar` después de cambiar cómo lee el grupo.

**`tests/saldo.test.ts`**, unitario de `calcularSaldos`, con grupos construidos en memoria:
Se comprueban los pares `{ miembro, centimos }` completos, en orden.
- Grupo sin gastos con miembros `Carlos, Bea, Ana`: sale `Ana, Bea, Carlos`, todos a 0.
- Empate sin mayúsculas ni tildes, con miembros `Bea, carlos, Ángel` y sin gastos: sale `Ángel, Bea, carlos`.
- Escenario de la cena: Ana 666, Bea -333, Carlos -333.
- Cena más taxi: Bea 667, Ana 666, Carlos -1333. El orden no es el de los miembros.
- Pagador que no participa: Carlos 3000, Ana -1500, Bea -1500.
- Gasto del pagador consigo mismo: todo a 0, por orden alfabético.
- Propiedad: con 60 gastos variados entre 5 miembros (uno de ellos `Ángel`), los saldos suman 0, todos son enteros y están ordenados de mayor a menor.

**`tests/saldos.test.ts`**, la orden a través de `ejecutar(args, { CUENTAS_DIR })`. Usa una carpeta temporal nueva en cada test (`mkdtempSync` en `beforeEach` y `rmSync` en `afterEach`), nunca la `.cuentas/` del repo. Los datos se preparan con las propias órdenes `grupo crear` y `gasto anotar`. Se comprueban `salida` y `codigo` exactos con `toEqual` o `toBe`:
- Grupo recién creado: tres líneas a `0,00 €`, alineadas.
- Cena: signos `+` y `-` y alineación.
- Varios gastos con `--participantes`: `"Bea      +6,67 €\nAna      +6,66 €\nCarlos  -13,33 €"`. Comprueba el orden por saldo y la alineación con importes de distinta anchura.
- Grupo creado con `--miembros Carlos,bea,Ángel` y sin gastos: `"Ángel   0,00 €\nbea     0,00 €\nCarlos  0,00 €"`.
- Búsqueda sin mayúsculas ni tildes (`viaje a oporto`) con nombres guardados como `bea,Ángel`: `"Ángel  0,00 €\nbea    0,00 €"`.
- El fichero del grupo queda idéntico tras ejecutar `saldos`.
- Grupo inexistente.
- Fichero ilegible (`{ roto`): `...no se puede leer: no es JSON válido.`
- Errores de uso (sin grupo, argumento de más y opción desconocida), cada uno con la línea de uso.
- La ayuda contiene `saldos "<grupo>"`.

**Prueba a mano** con una carpeta temporal:

```bash
export CUENTAS_DIR="$(mktemp -d)"
pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10 --pagador Ana
pnpm cuentas saldos "Piso Lavapiés"
# Ana     +6,66 €
# Bea     -3,33 €
# Carlos  -3,33 €
pnpm cuentas ayuda   # incluye la línea de saldos
```

## 8. Fuera de alcance

- Pagos entre miembros: cuando existan, solo `calcularSaldos` tiene que cambiar (ver sección 2).
- Liquidación o pagos propuestos.
- Opciones de formato, orden u otra salida, como JSON.
