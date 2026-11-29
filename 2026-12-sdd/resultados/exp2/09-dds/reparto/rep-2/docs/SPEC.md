# Spec: gastos repartidos de forma desigual

`gasto anotar` reparte un gasto a partes iguales (como hasta ahora), por porcentajes o por partes. Este documento basta para reconstruir la feature desde la versión en la que solo existía el reparto a partes iguales. Usa los términos de `CONTEXT.md` y las reglas de `docs/domain-model.md`.

## 1. Comportamiento

### Uso

```text
pnpm cuentas gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]
```

Esta línea es la constante `USO_GASTO_ANOTAR`. Sale en la ayuda y después de cada error de uso. En la ayuda, la descripción de la orden es: `anota un gasto a partes iguales, por porcentajes o por partes`.

### Las tres formas de repartir

| Opción | Participantes | Partes |
|---|---|---|
| ninguna | todos los miembros del grupo | a partes iguales (regla 4) |
| `--participantes Ana,Bea` | los de la lista | a partes iguales (regla 4) |
| `--porcentajes Ana=50,Bea=30,Carlos=20` | los de la lista | según el porcentaje de cada uno, que tienen que sumar 100 |
| `--partes Ana=2,Bea=1` | los de la lista | según el número de partes: a Ana le toca el doble que a Bea |

- Las tres opciones de reparto se excluyen entre sí. Escribir dos (por ejemplo `--participantes` y `--partes`, o `--porcentajes` y `--partes`) es un error de uso.
- Como cualquier opción, se pueden escribir como `--partes Ana=2,Bea=1` o como `--partes=Ana=2,Bea=1`. El nombre de la opción termina en el primer `=`.
- Los nombres se resuelven igual que con `--participantes`: se quitan los espacios de sobra y no se distinguen mayúsculas, tildes ni signos (`bea` es `Bea`). Se guardan con el nombre que tiene el miembro en el grupo.
- Los participantes se guardan en el orden de la lista, no ordenados.
- El pagador puede no estar en la lista. Entonces paga, pero no le toca parte.

### Mensaje de confirmación

Es igual en las tres formas de repartir. Las partes salen en orden alfabético (regla 13) y se enumeran con `enumerar`:

```text
Gasto 1 anotado en "Piso Lavapiés": "Compra", 10,00 €, pagado por Ana. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.
Gasto 1 anotado en "Piso Lavapiés": "Luz", 10,00 €, pagado por Carlos. Partes: Ana 6,67 € y Bea 3,33 €.
```

El segundo mensaje sale de `--partes=bea=1, ana=2`.

## 2. Reglas de dominio

En `docs/domain-model.md`, añadir el reparto al concepto **Gasto** de "Core Concepts" (`concepto, importe, pagador, participantes y reparto`) y cambiar o añadir estas reglas:

- **Regla 4:** "Si no se indica otro reparto, un gasto se reparte a partes iguales…". El resto no cambia.
- **Regla 13:** el orden alfabético vale para la regla 4 y para los empates de la regla 14.
- **Regla 14:** Un gasto también se puede repartir por porcentajes o por partes. Cada participante tiene un **peso**, que es su porcentaje o su número de partes. A cada uno le toca `importe × peso / suma de los pesos`, redondeado hacia abajo al céntimo. Los céntimos sobrantes se reparten de uno en uno a quien más ha perdido al redondear (el mayor resto). Si dos restos empatan, va antes el primero por orden alfabético. Ejemplo: 1,00 € por partes, con Ana 1 y Bea 2, son 0,33 € para Ana y 0,67 € para Bea: a Ana le tocan 33,33… céntimos y a Bea 66,66…, así que el céntimo que sobra es para Bea.
- **Regla 15:** En un reparto por porcentajes o por partes, los participantes son los que tienen peso. Cada peso es un número entero mayor que cero, y los porcentajes suman exactamente 100.
- La regla 5 (las partes suman exactamente el importe) sigue valiendo.
- En "Edge Cases", el reparto por porcentajes o por partes que no se divide exacto: sobran menos céntimos que participantes y nadie recibe más de un céntimo sobre lo que le toca redondeado hacia abajo. Los sobrantes van al mayor resto y, si hay empate, por orden alfabético.

Escenario importante: una compra de 10,00 € que paga Ana, por porcentajes (Ana 50, Bea 30 y Carlos 20), da 5,00 €, 3,00 € y 2,00 €.

Glosario (`CONTEXT.md`):

- **Gasto:** añadir que tiene reparto.
- **Reparto:** cómo se divide un gasto entre sus participantes: a partes iguales, por porcentajes o por partes.
- **Peso:** lo que pesa cada participante en un reparto por porcentajes o por partes, es decir, su porcentaje o su número de partes. No confundirlo con su **Parte**, que es el dinero que le toca. Por eso en el código el número de `--partes` se llama `peso` y nunca `parte`.

## 3. Decisiones tomadas

1. **Redondeo:** a cada uno le toca su parte redondeada hacia abajo, y cada céntimo que sobra va a quien más ha perdido al redondear (método del mayor resto). Así nadie paga más de lo justo por estar antes en el alfabeto. El orden alfabético solo desempata restos iguales. Con todos los pesos iguales, todos los restos empatan y el resultado es idéntico al de la regla 4. Por eso `repartirIgual` puede seguir llamando a `repartirPorPesos` con pesos 1.
2. **Solo enteros:** no hay porcentajes con decimales (33,33 %). La coma ya separa los elementos de la lista, y con enteros nunca se calcula con decimales (regla 1). Para tres partes iguales se reparte a partes iguales o por partes.
3. **Peso 0 no vale:** para que alguien no participe, se le deja fuera de la lista.
4. **Una sola opción de reparto:** escribir dos es un error de uso. No se combinan ni se elige una de las dos.
5. **Precisión:** `importe × peso` se calcula con `BigInt`, porque puede pasar de `Number.MAX_SAFE_INTEGER`. El resultado de cada parte cabe siempre en un `number` entero.
6. **Guardado:** los pesos se guardan como una lista en el mismo orden que `participantes`, y no como un objeto con los nombres de clave. Así se evitan las claves raras (`__proto__`) y no se duplican los nombres. Las partes no se guardan, se recalculan (ver §4).
7. **Compatibilidad:** un gasto sin `reparto` va a partes iguales. Los ficheros anteriores se leen sin cambios, y los gastos a partes iguales nuevos tampoco llevan el campo.
8. **Dónde se lee cada cosa:** la orden separa `Ana=50` en nombre y texto del peso, y solo comprueba que haya un `=`. El dominio valida los nombres, los números y la suma.

## 4. Datos

En el fichero del grupo, un gasto repartido de forma desigual tiene el campo `reparto`:

```json
{
  "id": 1,
  "concepto": "Compra",
  "importeCentimos": 1000,
  "pagador": "Ana",
  "participantes": ["Ana", "Bea", "Carlos"],
  "reparto": { "tipo": "porcentajes", "pesos": [50, 30, 20] }
}
```

- `tipo` es `"porcentajes"` o `"partes"`.
- `pesos` tiene un entero seguro mayor que cero por participante, en el mismo orden. Si el tipo es `porcentajes`, suman 100.
- Si no hay `reparto`, el gasto va a partes iguales.
- `leerGrupo` valida el `reparto` cuando existe. Si no es válido (tipo desconocido, número de pesos distinto del de participantes, un peso que no es entero o no es positivo, o porcentajes que no suman 100), devuelve `ilegible` con el detalle `el reparto del gasto <id> no es válido`. La orden muestra entonces `El grupo "<grupo>" no se puede leer: el reparto del gasto <id> no es válido.`
- Actualizar `ARCHITECTURE.md`: las partes se recalculan con `partesDelGasto` (antes era `repartirIgual`), y hay que describir el campo `reparto`.

## 5. Diseño por capas

### `src/dominio/gasto.ts` (funciones puras)

```ts
export type TipoDeReparto = "porcentajes" | "partes";
export interface Reparto { tipo: TipoDeReparto; pesos: number[] }
export interface PesoEscrito { nombre: string; peso: string }   // "Ana=50" → { nombre: "Ana", peso: "50" }

interface Gasto { /* … */ reparto?: Reparto }
interface DatosDelGasto { /* … */ participantes?: readonly string[]; reparto?: { tipo: TipoDeReparto; pesos: readonly PesoEscrito[] } }

export function repartirIgual(importeCentimos, participantes): Parte[]          // = repartirPorPesos con pesos 1
export function repartirPorPesos(importeCentimos, participantes, pesos): Parte[] // regla 14; devuelve las partes en orden alfabético
export function partesDelGasto(gasto: Gasto): Parte[]                          // según gasto.reparto
```

Algoritmo de `repartirPorPesos`:

1. Emparejar cada participante con su peso y ordenar los pares con `compararNombres`.
2. Calcular `total = Σ pesos`. Para cada participante, con `BigInt`, `centimos = (importe × peso) / total` (división entera) y `resto = (importe × peso) mod total`. Todos los restos tienen el mismo denominador (`total`), así que se comparan como enteros, sin decimales.
3. Calcular `sobrantes = importe − Σ centimos`. Ordenar a los participantes por `resto` de mayor a menor y, si empatan, con `compararNombres`. Los `sobrantes` primeros de ese orden reciben un céntimo más. Siempre hay menos sobrantes que participantes, así que nadie recibe dos.
4. Devolver las partes en orden alfabético (paso 1), no en el orden del paso 3.

`anotarGasto` hace estas comprobaciones, en este orden:

1. Concepto, importe y pagador, sin cambios.
2. Si llegan a la vez `participantes` y `reparto`, falla con `Indica los participantes o el reparto, no los dos.` La CLI no llega a este caso, pero el dominio se protege.
3. Si hay `reparto`, resuelve los nombres con la misma función que `--participantes`, con sus mismos errores. Después lee cada peso: quita los espacios y exige `/^\d+$/`, un entero seguro y mayor que 0. Si son porcentajes, comprueba que la suma sea 100.
4. Guarda `reparto: { tipo, pesos }` solo cuando hay reparto. Un gasto a partes iguales no lleva la clave.

### `src/ordenes/gasto-anotar.ts`

- Opciones permitidas: `importe`, `pagador`, `participantes`, `porcentajes` y `partes`.
- Si hay más de una opción de reparto, es un error de uso.
- `--porcentajes` o `--partes` se separan por `,`. Cada trozo se parte por su primer `=`. Si un trozo no tiene `=`, es un error de uso.
- El mensaje de confirmación usa `partesDelGasto(gasto)`.

### `src/almacen.ts`

Valida el `reparto` como se describe en §4.

## 6. Mensajes de error

Ninguno guarda nada: el fichero queda igual, byte a byte. Todos salen con `codigo: 1`. Los marcados con "+ uso" van seguidos de `\nUso: pnpm cuentas <USO_GASTO_ANOTAR>`.

| Caso | Mensaje |
|---|---|
| Dos opciones de reparto | `Usa solo una de estas opciones: --participantes, --porcentajes o --partes.` + uso |
| Elemento sin `=` | `"Bea" no es válido en --partes. Escribe cada participante con un igual y un número, por ejemplo Ana=2.` + uso (con `--porcentajes`, el ejemplo es `Ana=50`; el elemento sale sin espacios de sobra) |
| Porcentaje no válido (`0`, `50.5`, vacío, `-1`, letras) | `El porcentaje de Ana tiene que ser un número entero mayor que cero, no "50.5".` |
| Número de partes no válido | `El número de partes de Ana tiene que ser un número entero mayor que cero, no "0".` |
| Porcentajes que no suman 100 | `Los porcentajes suman 90 % y tienen que sumar 100 %.` (con la suma real, por ejemplo `80 %` o `120 %`) |
| Nombre que no es miembro | `"Dani" no es miembro del grupo "Piso Lavapiés".` |
| Nombre repetido (`Ana=50,ana=50`) | `Ana aparece más de una vez entre los participantes.` |
| Nombre vacío (`=50`) | `Hay un nombre vacío en la lista de participantes.` |

Los mensajes de peso usan el nombre del miembro tal como está en el grupo y el valor escrito sin espacios de sobra. Primero se validan todos los nombres, luego los pesos uno a uno y al final la suma.

## 7. Casos límite

- **El céntimo va al mayor resto, no al primero del alfabeto:** 1,00 € con Ana 1 y Bea 2. Les tocan 33,33… y 66,66… céntimos, que redondeados hacia abajo son 33 y 66, con restos 1/3 y 2/3. El céntimo que sobra es para Bea: Ana 0,33 € y Bea 0,67 €. Por orden alfabético habría ido a Ana.
- **Empate de restos:** 1,00 € por partes, con Ángel 1, Bea 1, carlos 1 y Dani 3. Redondeado hacia abajo da 16, 16, 16 y 50 céntimos, con restos 4/6, 4/6, 4/6 y 0, y sobran 2 céntimos. Ángel, Bea y carlos empatan, así que los sobrantes van por orden alfabético sin mayúsculas ni tildes: Ángel 0,17 €, Bea 0,17 €, carlos 0,16 € y Dani 0,50 €.
- **Pesos iguales en cualquier escala** (3, 3, 3, 3): todos los restos empatan y da lo mismo que a partes iguales.
- **Un solo participante:** con `--porcentajes Ana=100` o `--partes Ana=7`, Ana se lleva todo el importe.
- **Importe enorme:** `Number.MAX_SAFE_INTEGER` (9007199254740991) céntimos entre Ana 99 y Bea 1. Redondeado hacia abajo da 8917127262193581 y 90071992547409, con restos 9 y 91 sobre 100. El céntimo que sobra es para Bea, que queda con 90071992547410. No se pierde precisión y las partes suman el importe.
- **Muchas partes** (`Ana=1000000,Bea=1`): se acepta mientras cada peso sea un entero seguro.
- **Un gasto anotado por porcentajes** se puede leer después y el grupo se puede seguir ampliando con gastos nuevos.

## 8. Cómo se prueba

`pnpm typecheck` y `pnpm test`. La CLI se prueba con `ejecutar` y una carpeta temporal en `CUENTAS_DIR`.

**`tests/gasto.test.ts`**

`repartirPorPesos`:
- 1000 con 50/30/20 da 500/300/200.
- 900 con Bea=1 y Ana=2 da Ana 600 y Bea 300, en orden alfabético.
- 100 con Ana=1 y Bea=2 da Ana 33 y Bea 67. Es el caso que distingue el mayor resto del orden alfabético.
- El empate de §7: Ángel, Bea y carlos con 1 y Dani con 3, sobre 100, dan 17, 17, 16 y 50.
- Con pesos iguales, el resultado es igual al de `repartirIgual`.
- Barrido de importes de 1 a 3000 con 1 a 6 participantes y pesos variados. Comprueba que la suma es el importe, que cada parte es su valor redondeado hacia abajo o un céntimo más, y que nadie que no ha recibido céntimo tiene un resto mayor que alguien que sí lo ha recibido.
- Importe `MAX_SAFE_INTEGER` con pesos 99 y 1: valores exactos de §7.

`partesDelGasto`:
- Sin reparto, el gasto va a partes iguales.
- Con reparto, va según los pesos.

`anotarGasto` con reparto:
- Resuelve los nombres (`bea`, ` Ana `), quita espacios a los pesos y guarda los participantes en el orden de la lista con `reparto`.
- Por partes.
- A partes iguales no guarda la clave `reparto`.
- Cada error de la tabla §6 que es del dominio, más las sumas 90 y 120: `Los porcentajes suman 90 % y tienen que sumar 100 %.` y `Los porcentajes suman 120 % y tienen que sumar 100 %.`
- `participantes` y `reparto` a la vez.

**`tests/gasto-anotar.test.ts`** (a través de `ejecutar`)
- Por porcentajes: el mensaje exacto y el gasto guardado con `reparto`.
- Por partes con `--partes=bea=1, ana=2`: el mensaje exacto, los participantes `["Bea", "Ana"]` y los pesos `[1, 2]`.
- Un gasto a partes iguales no guarda `reparto`.
- Cada error de §6: código 1, el mensaje, si lleva o no la línea de uso, y que el fichero no cambia. Con `--porcentajes Ana=50,Bea=30`, el mensaje es `Los porcentajes suman 80 % y tienen que sumar 100 %.`
- Ficheros con un `reparto` no válido (tipo desconocido, número de pesos distinto, peso no entero, porcentajes que no suman 100): el error de ilegible exacto, y el fichero no se toca.
- Un grupo con un gasto por porcentajes se sigue ampliando.

**`tests/cli.test.ts`**
- La ayuda contiene la nueva línea de uso.

Los tests anteriores de reparto a partes iguales tienen que seguir pasando sin cambios. Eso demuestra que la feature es compatible con lo que había.

Prueba a mano:

```bash
export CUENTAS_DIR=$(mktemp -d)
pnpm cuentas grupo crear Piso --miembros Ana,Bea,Carlos
pnpm cuentas gasto anotar Piso Compra --importe 10 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20
pnpm cuentas gasto anotar Piso Luz --importe 10 --pagador Ana --partes Ana=2,Bea=1
```
