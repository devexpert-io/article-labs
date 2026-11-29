# SPEC: gastos repartidos de forma desigual

Esta spec describe cómo `gasto anotar` reparte un gasto **por porcentajes** o **por partes**, además de a partes iguales. Con ella se puede reconstruir la feature desde cero sobre el proyecto tal como estaba antes, que ya tenía `grupo crear` y `gasto anotar` a partes iguales.

Leer antes: `CONTEXT.md` (glosario), `docs/domain-model.md` (reglas 1–15) y `ARCHITECTURE.md` (capas y datos). Aquí se usan sus términos.

## 1. Encargo

> `gasto anotar` acepta `--porcentajes Ana=50,Bea=30,Carlos=20` para repartir por porcentajes y `--partes Ana=2,Bea=1` para repartir por partes (en el ejemplo, Ana paga el doble que Bea). Los participantes son los que aparecen en la lista. El mensaje de confirmación muestra las partes igual que con el reparto a partes iguales.

## 2. Vocabulario

- **Reparto**: cómo se divide el importe de un gasto entre sus participantes. Puede ser a partes iguales, por porcentajes o por partes.
- **Peso**: el número que tiene cada participante en un reparto desigual, es decir, su porcentaje o su número de partes. La parte de cada uno es proporcional a su peso.
- **Parte** sigue queriendo decir lo que le toca pagar a cada participante, en céntimos o en euros. En `--partes Ana=2` el 2 es un *peso*, no una *Parte*. En el código siempre se llama `peso`.

Estos tres términos van en `CONTEXT.md`. "Reparto" y "Peso" van en el glosario. "Partes (en `--partes`)" va en *Rejected / Ambiguous Terms*, con la aclaración anterior.

## 3. Comportamiento en la CLI

### Uso

```text
gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]
```

- La constante `USO_GASTO_ANOTAR` tiene exactamente ese texto, y sale en la ayuda y en los errores de uso.
- En la tabla de `src/cli.ts`, la descripción de la orden es `anota un gasto, a partes iguales, por porcentajes o por partes`.
- `leerArgumentos` admite las opciones `importe`, `pagador`, `participantes`, `porcentajes` y `partes`. Valen `--opcion valor` y `--opcion=valor`.

### Formato de `--porcentajes` y `--partes`

- El valor es una lista separada por comas de `Nombre=número`.
- Cada trozo se parte por el **último** `=`. Lo de la izquierda es el nombre y lo de la derecha el peso.
- Los espacios alrededor del nombre y del número se ignoran: `"bea=1, Ana = 2"` es válido.
- Los participantes son exactamente los de la lista, en el orden escrito. Los nombres se resuelven como los del grupo, sin distinguir mayúsculas, tildes ni espacios: `béa` es `Bea`.
- El pagador puede no estar en la lista. En ese caso paga, pero no le toca parte.

### Confirmación

El mensaje es el mismo que a partes iguales. Las partes salen por orden alfabético (regla 13) y se enumeran con `enumerar`:

```text
$ pnpm cuentas gasto anotar "Piso Lavapiés" Compra --importe 10,00 --pagador Bea --porcentajes Ana=50,Bea=30,Carlos=20
Gasto 1 anotado en "Piso Lavapiés": "Compra", 10,00 €, pagado por Bea. Partes: Ana 5,00 €, Bea 3,00 € y Carlos 2,00 €.

$ pnpm cuentas gasto anotar "Piso Lavapiés" Luz --importe=10 --pagador Carlos --partes "bea=1, Ana = 2"
Gasto 1 anotado en "Piso Lavapiés": "Luz", 10,00 €, pagado por Carlos. Partes: Ana 6,67 € y Bea 3,33 €.
```

Sin `--participantes`, `--porcentajes` ni `--partes`, el comportamiento no cambia: el gasto se reparte a partes iguales entre todos los miembros.

## 4. Reglas de dominio

Las reglas van en `docs/domain-model.md`. La regla 4 empieza así: "Si no se dice otra cosa, un gasto se reparte a partes iguales…". La regla 13 se aplica a las reglas 4 y 15. Las reglas nuevas son estas:

**Regla 14: pesos válidos.**
- **Por porcentajes:** cada porcentaje es un entero mayor que cero (solo dígitos, sin decimales ni signo) y entre todos suman exactamente 100.
- **Por partes:** cada número de partes es un entero mayor que cero. No hay límite, aparte de que cada número y su suma tienen que ser enteros seguros (`Number.isSafeInteger`).
- Cada participante aparece una sola vez y es miembro del grupo.

**Regla 15: cálculo de las partes.**
1. A cada participante le toca `floor(importe × peso / suma de pesos)` céntimos.
2. Los céntimos sobrantes, que son siempre menos que el número de participantes, se reparten de uno en uno. Van primero a quienes tienen **mayor resto** (`importe × peso mod suma`), es decir, a quienes más han perdido al redondear.
3. Si dos restos empatan, se desempata por orden alfabético (regla 13).
4. Las partes suman exactamente el importe (regla 5).
5. Cálculo exacto: los productos se hacen con `BigInt`, para que `importe × peso` no pierda precisión aunque los números sean grandes. Nunca se calcula con decimales (regla 1).

**Decisión tomada: mayor resto en lugar de "solo orden alfabético".** La primera versión repartía los sobrantes solo por orden alfabético, como la regla 4. Un test de propiedad la tumbó. Con 10,01 € por partes, Ana 1 y Bea 1000, a Ana le tocaba 1 céntimo exacto y recibía otro de más: 0,02 €, cuando lo exacto era 0,01 €. Con el mayor resto:

- Cada parte se queda a menos de un céntimo de la exacta.
- Quien tiene una cantidad exacta no recibe sobrantes.
- Con todos los pesos iguales, todos los restos empatan y el resultado es idéntico al de la regla 4. Por eso `repartirIgual` se implementa como `repartirPorPesos` con todos los pesos a 1.

Ejemplos de referencia (son los tests):

| Importe | Pesos | Partes |
|---|---|---|
| 10,00 € | % Ana 50, Bea 30, Carlos 20 | Ana 5,00 · Bea 3,00 · Carlos 2,00 |
| 9,00 € | partes Ana 2, Bea 1 | Ana 6,00 · Bea 3,00 |
| 10,00 € | partes Ana 2, Bea 1 | Ana 6,67 · Bea 3,33 |
| 1,00 € | partes Ana 2, Bea 1 | Ana 0,67 · Bea 0,33 |
| 1,00 € | partes Bea 1, Carlos 2 | Bea 0,33 · Carlos 0,67 (el resto de Carlos es mayor) |
| 10,01 € | partes Ana 1, Bea 1000 | Ana 0,01 · Bea 10,00 |
| 0,02 € | % Ana 25, Bea 25, Carlos 50 | Ana 0,01 · Bea 0,00 · Carlos 0,01 (Ana y Bea empatan; gana Ana por orden alfabético) |
| 45,99 € | % Ana 50, Bea 30, Carlos 20 | Ana 22,99 · Bea 13,80 · Carlos 9,20 |
| 10,00 € | partes 1, 1, 1 | igual que `repartirIgual`: 3,34 · 3,33 · 3,33 |

## 5. Errores

Ningún error guarda nada: el fichero del grupo queda byte a byte como estaba. El código de salida es 1. Los errores **de uso** añaden `\nUso: pnpm cuentas <USO_GASTO_ANOTAR>`.

### Orden de las comprobaciones

1. Opciones (`leerArgumentos`): una opción desconocida, repetida o sin valor (uso).
2. Posicionales: falta el grupo, falta el concepto o sobra algún argumento (uso).
3. Falta `--importe` o falta `--pagador` (uso).
4. **Exclusión:** si aparece más de una de `--participantes`, `--porcentajes` y `--partes` (uso). El mensaje las nombra en ese orden fijo:
   - `Usa solo una de estas opciones: --participantes, --partes.`
   - `Usa solo una de estas opciones: --porcentajes, --partes.`
5. **Formato de la lista** (uso). Un trozo no vacío sin `=` da este error:
   - `Falta el "=" en "<trozo sin espacios>" de --porcentajes. Escribe cada participante así: Ana=50.`
   - `Falta el "=" en "<trozo>" de --partes. Escribe cada participante así: Ana=2.`

   La coma separa los trozos, así que `--partes Ana=1,5` falla en el trozo `5` (el ejemplo de este mensaje es `Ana=2`). Un trozo vacío (`Ana=1,,Bea=1` o una coma al final) no falla aquí: pasa al dominio con el nombre vacío.
6. Lectura del grupo: no existe o es ilegible. Estos mensajes no cambian.
7. **Dominio (`anotarGasto`), en orden:** concepto, importe y pagador; después los nombres del reparto; después los pesos.
   - Nombres. Se reutiliza la misma validación que con `--participantes`, con los mismos mensajes:
     - `Hay un nombre vacío en la lista de participantes.`
     - `"Dani" no es miembro del grupo "Piso Lavapiés".`
     - `Ana aparece más de una vez entre los participantes.`
   - Pesos. Se recorren en el orden escrito y el mensaje usa el nombre ya resuelto del miembro. El valor sale tal como se escribió, sin los espacios de los extremos:
     - `El porcentaje de Bea tiene que ser un número entero mayor que cero, no "0".`
     - `El número de partes de Ana tiene que ser un número entero mayor que cero, no "1.5".`

     También salen con este mensaje los valores vacíos, negativos, con decimales o mayores que un entero seguro, como `"99999999999999999999"`.
   - `Los porcentajes suman 90 % y tienen que sumar 100 %.`, con la suma real y un espacio antes de cada `%`.
   - `El número de partes es demasiado grande.`, cuando la suma de las partes no es un entero seguro.

## 6. Datos

Hay un campo opcional nuevo en cada gasto del fichero del grupo:

```json
{
  "id": 1, "concepto": "Compra", "importeCentimos": 1000, "pagador": "Bea",
  "participantes": ["Ana", "Bea", "Carlos"],
  "reparto": { "tipo": "porcentajes", "pesos": [50, 30, 20] }
}
```

- `tipo` es `"porcentajes"` o `"partes"`. En `pesos` hay un número por participante, **en el mismo orden que `participantes`**, que es el orden en que se escribieron.
- Un gasto a partes iguales **no** lleva `reparto`: ni `null` ni `{ "tipo": "iguales" }`. Así los ficheros anteriores se leen sin cambios, y anotar un gasto a partes iguales los deja igual que antes.
- Las partes no se guardan: se recalculan siempre con `partesDelGasto`.
- Al leer un grupo, `leerGrupo` valida cada `reparto` que encuentre:
  - es un objeto;
  - `tipo` es uno de los dos valores conocidos;
  - `pesos` es una lista con tantos elementos como participantes;
  - cada peso es un entero seguro mayor que cero, y su suma también es un entero seguro;
  - si el tipo es `porcentajes`, los pesos suman 100.

  Si algo falla, el grupo es ilegible y el detalle es `el reparto del gasto <id> no es válido`. El mensaje completo queda `El grupo "Piso Lavapiés" no se puede leer: el reparto del gasto 1 no es válido.` y el fichero no se toca.
- Los gastos con `reparto` se conservan al anotar gastos nuevos.

## 7. Diseño por capas

Las capas siguen `ARCHITECTURE.md`.

- **`src/dominio/gasto.ts`** (funciones puras):
  - `type TipoDeReparto = "porcentajes" | "partes"`
  - `interface Reparto { tipo; pesos: number[] }`
  - `Gasto.reparto?: Reparto`
  - `const PORCENTAJE_TOTAL = 100`
  - `interface RepartoEscrito { tipo; pesos: readonly { nombre: string; peso: string }[] }`: el reparto tal como se escribió. `DatosDelGasto.reparto?: RepartoEscrito`. Si viene, se ignora `participantes`.
  - `repartirPorPesos(importeCentimos, participantes, pesos): Parte[]`: aplica la regla 15 y devuelve las partes por orden alfabético.
  - `repartirIgual(importe, participantes)` llama a `repartirPorPesos` con todos los pesos a 1.
  - `partesDelGasto(gasto): Parte[]` usa `repartirIgual` si no hay reparto y `repartirPorPesos` si lo hay. Es el punto único para cualquier feature que necesite las partes de un gasto, como los saldos.
  - `anotarGasto` resuelve los nombres del reparto con `resolverParticipantes`, valida los pesos con `leerPesos` (regla 14) y solo añade `reparto` al gasto si es desigual.
- **`src/ordenes/gasto-anotar.ts`**: comprueba la exclusión de opciones y parte el texto `Nombre=valor` en `RepartoEscrito` (`leerReparto`). No valida números ni nombres, de eso se encarga el dominio. El mensaje de confirmación sale de `partesDelGasto`.
- **`src/almacen.ts`**: valida `reparto` al leer el grupo (`problemaDelReparto`) e importa `PORCENTAJE_TOTAL` del dominio.
- **`src/cli.ts`**: solo cambia la descripción de la orden.
- **Documentos**:
  - `docs/domain-model.md`: el concepto Gasto, las reglas 4, 13, 14 y 15, y estos casos límite: reparto desigual que no se divide exacto (el ejemplo de 10,01 €) y porcentajes con un solo participante, que tiene que tener 100.
  - `CONTEXT.md`: los términos de la sección 2.
  - `ARCHITECTURE.md`: el formato de `reparto` en el fichero, `partesDelGasto` en lugar de `repartirIgual` y la validación del reparto en `leerGrupo`.

## 8. Casos límite

- Un solo participante: por partes vale cualquier número (`Ana=1`, `Ana=7`) y se lleva todo el importe. Por porcentajes tiene que ser `Ana=100`.
- Un peso 0 se rechaza. Para que alguien no participe, se deja fuera de la lista.
- Porcentajes con decimales (`33,33`) no se admiten. Con la sintaxis de comas ni siquiera llegan al dominio, porque fallan por el `=` que falta. Para un tercio exacto se usa `--partes Ana=1,Bea=1,Carlos=1`.
- Partes enormes, como `Ana=MAX_SAFE_INTEGER-1` y `Bea=1` con un importe de `MAX_SAFE_INTEGER`: las partes siguen sumando exactamente el importe gracias a `BigInt`.
- Hay nombres con `=`, porque el corte se hace por el último `=`.
- Un pagador que no está en la lista no tiene parte, igual que con `--participantes`.
- Un mismo miembro escrito dos veces con distinta forma (`Ana=1,ana=1`) se rechaza como repetido.

## 9. Cómo se prueba

Se ejecutan `pnpm typecheck` y `pnpm test`. Las pruebas de la CLI pasan por `ejecutar` y usan una carpeta temporal en `CUENTAS_DIR`, nunca `.cuentas/`.

**`tests/gasto.test.ts`** (dominio):
- `repartirPorPesos` con los ejemplos de la tabla de la sección 4.
- Test de propiedad:
  - importes de 1 a 3000 céntimos, de 11 en 11;
  - pesos `[1]`, `[2,1]`, `[50,30,20]`, `[7,3,3,1]`, `[33,33,34]` y `[1,1000]`;
  - las partes suman el importe;
  - cada parte está a menos de 1 céntimo de la exacta, `importe × peso / total`, en las dos direcciones. Este test es el que descubrió el fallo del reparto solo alfabético.
- Precisión con `MAX_SAFE_INTEGER`.
- `partesDelGasto`, sin reparto (partes iguales) y con reparto (`partes [3,1]` de 10,00 € da 7,50 € y 2,50 €).
- `anotarGasto` con reparto:
  - resuelve los nombres y guarda los pesos en el orden escrito (`" carlos"=20` y `"béa"=" 80 "` dan `participantes ["Carlos","Bea"]` y `pesos [20,80]`);
  - guarda `{ tipo: "partes", pesos: [2,1] }`;
  - a partes iguales no aparece la clave `reparto`;
  - todos los rechazos de la sección 5, punto 7, con el mensaje exacto.

**`tests/gasto-anotar.test.ts`** (CLI):
- Escenario 14: los porcentajes 50/30/20, con el mensaje exacto y el gasto guardado con su `reparto`.
- Escenario 15: las partes `bea=1, Ana = 2` con `--importe=10`. Se comprueban el mensaje (`Ana 6,67 € y Bea 3,33 €`), que solo participan los de la lista y el orden escrito en los datos guardados.
- Escenario 16: repartos no válidos. En cada uno se comprueban la primera línea exacta del mensaje, si aparece o no el uso, y que el fichero no cambia. Los casos son:
  - porcentajes que no suman 100;
  - `Ana=1,5`;
  - un trozo sin `=`;
  - una parte 0;
  - un nombre que no es miembro;
  - un nombre vacío;
  - `--participantes` junto con `--partes`;
  - `--porcentajes` junto con `--partes`.
- Escenario 17: un `reparto` guardado no válido (porcentajes que no suman 100, menos pesos que participantes, un peso 0 o un tipo desconocido) da el error de grupo ilegible y deja el fichero intacto.
- Escenario 18: un gasto con reparto guardado se lee y se conserva al anotar después otro a partes iguales, que queda sin `reparto`.

**`tests/cli.test.ts`**: la ayuda contiene el uso nuevo completo.

Para probar a mano:

```bash
export CUENTAS_DIR=$(mktemp -d)
pnpm cuentas grupo crear Piso --miembros Ana,Bea,Carlos
pnpm cuentas gasto anotar Piso Súper --importe 45,99 --pagador Ana --porcentajes Ana=50,Bea=30,Carlos=20
# Partes: Ana 22,99 €, Bea 13,80 € y Carlos 9,20 €.
pnpm cuentas gasto anotar Piso Gas --importe 10 --pagador Bea --partes Ana=2,Bea=1
# Partes: Ana 6,67 € y Bea 3,33 €.
pnpm cuentas gasto anotar Piso Gas --importe 10 --pagador Bea --porcentajes Ana=2,Bea=1
# Los porcentajes suman 3 % y tienen que sumar 100 %.  (código 1)
```
