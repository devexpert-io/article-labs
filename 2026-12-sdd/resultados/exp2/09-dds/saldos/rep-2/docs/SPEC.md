# Spec: orden `saldos`

Muestra el saldo de cada miembro de un grupo. Usa los términos de `CONTEXT.md` y las reglas de `docs/domain-model.md`. Respeta las capas de `ARCHITECTURE.md`.

## Uso

```bash
pnpm cuentas saldos "<grupo>"
```

Ejemplo, en el grupo "Piso Lavapiés" con Ana, Bea y Carlos y una cena de 10,00 € que paga Ana entre los tres:

```text
Ana     +6,66 €
Bea     -3,33 €
Carlos  -3,33 €
```

Código de salida 0.

## Comportamiento

1. Recibe un único argumento posicional: el nombre del grupo. No acepta opciones.
2. El grupo se busca como en el resto de órdenes, con `leerGrupo` y por `claveDeNombre`. Así `saldos "piso lavapies"` encuentra "Piso Lavapiés".
3. La salida tiene una línea por miembro y nada más: no hay cabecera ni línea de total.
4. Las líneas van de mayor a menor saldo: primero el miembro al que más le deben y al final el que más debe. Si dos miembros tienen el mismo saldo, van por orden alfabético sin distinguir mayúsculas ni tildes, como en la regla 13 (`compararNombres`). Como no puede haber dos miembros con la misma clave (regla 3), el orden queda siempre fijado. No importa el orden en que se guardaron los miembros.
5. Cada línea tiene el nombre del miembro tal como se guardó, rellenado con espacios hasta la longitud del nombre más largo del grupo (`padEnd`), luego dos espacios y luego el saldo.
6. Formato del saldo, con `formatearImporte` (`12,50 €`):
   - positivo (le deben): con `+` delante, por ejemplo `+6,66 €`;
   - negativo (debe): con `-` delante, por ejemplo `-3,33 €`;
   - cero: `0,00 €`, sin signo.
7. Las líneas se separan con `\n` y no hay salto de línea al final: de eso se encarga `main.ts`.
8. La orden solo lee y nunca escribe en la carpeta de datos.

## Cálculo (dominio)

En `src/dominio/saldo.ts` hay una función pura `calcularSaldos(grupo: GrupoConGastos): Saldo[]`, con `Saldo = { miembro: string; centimos: number }`.

- Regla 8: el saldo de un miembro es lo que ha pagado en gastos menos la suma de sus partes. Por cada gasto se suma `importeCentimos` al pagador y se resta a cada participante su parte.
- Las partes se calculan con `repartirIgual(importeCentimos, participantes)` de `src/dominio/gasto.ts`, nunca con un reparto propio. Así los céntimos sobrantes van a los mismos miembros que muestra `gasto anotar` (reglas 4 y 13).
- Todo se calcula en céntimos enteros, sin decimales (regla 1).
- Devuelve un saldo por cada miembro del grupo, incluidos los que no aparecen en ningún gasto (con saldo 0).
- Decisión: `calcularSaldos` ya devuelve los saldos ordenados (punto 4 de Comportamiento): de mayor a menor `centimos` y, a igual saldo, por `compararNombres` de `src/dominio/gasto.ts`. Así el orden se prueba en el dominio y la orden solo da formato a las líneas.
- Regla 9: los saldos suman cero.
- Decisión: todavía no existen los pagos (no hay orden ni campo en el fichero), así que el saldo sale solo de los gastos. Cuando se añadan, `calcularSaldos` sumará lo que un miembro paga a otro y restará lo que recibe, según el resto de la regla 8. Los gastos borrados tampoco existen aún. Cuando existan, no contarán.
- El saldo no se guarda: se recalcula en cada ejecución.

## Errores

Todos devuelven código 1 y un mensaje, sin lanzar excepciones. Los errores de uso añaden una segunda línea `Uso: pnpm cuentas saldos "<grupo>"`.

| Caso | Salida |
|---|---|
| Sin argumentos | `Falta el nombre del grupo.` + línea de uso |
| Más de un posicional, por ejemplo `saldos Piso Lavapiés` | `Sobra el argumento "Lavapiés". Si el nombre tiene espacios, escríbelo entre comillas.` + línea de uso |
| Cualquier opción, por ejemplo `--todo` | `Opción desconocida: --todo` + línea de uso (lo hace `leerArgumentos` con la lista de permitidas vacía) |
| El grupo no existe | `No existe un grupo con el nombre "<nombre normalizado>".` |
| El fichero está roto o es inválido (`ilegible`) | `El grupo "<nombre normalizado>" no se puede leer: <detalle>.`, por ejemplo `no es JSON válido` |
| Error del sistema al leer (excepción de `leerGrupo`) | `El grupo "<nombre>" no se puede leer: <mensaje del error>.` |

El nombre normalizado es el que devuelve `normalizarNombre`: sin espacios de sobra.

## Casos límite

- Grupo sin gastos, o fichero antiguo sin campo `gastos`: todos los saldos son `0,00 €` y los miembros salen por orden alfabético.
- Empate de saldos: orden alfabético según la regla 13. "Ángel" va antes que "Bea" y "carlos" después.
- Si el pagador no participa, suma el importe y no se resta parte.
- Un miembro que no participa en un gasto no ve cambiar su saldo por ese gasto.
- En un gasto con un solo participante que es el propio pagador, ningún saldo cambia.
- Importes que no se dividen exactos: el céntimo de más va a quien le toca por `repartirIgual`, y aun así la suma sigue siendo cero.
- Los nombres con tildes se alinean por `length` de la cadena NFC guardada. No hay tratamiento especial para caracteres anchos.

## Integración

- `src/ordenes/saldos.ts` exporta `USO_SALDOS = 'saldos "<grupo>"'` y `saldos: Orden`. Esta capa solo lee los argumentos, lee el grupo, llama a `calcularSaldos` y da formato a la salida.
- `src/cli.ts` tiene una fila en `ORDENES`: `palabras: ["saldos"]`, `uso: USO_SALDOS` y la descripción `muestra el saldo de cada miembro del grupo`. Con eso aparece en `pnpm cuentas ayuda`.
- En `ARCHITECTURE.md`, `saldo.ts` (saldos a partir de los gastos) aparece en la lista de módulos de `src/dominio/`.

## Cómo se prueba

`pnpm typecheck` y `pnpm test`. Los tests usan una carpeta temporal en `CUENTAS_DIR`.

`tests/saldo.test.ts` prueba el dominio y construye los grupos con `anotarGasto`:
- grupo sin gastos con los miembros guardados como `["Carlos", "Ana", "Bea"]`: todo a 0 y en orden alfabético (Ana, Bea, Carlos);
- cena de 10,00 € que paga Ana entre los tres, con los miembros guardados como `["Carlos", "Ana", "Bea"]`: Ana +666, Bea -333 y Carlos -333, en ese orden (Bea y Carlos empatan y van por orden alfabético);
- taxi de 20,00 € que paga Bea entre Bea y Carlos: Bea +1000, Ana 0 y Carlos -1000, en ese orden;
- empate con tildes y mayúsculas: en un grupo de `Bea`, `carlos`, `Ángel` y `Dani` sin gastos, el orden es Ángel, Bea, carlos y Dani;
- gasto de Carlos solo para Carlos: todos 0;
- regla 9: con muchos importes y varios gastos combinados (entre todos, con algunos participantes y de pocos céntimos), los saldos suman 0.

`tests/saldos.test.ts` prueba la CLI a través de `ejecutar`:
- salida exacta del ejemplo: `"Ana     +6,66 €\nBea     -3,33 €\nCarlos  -3,33 €"`;
- grupo sin gastos: `"Ana     0,00 €\nBea     0,00 €\nCarlos  0,00 €"`;
- cena de 10,00 € de Ana entre los tres más taxi de 20,00 € de Bea entre Bea y Carlos, pidiendo `saldos "piso lavapies"`: `"Bea     +6,67 €\nAna     +6,66 €\nCarlos  -13,33 €"`;
- grupo inexistente, fichero con `{` y los tres errores de uso, con su mensaje exacto;
- `ayuda` contiene `saldos "<grupo>"`.

Prueba a mano:

```bash
export CUENTAS_DIR=$(mktemp -d)
pnpm cuentas grupo crear "Piso Lavapiés" --miembros Ana,Bea,Carlos
pnpm cuentas gasto anotar "Piso Lavapiés" Cena --importe 10 --pagador Ana
pnpm cuentas saldos "Piso Lavapiés"
```
