# Spec: orden `liquidar`

Propone la **liquidación** de un grupo: la lista más corta de **pagos propuestos** que deja todos los **saldos** a cero (regla 10 de `docs/domain-model.md`). Usa los términos de `CONTEXT.md` y respeta las capas de `ARCHITECTURE.md`.

## Uso

```text
pnpm cuentas liquidar "<grupo>"
```

- Un único argumento posicional: el nombre del grupo. No admite opciones.
- El grupo se busca como en el resto de órdenes: por `claveDeNombre`, así que `piso lavapies` encuentra `Piso Lavapiés`.
- La orden **solo lee**: no escribe ni modifica el fichero del grupo. Los pagos propuestos no cuentan hasta que se registran.

## Salida

Código 0 y una línea por pago propuesto, separadas por `\n`, sin cabecera ni línea final vacía:

```text
Bea paga 3,33 € a Ana
Carlos paga 3,33 € a Ana
```

- Formato de cada línea: `<quien paga> paga <importe> a <quien recibe>`.
- El importe se escribe con `formatearImporte`: euros, coma decimal, dos decimales y ` €` (`3,33 €`, `20,00 €`).
- Los nombres salen tal como están guardados en el grupo, no como se escribieron en la orden.
- Orden de las líneas: de mayor a menor importe. Si dos pagos tienen el mismo importe, por orden alfabético de quien paga, comparado con `compararNombres` (sin mayúsculas ni tildes, regla 13). Si además paga el mismo miembro, por orden alfabético de quien recibe, para que el resultado sea determinista.
- Si no hace falta ningún pago (por ejemplo, un grupo sin gastos), código 0 y exactamente este mensaje, sin el nombre del grupo:

  ```text
  Las cuentas están a cero.
  ```

## Errores

Código 1. Los errores de uso añaden en una segunda línea `Uso: pnpm cuentas liquidar "<grupo>"`.

| Caso | Mensaje | ¿Con uso? |
| --- | --- | --- |
| Sin argumentos | `Falta el nombre del grupo.` | Sí |
| Más de un posicional (p. ej. `liquidar Piso Lavapiés` sin comillas) | `Sobra el argumento "<segundo>". Si el nombre tiene espacios, escríbelo entre comillas.` | Sí |
| Cualquier opción (`--todo`) | `Opción desconocida: --todo` (lo da `leerArgumentos` con la lista de opciones vacía) | Sí |
| El grupo no existe | `No existe un grupo con el nombre "<nombre normalizado>".` | No |
| Fichero ilegible (`leerGrupo` devuelve `ilegible`) | `El grupo "<nombre normalizado>" no se puede leer: <detalle>.` | No |
| Error del sistema al leer (excepción) | `El grupo "<nombre escrito>" no se puede leer: <mensaje del error>.` | No |

"Nombre normalizado" es el que da `normalizarNombre`. Los mensajes son los mismos que usa `gasto anotar`.

## Saldos

`calcularSaldos(grupo: GrupoConGastos): Saldo[]` en `src/dominio/saldo.ts`, con `Saldo = { miembro: string; centimos: number }`.

- Un saldo por miembro del grupo, también los que están a cero, en orden alfabético (`compararNombres`).
- Por cada gasto: se suma `importeCentimos` al pagador y se resta a cada participante su parte de `repartirIgual` (reglas 4 y 8). Todo en céntimos enteros.
- Positivo: le deben. Negativo: debe. Siempre suman cero (regla 9).
- **Decisión:** todavía no existe la orden para registrar pagos y el fichero del grupo no los guarda, así que el saldo sale solo de los gastos. Cuando existan los pagos, `calcularSaldos` tiene que sumar lo que cada miembro ha pagado a otros y restar lo que ha recibido (regla 8). Así se cumple el escenario de liquidar, registrar los pagos y que una liquidación nueva salga vacía.

## Algoritmo de la liquidación

`liquidar(saldos: readonly Saldo[]): PagoPropuesto[]` en `src/dominio/liquidacion.ts`, con `PagoPropuesto = { paga: string; recibe: string; centimos: number }`. Es una función pura.

1. Si los saldos no suman cero, lanza `Error("Los saldos tienen que sumar cero y suman <total> céntimos.")`. Es un error de programación, no del usuario: con saldos de `calcularSaldos` no puede pasar.
2. Se descartan los saldos a cero y se ordenan los demás alfabéticamente, para que el resultado sea determinista.
3. **Fundamento:** si los n saldos distintos de cero se separan en k subgrupos que suman cero cada uno, bastan n − k pagos (k − 1 en cada subgrupo de k miembros), y ninguna liquidación usa menos. Por eso la lista más corta es la que sale de la separación con más subgrupos.
4. **Separación exacta**, siempre y sin límite de miembros. Es programación dinámica sobre los subconjuntos (máscaras de bits), es decir, se prueban todas las combinaciones:
   - `suma[m]` es la suma de los saldos del conjunto `m`.
   - `mejor[m] = max_{i ∈ m} mejor[m \ {i}] + (suma[m] === 0 ? 1 : 0)`.
   - Para reconstruirla se parte del conjunto completo y se quita cada vez el saldo de índice más bajo que mantiene el óptimo. Cada vez que lo que queda suma cero, lo quitado desde la vez anterior forma un subgrupo.
   - Coste: O(2ⁿ · n) en tiempo y O(2ⁿ) en memoria. **Decisión:** se acepta porque los grupos son pequeños. No hay límite de miembros ni ningún método de reserva que pueda proponer un pago de más: la liquidación da siempre el menor número de pagos.
5. **Saldar cada subgrupo**, de forma voraz: mientras queden saldos positivos y negativos, quien más debe paga a quien más le deben el mínimo de los dos importes. Los empates se deshacen por orden alfabético. Cada pago deja a cero al menos a uno de los dos, y el último a los dos, así que un subgrupo de k miembros necesita como mucho k − 1 pagos. Como el subgrupo no se puede separar en otros más pequeños que sumen cero, tampoco se puede saldar con menos: este paso nunca añade pagos de más.
6. Los pagos de todos los subgrupos se juntan y se ordenan por `centimos` de mayor a menor, después por `paga` y por último por `recibe` (con `compararNombres`).

Todos los pagos propuestos tienen `centimos > 0` y `paga !== recibe`.

## Piezas y capas

- `src/dominio/saldo.ts`: `calcularSaldos`. Importa solo de `./gasto.ts` (`repartirIgual`, `compararNombres`, `GrupoConGastos`).
- `src/dominio/liquidacion.ts`: `liquidar` y `PagoPropuesto`. Importa solo de `./gasto.ts` y `./saldo.ts`.
- `src/ordenes/liquidar.ts`: exporta `USO_LIQUIDAR = 'liquidar "<grupo>"'` y la `Orden` `liquidar`. Lee el argumento con `leerArgumentos(args, [])`, carga el grupo con `leerGrupo`, calcula los saldos y la liquidación y redacta la salida. No contiene reglas de dominio.
- `src/cli.ts`: añade una fila a `ORDENES` con `palabras: ["liquidar"]`, `uso: USO_LIQUIDAR` y la descripción `propone la lista más corta de pagos que deja las cuentas a cero`. Con eso sale en `ayuda`.
- `ARCHITECTURE.md`: añadir `saldo.ts (saldos)` y `liquidacion.ts (pagos propuestos)` a la lista de `src/dominio/`.
- No hace falta tocar `src/almacen.ts` ni el formato de los ficheros.

## Casos límite

- **Grupo sin gastos**, o gastos cuyo pagador es su único participante: todos los saldos son cero y la salida es el mensaje de cuentas a cero.
- **Miembro que no paga ni participa en ningún gasto:** saldo cero, no aparece en ningún pago.
- **Varios gastos que se compensan:** cuenta el saldo neto, no los gastos uno a uno. Ejemplo: Cena de 30 € que paga Ana entre todos y Taxi de 20 € que paga Bea entre Bea y Carlos dan Ana +20, Bea 0 y Carlos −20, así que sale solo `Carlos paga 20,00 € a Ana`.
- **Subgrupos independientes que el método voraz no ve:** con saldos Ana +4, Bea −3, Carlos −2, Dani −2 y Eva +3, el voraz aplicado a todos daría 4 pagos. Lo correcto son 3, porque {Ana, Carlos, Dani} y {Bea, Eva} suman cero por separado.
- **Céntimos:** todo se calcula en enteros. Los céntimos sobrantes de un gasto ya van en las partes (regla 4), así que la liquidación no redondea nada.
- **Liquidar dos veces** da el mismo resultado: no cambia nada y es determinista.

## Cómo se prueba

Todo con vitest. `pnpm typecheck` y `pnpm test` tienen que pasar.

`tests/liquidacion.test.ts` prueba las funciones puras:

- **`calcularSaldos`:**
  - Cena de 10,00 € que paga Ana entre Ana, Bea y Carlos, con los miembros guardados en otro orden: da Ana +666, Bea −333 y Carlos −333, en orden alfabético.
  - Taxi de 20,00 € que paga Bea entre Bea y Carlos: Ana queda a 0, Bea a +1000 y Carlos a −1000.
  - Sin gastos: todo a 0.
- **`liquidar`:**
  - Con todos los saldos a cero devuelve `[]`.
  - Con Ana +666, Bea −333 y Carlos −333 da `[Bea→Ana 333, Carlos→Ana 333]`, en ese orden: mismo importe, así que manda quien paga.
  - Con importes distintos, el mayor va primero aunque su pagador vaya después en el alfabeto. Por ejemplo, Ana +500, Bea −200 y Carlos −300 dan `[Carlos→Ana 300, Bea→Ana 200]`.
  - Con los saldos del ejemplo del voraz (Ana +4, Bea −3, Carlos −2, Dani −2, Eva +3) salen 3 pagos y, aplicados, dejan todo a cero.
  - Si los saldos no suman cero, lanza un error que contiene `suman 1 céntimos`.
- **Propiedad contra fuerza bruta:** 300 casos de 2 a 7 miembros con saldos entre −10 y 10, generados con un generador congruencial lineal de semilla fija (7) para que sean reproducibles. En cada caso:
  - aplicar los pagos deja todos los saldos a cero;
  - todos los pagos tienen importe positivo y van entre miembros distintos;
  - el número de pagos es igual al mínimo calculado aparte: n distintos de cero menos el mayor número de bloques que suman cero, probando todas las particiones.

`tests/liquidar.test.ts` prueba la orden a través de `ejecutar`, con una carpeta temporal en `CUENTAS_DIR` (`mkdtempSync`, que se borra en `afterEach`). Los gastos se anotan con la propia CLI (`grupo crear`, `gasto anotar`):

- Cena de 10,00 € que paga Ana en Piso Lavapiés (Ana, Bea, Carlos): la salida es exactamente `"Bea paga 3,33 € a Ana\nCarlos paga 3,33 € a Ana"`, con código 0.
- Cena de 30 € de Ana y Taxi de 20 € de Bea entre Bea y Carlos, liquidando con `piso lavapies` en minúsculas y sin tilde: sale `Carlos paga 20,00 € a Ana`.
- Sin gastos: `{ codigo: 0, salida: "Las cuentas están a cero." }`.
- El fichero del grupo queda idéntico byte a byte después de liquidar.
- Errores de uso:
  - sin argumentos;
  - `Piso Lavapiés` en dos argumentos;
  - `--todo`.

  En los tres: código 1, el mensaje de la tabla y la línea de uso.
- Grupo inexistente: `{ codigo: 1, salida: 'No existe un grupo con el nombre "Viaje a Oporto".' }`.
- `ayuda` contiene `liquidar "<grupo>"`.

Prueba a mano, con `CUENTAS_DIR` apuntando a una carpeta temporal:

```bash
export CUENTAS_DIR=$(mktemp -d)
pnpm cuentas grupo crear Viaje --miembros Ana,Bea,Carlos,Dani,Eva
pnpm cuentas gasto anotar Viaje Cena --importe 10 --pagador Ana --participantes Bea,Carlos
pnpm cuentas gasto anotar Viaje Hotel --importe 7 --pagador Eva --participantes Dani
pnpm cuentas liquidar Viaje
# Dani paga 7,00 € a Eva
# Bea paga 5,00 € a Ana
# Carlos paga 5,00 € a Ana
```
