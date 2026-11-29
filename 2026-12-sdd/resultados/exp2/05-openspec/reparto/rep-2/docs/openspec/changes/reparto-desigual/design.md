# Design

## Context

- `src/dominio/gasto.ts` tiene `repartirIgual(importeCentimos, participantes)`, que ordena por `compararNombres`, da a cada uno el cociente entero y reparte los sobrantes de uno en uno. `anotarGasto` valida y resuelve nombres con `resolverParticipantes` y `buscarMiembro`.
- Las partes no se guardan: `gasto-anotar.ts` las recalcula con `repartirIgual` para el mensaje, y las features futuras de saldos harán lo mismo (ARCHITECTURE.md, "Datos"). Por eso el gasto tiene que guardar cómo se reparte, no solo quién participa.
- `leerArgumentos` ya rechaza opciones desconocidas y repetidas; `--participantes` se parte con `split(",")` en la orden y se resuelve en el dominio.
- `validarGrupo`/`problemaDelGasto` en `src/almacen.ts` validan cada gasto leído y devuelven `ilegible` con motivo.
- Conflicto de términos: en `CONTEXT.md`, **Parte** es el importe que le toca a un participante, mientras que en `--partes Ana=2` "partes" son unidades de proporción. La opción la fija el encargo; en documentos y mensajes se dirá "número de partes" para el valor y se reserva "parte" para el importe.

## Goals / Non-Goals

**Goals:**
- Un único cálculo de reparto ponderado, en céntimos enteros, del que el reparto a partes iguales es el caso de pesos iguales.
- Formato de fichero compatible hacia atrás: un gasto sin reparto guardado es un gasto a partes iguales.
- Validaciones en funciones puras del dominio, con mensajes en español.

**Non-Goals:**
- Porcentajes con decimales (33,33 %) o importes fijos por participante (`Ana=12,50`).
- Combinar `--participantes` con porcentajes o partes, o editar el reparto de un gasto ya anotado.
- Mostrar en la confirmación los porcentajes o números de partes: solo los importes, como hoy.
- Saldos y liquidación: no existen aún; solo tendrán que usar la función que da las partes de un gasto.

## Decisions

### 1. Reparto ponderado por el método del mayor resto
`repartirPorPesos(importeCentimos, participantes, pesos)` da a cada participante el cociente `floor(importe × peso / sumaDePesos)` y su resto `(importe × peso) mod sumaDePesos`. Como todos los restos tienen el mismo denominador, se comparan como enteros, sin decimales. Los céntimos sobrantes van de uno en uno a los participantes ordenados por resto de mayor a menor y, si empatan, por `compararNombres`. Las partes se devuelven por orden alfabético, como hoy. Cada cociente pierde menos de un céntimo, así que sobran menos céntimos que participantes y nadie recibe más de uno de más.

`repartirIgual` pasa a ser `repartirPorPesos` con todos los pesos a 1: todos los restos empatan, así que decide el orden alfabético y el resultado es el de la regla 4 (sus tests siguen pasando).

- *Alternativa descartada*: sobrantes solo por orden alfabético, como la regla 4. Con pesos muy distintos daría el céntimo a quien menos ha perdido al redondear (1,00 € con Ana=1, Bea=2 daría 0,34 € a Ana y 0,66 € a Bea).

### 2. Aritmética con `BigInt` en el producto
`importe × peso` puede pasar de `Number.MAX_SAFE_INTEGER` (importes enormes o números de partes grandes). El producto y la división se hacen con `BigInt` y el cociente, que nunca supera el importe, vuelve a `number`. Los pesos se aceptan solo si son enteros seguros (`Number.isSafeInteger`) mayores que cero. Sin dependencias nuevas.

### 3. Formato guardado: campo opcional `reparto`
Cada gasto puede tener `"reparto": { "forma": "porcentajes" | "partes", "pesos": [50, 30, 20] }`, con `pesos` en el mismo orden que `participantes`. Sin `reparto`, el gasto es a partes iguales; los gastos a partes iguales nuevos tampoco lo escriben, así su JSON no cambia respecto a hoy.

- `forma` se guarda aunque el cálculo solo use los pesos: dice cómo se anotó y permite volver a validar (porcentajes suman 100) al leer.
- *Alternativa*: un objeto `{ "Ana": 2, "Bea": 1 }`. Más legible, pero duplica los nombres de `participantes` y obliga a validar que coincidan ambas listas. La lista paralela es más simple de validar (misma longitud, enteros positivos).
- *Alternativa*: guardar las partes en céntimos. Contradice ARCHITECTURE.md ("las partes no se guardan, se recalculan").

En el tipo `Gasto` se añade `reparto?: Reparto`. Una función pura `partesDelGasto(gasto)` devuelve las partes según haya o no reparto; la orden la usa para el mensaje y la usarán los saldos.

### 4. Dónde se parsea cada cosa
- **Orden** (`gasto-anotar.ts`): añade `porcentajes` y `partes` a las opciones permitidas; si hay más de una de `participantes`/`porcentajes`/`partes`, falla con uso (antes de leer el grupo). Parte el texto por comas y cada entrada por el primer `=` en `{ nombre, valor }`; una entrada sin `=` es error (`"Bea" tiene que escribirse como Nombre=valor en --partes.`), sin uso, como los demás errores de datos.
- **Dominio** (`anotarGasto`): `DatosDelGasto` gana `reparto?: { forma, entradas: { nombre, valor }[] }`. Resuelve cada nombre con la misma lógica que `resolverParticipantes` (vacío, no miembro, repetido: mismos mensajes), valida cada valor como entero positivo con un mensaje por forma (`El porcentaje de Ana tiene que ser un número entero mayor que cero: "33,5".` / `El número de partes de Bea ...`) y, para porcentajes, que sumen 100 (`Los porcentajes suman 90 % y tienen que sumar 100 %.`). El valor admite espacios alrededor y solo dígitos.
- *Alternativa*: parsear `Nombre=valor` en el dominio a partir del texto entero. Se descarta para seguir el patrón actual: la orden trocea texto, el dominio valida significado.

### 5. Validación al leer
`problemaDelGasto` acepta `reparto` ausente; si está, exige `forma` válida, `pesos` lista de enteros seguros > 0 con la misma longitud que `participantes` y, con `porcentajes`, suma 100. Si no, `ilegible` con un motivo como `el reparto del gasto 3 no corresponde a sus participantes`. Para no duplicar reglas, el almacén puede reutilizar una función pura de validación de pesos del dominio (el almacén ya importa de `dominio/`; ARCHITECTURE.md dice que solo usa `claveDeNombre`, así que se actualiza esa frase).

### 6. Documentación
- `docs/domain-model.md`: la regla 4 pasa a "a partes iguales salvo que se indiquen porcentajes o partes"; reglas nuevas para porcentajes (enteros > 0 que suman 100), partes (enteros > 0) y el reparto ponderado con sobrantes por mayor resto y desempate alfabético; escenarios y casos límite nuevos (Ana=2, Bea=1; 1,00 € con Ana=1, Bea=2).
- `CONTEXT.md`: términos **Reparto** (cómo se divide un gasto: a partes iguales, por porcentajes o por partes), **Porcentaje** y **Número de partes**, con la nota de no confundir este último con **Parte**.
- `ARCHITECTURE.md`: campo `reparto` en el fichero y `partesDelGasto` en lugar de `repartirIgual` en la sección de datos.
- `src/cli.ts`: descripción "anota un gasto repartido a partes iguales, por porcentajes o por partes" y `USO_GASTO_ANOTAR` con `[--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`.

## Risks / Trade-offs

- [Dos reglas de desempate (resto y nombre) en lugar de una] → Se documentan juntas en una sola regla de `docs/domain-model.md` y se prueban con un caso de mayor resto y otro de empate.
- [La lista `pesos` paralela a `participantes` puede desalinearse si se edita el fichero a mano] → `leerGrupo` comprueba longitud y valores y devuelve `ilegible`.
- [Porcentajes solo enteros: 33/33/34 en lugar de un tercio exacto] → Para tercios se usa `--partes Ana=1,Bea=1,Carlos=1` o el reparto a partes iguales. Ampliable más adelante sin romper el formato (sería otro valor de `forma`).
- [Reutilizar la palabra "partes" para dos cosas] → Glosario y mensajes dicen "número de partes"; los identificadores usan `pesos` para el valor y `Parte` para el importe.

## Migration Plan

No hay migración: los ficheros existentes no tienen `reparto` y se leen como hasta ahora. Volver atrás solo afecta a los gastos anotados con reparto desigual, que una versión anterior leería ignorando `reparto` (repartiéndolos a partes iguales); no hay datos en producción que lo hagan relevante.
