# Spec: orden `liquidar`

Propone la **liquidación** de un grupo: la lista con el menor número de **pagos propuestos** que deja todos los saldos a cero (regla 10 de `docs/domain-model.md`). Calcularla no cambia nada: no se guarda ni se registra ningún pago.

Términos según `CONTEXT.md`: `Miembro`, `Saldo`, `Liquidación`, `Pago propuesto`. Nunca "usuario" ni "deuda".

## Uso

```text
pnpm cuentas liquidar "<grupo>"
```

- Un único argumento posicional: el nombre del grupo. Se resuelve como en el resto de órdenes, con `claveDeNombre`: `piso lavapies` encuentra `Piso Lavapiés`.
- No admite opciones. Las opciones se leen con `leerArgumentos(args, [])`, que rechaza cualquier `--algo`.
- En la ayuda (la genera la tabla de órdenes de `src/cli.ts`) aparece la fila:
  - uso: `liquidar "<grupo>"`
  - descripción: `propone la lista más corta de pagos para dejar las cuentas a cero`

## Salida

### Con pagos propuestos (código 0)

Una línea por pago propuesto, unidas con `\n`, sin cabecera y sin salto de línea final:

```text
Bea paga 3,33 € a Ana
Carlos paga 3,33 € a Ana
```

- Formato de cada línea: `<quien paga> paga <importe> a <quien recibe>`.
- El importe sale de `formatearImporte` (`3,33 €`, `20,00 €`, `0,33 €`).
- Los nombres salen tal como están guardados en el grupo.
- Orden de las líneas:
  1. De mayor a menor importe.
  2. Con el mismo importe, por orden alfabético de quien paga. Se usa `compararNombres`, que no distingue mayúsculas ni tildes (regla 13): `Ángel` va antes que `Bea` y `carlos` después.
  3. Con el mismo importe y el mismo pagador, por orden alfabético de quien recibe, para que la salida sea siempre la misma.

  Ejemplo: con Ana +5,00 €, Bea −1,00 € y Carlos −4,00 €, sale primero `Carlos paga 4,00 € a Ana` y después `Bea paga 1,00 € a Ana`.

### Sin pagos (código 0)

Si todos los saldos son cero, por ejemplo en un grupo sin gastos, la salida es exactamente:

```text
Las cuentas están a cero.
```

### Errores (código 1, sin excepciones)

| Caso | Salida |
|---|---|
| Sin argumentos | `Falta el nombre del grupo.\nUso: pnpm cuentas liquidar "<grupo>"` |
| Dos o más posicionales | `Sobra el argumento "<segundo>". Si el nombre tiene espacios, escríbelo entre comillas.\nUso: pnpm cuentas liquidar "<grupo>"` |
| Opción desconocida | `Opción desconocida: --<nombre>\nUso: pnpm cuentas liquidar "<grupo>"` |
| El grupo no existe | `No existe un grupo con el nombre "<nombre normalizado>".` |
| Fichero ilegible | `El grupo "<nombre normalizado>" no se puede leer: <detalle>.` (por ejemplo `no es JSON válido`) |
| Error del sistema al leer | `El grupo "<nombre escrito>" no se puede leer: <mensaje del error>.` |
| Los saldos no suman cero | `Los saldos no suman cero (suman <importe>): no se pueden liquidar.` |
| Demasiados saldos por cuadrar | `Hay <n> miembros con saldo por cuadrar y la liquidación solo se calcula con 20 como mucho.` |

Los errores de uso llevan la línea `Uso:` y los demás no.

## Saldos (reglas 8 y 9)

`calcularSaldos(grupo: GrupoConGastos): Saldo[]`, con `Saldo = { miembro: string; centimos: number }`.

- Por cada gasto: el pagador suma el importe y cada participante resta su parte, calculada con `repartirIgual` (regla 4, céntimos sobrantes por orden alfabético).
- Devuelve un saldo por miembro, en el orden de `grupo.miembros`, incluidos los que están a cero.
- Todo se calcula en céntimos enteros.
- **Decisión:** el código todavía no tiene pagos registrados ni gastos borrados, así que el saldo sale solo de los gastos. Cuando existan, esta función tiene que sumar lo que cada miembro ha pagado a otros, restar lo que ha recibido e ignorar los gastos borrados. La liquidación no cambia.

## Liquidación (regla 10)

`liquidar(saldos: readonly Saldo[]): Liquidacion`, con:

```ts
interface PagoPropuesto { paga: string; recibe: string; centimos: number }
type Liquidacion = { ok: true; pagos: PagoPropuesto[] } | { ok: false; error: string };
export const MAXIMO_DE_SALDOS_POR_CUADRAR = 20;
```

Es una función pura: no modifica los saldos que recibe.

### Por qué no basta con quien más debe paga a quien más le deben

Con n miembros con saldo distinto de cero, el mínimo de pagos es **n − k**, donde k es el mayor número de bloques en que se pueden partir esos miembros de forma que cada bloque sume cero. Un bloque de m miembros se cuadra con m − 1 pagos y no con menos.

El método voraz (quien más debe paga a quien más le deben) no siempre llega al mínimo. Por ejemplo, con Ana +5, Bea +4, Carlos −5, Dani −6 y Eva +2, el voraz necesita 4 pagos y el óptimo 3: el bloque {Ana, Carlos} y el bloque {Bea, Dani, Eva}.

### Algoritmo

1. **Validar:** si los saldos no suman cero, se devuelve el error.
2. **Ordenar** los saldos por nombre con `compararNombres`, para que el resultado sea siempre el mismo.
3. **Apartar parejas opuestas:** cada saldo positivo +x se empareja con el primer saldo negativo −x que siga libre. Cada pareja forma un bloque. Es seguro: si +x y −x están en bloques A y B, cambiarlos por {+x, −x} y (A ∪ B) sin ellos no reduce el número de bloques. Los saldos a cero se descartan.
4. **Límite:** si después de apartar las parejas quedan más de 20 saldos, se devuelve el error. **Decisión:** el cálculo exacto cuesta 2^n en tiempo y memoria. Preferimos un error claro a proponer una lista que podría no ser la más corta.
5. **Partir el resto en bloques**, con programación dinámica sobre subconjuntos (máscaras de bits):
   - `suma[m]` es la suma de los saldos del subconjunto m. Se calcula a partir de `m & (m − 1)` más el saldo del bit más bajo.
   - `mejor[m] = max_i mejor[m sin i] + (suma[m] === 0 ? 1 : 0)`: el mayor número de veces que la suma vuelve a cero al añadir los miembros de m de uno en uno, en el mejor orden.
   - Reconstrucción: desde la máscara completa se quita en cada paso el menor índice i con `mejor[m sin i] === mejor[m] − (suma[m] === 0 ? 1 : 0)`. Cada miembro que se quita se pone al principio del orden. Después se recorre ese orden y se cierra un bloque cada vez que la suma acumulada vuelve a cero.
   - Se usan `Float64Array` para las sumas y `Uint8Array` para `mejor`.
6. **Cuadrar cada bloque:** mientras quede algún saldo positivo y alguno negativo, el que más debe paga al que más le deben la cantidad menor de las dos (`min(acreedor, −deudor)`). A igualdad de importe va antes el primero por orden alfabético. En cada paso al menos uno de los dos queda a cero, así que un bloque de m miembros se cuadra con m − 1 pagos como mucho.
7. **Juntar** los pagos de todos los bloques y ordenarlos: primero por `centimos`, de mayor a menor; después por `paga` y luego por `recibe`, con `compararNombres`.

Garantías: todos los pagos tienen importe mayor que cero y van entre miembros distintos (regla 7). Si se aplicaran todos, todos los saldos quedarían a cero.

## Arquitectura

Respeta `ARCHITECTURE.md`:

| Fichero | Contenido |
|---|---|
| `src/dominio/saldo.ts` | `Saldo` y `calcularSaldos`. Funciones puras, sin Node. |
| `src/dominio/liquidacion.ts` | `PagoPropuesto`, `Liquidacion`, `MAXIMO_DE_SALDOS_POR_CUADRAR` y `liquidar`. Funciones puras. |
| `src/ordenes/liquidar.ts` | `USO_LIQUIDAR` y la orden `liquidar: Orden`: lee los argumentos, carga el grupo, calcula los saldos y la liquidación y redacta la salida. |
| `src/ordenes/cargar-grupo.ts` | `cargarGrupo(carpeta, nombre)`, que devuelve `{ ok, grupo }` o `{ ok: false, error }` con los mensajes de "no existe" e "ilegible", y `detalle(error)`. Sale de `gasto-anotar.ts`, que ahora también lo usa. |
| `src/cli.ts` | Fila `{ palabras: ["liquidar"], uso: USO_LIQUIDAR, descripcion, ejecutar: liquidar }` después de `gasto anotar`. |
| `ARCHITECTURE.md` | Añade al diagrama `cargar-grupo.ts`, `saldo.ts` y `liquidacion.ts`. |

- La orden no escribe nada en la carpeta de datos.
- Lee los ficheros de grupo creados antes de que hubiera gastos, que no tienen el campo `gastos`, como grupos sin gastos.
- No hay dependencias de ejecución nuevas.

## Casos límite

- Grupo sin gastos, o con gastos que se compensan: la liquidación está vacía y la salida es `Las cuentas están a cero.`
- Gasto de un solo participante que además es el pagador: no cambia ningún saldo.
- Un miembro que no participa en ningún gasto: tiene saldo 0 y no aparece en ningún pago.
- Varias parejas con el mismo importe (+x, +x, −x, −x): se emparejan por orden alfabético.
- Céntimos sobrantes del reparto: los saldos ya los incluyen, por ejemplo +6,66 € frente a −3,33 € y −3,33 €.
- Saldos que no suman cero (datos imposibles): la orden falla y no propone nada.
- Exactamente 20 saldos por cuadrar: se calcula. Con 21 falla con el error del límite.

## Cómo se prueba

`pnpm typecheck` y `pnpm test`. Los tests de la orden van a través de `ejecutar`, con una carpeta temporal (`mkdtempSync`) en `CUENTAS_DIR`, nunca con la `.cuentas/` del repo.

### `tests/saldo.test.ts`

- Grupo sin gastos: todos los saldos a cero, en el orden de los miembros.
- Cena de 10,00 € que paga Ana entre Ana, Bea y Carlos: +666, −333 y −333.
- Taxi de 20,00 € que paga Bea entre Bea y Carlos: Ana tiene 0, Bea +1000 y Carlos −1000.
- Un solo participante que es el pagador: todos los saldos a cero.
- 30 gastos variados: los saldos suman cero.

### `tests/liquidacion.test.ts`

- Todos los saldos a cero: lista vacía.
- {Ana +666, Bea −333, Carlos −333}: `[{Bea→Ana 333}, {Carlos→Ana 333}]`.
- {Ana +500, Bea +400, Carlos −500, Dani −600, Eva +200}: 3 pagos, entre ellos Carlos→Ana 500. El voraz necesitaría 4.
- {Ana 3, Dani 5, Bea 4, Eva 6, Carlos −7, Fran −11}, bloques sin parejas opuestas: 4 pagos y todos los saldos quedan a cero.
- {Ana +500, Bea −100, Carlos −400}: `[{Carlos→Ana 400}, {Bea→Ana 100}]`. Va primero el importe mayor, aunque Bea vaya antes por orden alfabético.
- {carlos +200, Ángel −100, Bea −100}: con el mismo importe pagan Ángel y luego Bea (orden alfabético sin mayúsculas ni tildes).
- {Ana +100, Bea +100, Carlos −200}: Carlos paga 100 a Ana y luego 100 a Bea (mismo importe y mismo pagador: por quien recibe).
- **Comprobación de que es el mínimo:** 300 casos pseudoaleatorios con una semilla fija (un generador congruencial lineal), de 2 a 7 miembros con saldos entre −10 y 10, cerrados para que sumen cero. En cada caso:
  - aplicar los pagos deja todos los saldos a cero;
  - todos los importes son mayores que cero y nadie se paga a sí mismo;
  - el número de pagos coincide con una búsqueda exhaustiva independiente, que cuadra por backtracking el primer saldo pendiente contra cada saldo de signo contrario.
- 20 saldos por cuadrar: se calcula (`ok: true`). 21: error exacto del límite.
- {Ana 100, Bea −99}: error `Los saldos no suman cero (suman 0,01 €): no se pueden liquidar.`
- No modifica los saldos que recibe (se compara con un `structuredClone`).

### `tests/liquidar.test.ts` (CLI)

- `Piso Lavapiés` (Ana, Bea y Carlos) con una cena de 10,00 € que paga Ana: `Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana`.
- Cena de 30,00 € que paga Ana entre todos y taxi de 20,00 € que paga Bea entre Bea y Carlos, con el grupo escrito como `piso lavapies`: `Carlos paga 20,00 € a Ana`.
- Varios importes distintos: cena de 9,00 € que paga Ana entre todos y taxi de 6,00 € que paga Ana entre Ana y Carlos. Saldos: Ana +9,00, Bea −3,00 y Carlos −6,00. Salida: `Carlos paga 6,00 € a Ana\nBea paga 3,00 € a Ana`.
- Grupo sin gastos: `{ codigo: 0, salida: "Las cuentas están a cero." }`.
- El fichero del grupo queda igual byte a byte después de liquidar.
- Un fichero antiguo sin `gastos` se liquida con código 0.
- Grupo que no existe, fichero `{` roto, y errores de uso (falta el grupo, sobra un argumento, opción desconocida) con sus mensajes exactos.
- La ayuda contiene `liquidar "<grupo>"`.

### Prueba a mano

```bash
export CUENTAS_DIR=$(mktemp -d)
pnpm cuentas grupo crear "Viaje" --miembros Ana,Bea,Carlos,Dani
pnpm cuentas gasto anotar Viaje Hotel --importe 120 --pagador Ana
pnpm cuentas gasto anotar Viaje Cena --importe 45,50 --pagador Carlos --participantes Bea,Carlos,Dani
pnpm cuentas liquidar Viaje
# Bea paga 45,17 € a Ana
# Dani paga 44,83 € a Ana
# Dani paga 0,33 € a Carlos
```

Saldos de este ejemplo: Ana +90,00, Bea −45,17, Carlos +0,33 y Dani −45,16. Ningún subconjunto propio suma cero, así que el mínimo son 3 pagos.

## Pendiente (fuera de esta feature)

- Registrar pagos y borrar gastos. Cuando existan, `calcularSaldos` tendrá que tenerlos en cuenta y habrá que probar el escenario «liquidar y pagar»: registrar todos los pagos propuestos deja todos los saldos a cero y una liquidación nueva sale vacía.
