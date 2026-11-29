# SPEC: reparto desigual de gastos

Este documento reúne lo necesario para reconstruir desde cero la feature de anotar gastos repartidos de forma desigual. Da por hechas las convenciones de `AGENTS.md`, el glosario de `CONTEXT.md`, las reglas de `docs/domain-model.md` y las capas de `ARCHITECTURE.md`. Parte de la orden `gasto anotar` con reparto a partes iguales, que ya existe.

## Objetivo

Hasta ahora, `gasto anotar` solo repartía un gasto a partes iguales entre todos los miembros o entre los de `--participantes`. Con esta feature acepta también:

- `--porcentajes Ana=50,Bea=30,Carlos=20`: cada participante paga su porcentaje del importe.
- `--partes Ana=2,Bea=1`: cada participante paga en proporción a sus partes. En el ejemplo, Ana paga el doble que Bea.

En los dos casos, los participantes son exactamente los que aparecen en la lista. El mensaje de confirmación tiene el mismo formato que en el reparto a partes iguales.

## Términos

Se añaden a `CONTEXT.md`:

- **Reparto**: cómo se divide el importe de un gasto entre sus participantes: a partes iguales, por porcentajes o por partes.
- **Peso**: número entero que dice cuánto le toca a un participante frente a los demás: su porcentaje o su número de partes. Con `--partes Ana=2,Bea=1`, el peso de Ana es 2. No es lo mismo que **Parte**, que sigue siendo el dinero que le toca a cada participante. En el código se habla de "pesos" para no confundirlos, aunque la opción de la CLI se llame `--partes`.

## Uso de la CLI

```text
gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]
```

- Ese texto es `USO_GASTO_ANOTAR`. Aparece en la ayuda y detrás de cada error de uso (`Uso: pnpm cuentas …`).
- La descripción de la orden en la ayuda es: `anota un gasto, a partes iguales o según la lista`.
- La ayuda pone el uso de cada orden en su línea, sangrado con 2 espacios, y la descripción en la línea siguiente, sangrada con 6. Con el uso nuevo, el formato anterior en dos columnas quedaba demasiado ancho.
- Las opciones se leen con `leerArgumentos`, así que valen `--partes Ana=2,Bea=1` y `--partes=Ana=2,Bea=1`. El nombre de la opción termina en el primer `=` y el resto es el valor.

### Formato del valor

- Es una lista separada por comas. La orden la parte por `,` y pasa al dominio las entradas sin interpretar.
- Cada entrada es `Nombre=valor`. Se parte por el primer `=`. Al nombre se le aplica `normalizarNombre` y al valor se le quitan los espacios: `" béa = 80 "` vale como Bea con 80.
- El nombre se resuelve igual que en `--participantes`, sin distinguir mayúsculas, tildes ni espacios, y se guarda tal como está en el grupo: `béa` → `Bea`.

### Mensaje de confirmación

Es igual que en el reparto a partes iguales:

```text
Gasto <id> anotado en "<grupo>": "<concepto>", <importe>, pagado por <pagador>. Partes: <Miembro importe>, … y <Miembro importe>.
```

Las partes van por orden alfabético, el de la regla 13 (sin mayúsculas ni tildes), y no en el orden en que se escribieron. Se enumeran con `enumerar`, que pone "y", o "e" delante del sonido i.

Ejemplos:

- `--importe 10,00 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20` da `Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.`
- `--importe 100 --pagador Carlos --partes=bea=1,ana=2` da `Partes: Ana 66,67 € y Bea 33,33 €.` Carlos paga y no participa.

## Reglas de dominio

Se añaden a `docs/domain-model.md` como reglas 14 y 15. La regla 4 pasa a decir "Si no se indica otro reparto, …" y la 13 se aplica a las reglas 4 y 15.

- **Regla 14.** Un gasto se puede repartir por porcentajes o por partes.
  - Los participantes son los de la lista, cada uno con su peso: un número entero mayor que cero.
  - Los porcentajes suman exactamente 100. Las partes pueden sumar cualquier cantidad.
  - Un gasto usa una sola forma: participantes a partes iguales, porcentajes o partes.
- **Regla 15.** A cada participante le toca la parte entera de `importe × peso ÷ suma de pesos`.
  - Los céntimos que sobran se reparten por el mayor resto: van de uno en uno a quien más ha perdido al redondear hacia abajo, es decir, a quien tenga mayor resto de `importe × peso` entre la suma de pesos.
  - Si dos participantes tienen el mismo resto, va antes el primero por orden alfabético (regla 13).
  - Ejemplo: 1,00 € con Ana=1 y Bea=2 son 0,33 € para Ana y 0,67 € para Bea. A Ana le tocan 33,33 céntimos y a Bea 66,67. Las partes enteras son 33 y 66, y el céntimo que sobra va a Bea, que pierde 0,67 frente a los 0,33 de Ana.
  - El reparto a partes iguales es el caso en que todos los pesos son 1: todos los restos empatan y los sobrantes van por orden alfabético, como en la regla 4.

Siguen valiendo:

- Regla 5: las partes suman exactamente el importe.
- Regla 7: los participantes son miembros del grupo, sin repetir.
- El pagador puede no estar en la lista. En ese caso paga y no le toca parte.

## Decisiones tomadas

1. **Los céntimos sobrantes van por el mayor resto y, si hay empate, por orden alfabético.** Cada céntimo que sobra va a quien más ha perdido al redondear hacia abajo, así que cada parte queda lo más cerca posible de lo que le toca de verdad: 1,00 € con Ana=1 y Bea=2 son 0,33 € para Ana y 0,67 € para Bea. Con pesos iguales todos los restos empatan, así que el reparto a partes iguales sigue saliendo de la misma función con todos los pesos a 1 y da lo mismo que la regla 4. Siempre sobran menos céntimos que participantes, así que nadie recibe más de un céntimo sobre su parte entera. Se descartó repartir los sobrantes solo por orden alfabético porque el céntimo podía ir a quien tiene menos peso (0,34 € y 0,66 € en el ejemplo).
2. **Los pesos son enteros.** Los porcentajes con decimales (`33,33`) no se admiten y se pueden sustituir por partes (`1,1,1`). Así nunca se calcula con decimales.
3. **El peso 0 se rechaza.** Quien no paga no va en la lista.
4. **El cálculo usa `BigInt`.** `importe × peso` podría pasar de `Number.MAX_SAFE_INTEGER`. El resultado se convierte a `number`, lo que es seguro porque cada parte es como mucho el importe.
5. **Las formas son excluyentes.** Las tres opciones van por separado. Combinarlas es un error de uso de la orden y, en el dominio, un error de datos.
6. **No se guardan las partes, solo los pesos.** Las partes se recalculan siempre con `partesDelGasto`, igual que antes con `repartirIgual`.
7. **El formato del fichero es compatible hacia atrás.** El campo `reparto` es opcional. Si no está, el gasto va a partes iguales. Los gastos a partes iguales nuevos tampoco lo escriben.

## Diseño por capas

### `src/dominio/gasto.ts` (funciones puras)

```ts
export type FormaDeReparto = "porcentajes" | "partes";
export interface Reparto { forma: FormaDeReparto; pesos: number[] } // pesos[i] es el de participantes[i]
export interface Gasto { id; concepto; importeCentimos; pagador; participantes: string[]; reparto?: Reparto }

export interface DatosDelGasto {
  concepto: string; importe: string; pagador: string;
  participantes?: readonly string[];                                   // como mucho uno de estos dos
  reparto?: { forma: FormaDeReparto; entradas: readonly string[] };   // entradas "Nombre=valor"
}

export function repartirPorPesos(importeCentimos: number, participantes: readonly string[], pesos: readonly number[]): Parte[];
export function repartirIgual(importeCentimos: number, participantes: readonly string[]): Parte[]; // = pesos a 1
export function partesDelGasto(gasto: Gasto): Parte[];  // igual si no hay reparto; si lo hay, por pesos
```

- `repartirPorPesos` calcula con `BigInt`, para cada participante, la parte entera `(importe * peso) / total` y el resto `(importe * peso) % total`.
  - Los sobrantes son el importe menos la suma de las partes enteras.
  - Ordena a los participantes por resto, de mayor a menor, y en caso de empate con `compararNombres`. Da un céntimo más a cada uno de los primeros, en ese orden, hasta repartir los sobrantes.
  - Los restos se comparan directamente porque todos tienen el mismo divisor (`total`).
  - Devuelve las partes en orden alfabético, no en el orden de los restos.
- `anotarGasto` funciona así:
  - Si recibe a la vez `participantes` y `reparto`, falla.
  - Con `reparto`, lee las entradas, resuelve los nombres con la misma `resolverParticipantes` de `--participantes` y comprueba la suma.
  - El gasto lleva `participantes` en el orden escrito y `reparto: { forma, pesos }` en ese mismo orden.
  - Sin `reparto`, el gasto no lleva esa clave.
  - Como antes, no cambia el grupo que recibe.

### `src/ordenes/gasto-anotar.ts`

- Las opciones permitidas son `importe`, `pagador`, `participantes`, `porcentajes` y `partes`.
- Si hay más de una de `participantes`, `porcentajes` y `partes`, devuelve un error de uso.
- Si hay `--porcentajes` o `--partes`, pasa `reparto: { forma, entradas: valor.split(",") }`.
- El mensaje de confirmación se construye con `partesDelGasto(gasto)`.

### `src/almacen.ts`

`problemaDelGasto` valida `reparto` si el gasto lo tiene:

- es un objeto;
- `forma` es `"porcentajes"` o `"partes"`;
- `pesos` es una lista con tantos elementos como `participantes`;
- cada peso es un entero seguro mayor que cero;
- la suma es un entero seguro y, en porcentajes, vale exactamente 100.

Si algo falla, `leerGrupo` devuelve `ilegible` con el detalle `el reparto del gasto <id> no es válido`.

### Formato guardado

```json
{
  "id": 1,
  "concepto": "Compra",
  "importeCentimos": 1000,
  "pagador": "Ana",
  "participantes": ["Ana", "Bea", "Carlos"],
  "reparto": { "forma": "porcentajes", "pesos": [50, 30, 20] }
}
```

`participantes` y `pesos` van en el orden en que se escribieron. Por ejemplo, `--partes bea=1,ana=2` se guarda como `["Bea", "Ana"]` y `[1, 2]`.

### Documentos a actualizar

- `CONTEXT.md`: los términos Reparto y Peso.
- `docs/domain-model.md`: el concepto Gasto, la regla 4 y la 13, las reglas 14 y 15, y los casos límite de abajo.
- `ARCHITECTURE.md`: el campo `reparto` del fichero, que las partes salen de `partesDelGasto` y que `leerGrupo` valida el reparto.

## Errores

En todos los errores la orden devuelve `codigo: 1` y el fichero del grupo no cambia. El orden de comprobación es: entradas una a una (nombre vacío, falta `=`, valor), después miembros y repetidos, después la suma.

| Caso | Mensaje |
|---|---|
| Más de una forma | `Usa solo una de estas opciones: --participantes y --partes.` (las opciones que haya, enumeradas), con el uso detrás |
| Dominio con `participantes` y `reparto` a la vez | `Indica los participantes o el reparto, no los dos.` |
| Entrada con el nombre vacío (`=2`, `Ana=2,,Bea=1`) | `Hay un nombre vacío en la lista de partes.` / `… de porcentajes.` |
| Entrada sin `=` | `Falta la parte de Bea. Escríbelo así: Bea=2.` / `Falta el porcentaje de Ana. Escríbelo así: Ana=50.` |
| Valor que no es un entero mayor que cero (`0`, `-1`, `1.5`, `50,5`, vacío) | `La parte de Ana tiene que ser un número entero mayor que cero, no "-1".` / `El porcentaje de Ana tiene que ser …` |
| Nombre que no es del grupo | `"Dani" no es miembro del grupo "Piso Lavapiés".` |
| Nombre repetido (`Ana=50,ana=50`) | `Ana aparece más de una vez entre los participantes.` |
| Porcentajes que no suman 100 | `Los porcentajes suman 90 % y tienen que sumar 100 %.` (con la suma real) |
| Suma de partes que no es un entero seguro | `Las partes son demasiado grandes.` |
| Fichero con un reparto imposible | `El grupo "Piso Lavapiés" no se puede leer: el reparto del gasto 1 no es válido.` |

Desde la CLI, `--porcentajes Ana=50,5,Bea=49,5` se parte por comas en `Ana=50`, `5`, … y el error es `Falta el porcentaje de 5. Escríbelo así: 5=50.` Es aceptable porque los porcentajes son enteros, aunque el mensaje no sea el ideal.

## Casos límite

- **El importe no se divide exacto.** Sobran menos céntimos que participantes y van a quien tenga mayor resto, aunque vaya después por orden alfabético: 1,00 € con Ana=1 y Bea=2 son 0,33 € para Ana y 0,67 € para Bea.
- **Restos empatados.** Desempata el orden alfabético. 0,02 € con Ana=1, Bea=1 y Carlos=1: a cada uno le tocan 0,67 céntimos, las partes enteras son 0 y los tres restos empatan, así que los 2 céntimos van a Ana y a Bea.
- **Mayor resto con empate parcial.** 0,05 € con Ana=1, Bea=1 y Carlos=2: les tocan 1,25, 1,25 y 2,5 céntimos y las partes enteras son 1, 1 y 2. Sobra 1 céntimo, que va a Carlos por tener el mayor resto (0,5 frente a 0,25). Quedan 1, 1 y 3 céntimos.
- **Todos los pesos son iguales.** El resultado es idéntico al de partes iguales: 10,00 € con 1,1,1 son 3,34 €, 3,33 € y 3,33 €.
- **Un solo participante al 100 % o con cualquier número de partes.** Se lleva todo el importe.
- **El pagador no está en la lista.** Paga, pero no le toca parte.
- **Importe y pesos muy grandes.** `MAX_SAFE_INTEGER` céntimos con pesos `MAX_SAFE_INTEGER - 1` y `1` se reparte exacto, sin perder precisión.
- **Ficheros anteriores.** Un gasto sin `reparto` sigue leyéndose a partes iguales. Después de un gasto por partes se pueden anotar gastos a partes iguales, que no escriben `reparto`, y los identificadores siguen la regla 12.

## Cómo se prueba

Para verificar: `pnpm typecheck` y `pnpm test`. A mano, con `CUENTAS_DIR` apuntando a una carpeta temporal:

```bash
pnpm cuentas grupo crear Piso --miembros Ana,Bea,Carlos
pnpm cuentas gasto anotar Piso Cena --importe 10 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20
pnpm cuentas gasto anotar Piso Hotel --importe 10 --pagador Ana --partes Ana=2,Bea=1   # Ana 6,67 € y Bea 3,33 €
pnpm cuentas ayuda
```

### Tests del dominio (`tests/gasto.test.ts`)

- **`repartirPorPesos`:**
  - 50/30/20 de 10,00 € da 500, 300 y 200 aunque los nombres lleguen desordenados.
  - Con pesos 2 y 1, 9,00 € da 600 y 300.
  - Sobrantes por mayor resto: 100 con Ana=1 y Bea=2 da 33 y 67, aunque Ana va antes por orden alfabético. 5 con Ana=1, Bea=1 y Carlos=2 da 1, 1 y 3.
  - Desempate por orden alfabético: 1000 con pesos 1,1,1 entre Bea, Ángel y carlos da 334 para Ángel y 333 para los demás. 2 con pesos 1,1,1 entre Ana, Bea y Carlos da 1, 1 y 0.
  - Propiedad: para muchos importes y conjuntos de pesos, las partes suman el importe, cada una está entre su parte entera y su parte entera + 1, y nadie que reciba un céntimo de más tiene un resto menor que alguien que no lo recibe.
  - Precisión con `MAX_SAFE_INTEGER`.
- **`partesDelGasto`:** sin `reparto` reparte a partes iguales y con `reparto` por pesos.
- **`anotarGasto` con reparto:**
  - Por porcentajes resuelve los nombres (`carlos=20`, `" béa = 80 "` → `Carlos` y `Bea`, `pesos: [20, 80]`).
  - Por partes.
  - Un solo participante al 100 %.
  - Cada error de la tabla, con el mensaje exacto.

### Tests de la CLI (`tests/gasto-anotar.test.ts`)

Van a través de `ejecutar` y con una carpeta temporal en `CUENTAS_DIR`:

- **Escenario 14.** Por porcentajes, con la salida exacta y el gasto guardado con `reparto`.
- **Escenario 15.** Por partes con `--partes=bea=1,ana=2` y pagador que no participa: la salida es `Ana 66,67 € y Bea 33,33 €` y se guarda en el orden escrito.
- **Escenario 16.** Después de un gasto por partes, otro a partes iguales recibe el id 2 y no lleva `reparto`.
- **Escenario 17.** Cada reparto no válido devuelve su mensaje exacto y deja el fichero byte a byte igual. Combinar formas da un error de uso con el texto de uso completo.
- **Escenario 18.** Un fichero con una forma desconocida, un número de pesos distinto del de participantes, un peso 0 o porcentajes que no suman 100 se da por ilegible y no se modifica.

### Test de la ayuda (`tests/cli.test.ts`)

La ayuda contiene el uso completo de `gasto anotar` con las tres opciones.
