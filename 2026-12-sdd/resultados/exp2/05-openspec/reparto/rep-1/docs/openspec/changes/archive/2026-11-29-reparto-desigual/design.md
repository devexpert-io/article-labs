# Diseño

## Context

- `src/dominio/gasto.ts` tiene `repartirIgual(importeCentimos, participantes)`, que devuelve las partes por orden alfabético (`compararNombres`), y `anotarGasto(grupo, datos)`, que valida y resuelve nombres con `buscarMiembro` y `resolverParticipantes`.
- `src/ordenes/gasto-anotar.ts` lee `--importe`, `--pagador` y `--participantes` (lo separa por comas), llama a `anotarGasto`, guarda y redacta la confirmación con `repartirIgual` y `enumerar`.
- El fichero del grupo no guarda las partes: se recalculan al leer (ARCHITECTURE.md, «Datos»). `leerGrupo` valida cada gasto en `problemaDelGasto` y devuelve `ilegible` si algo no cuadra.
- Restricciones: céntimos enteros, dominio puro, sin dependencias, ficheros antiguos tienen que seguir leyéndose.

Requisitos en `specs/reparto-de-gastos/spec.md`.

## Goals / Non-Goals

**Goals:**
- Un único algoritmo de reparto ponderado que, con pesos iguales, dé exactamente lo mismo que `repartirIgual`.
- Que las partes de cualquier gasto se puedan recalcular a partir del fichero, como ahora.

**Non-Goals:**
- Mostrar el tipo de reparto o los porcentajes en la confirmación.
- Cambiar el formato de los gastos a partes iguales ya guardados.

## Decisions

### 1. Reparto ponderado: suelo y céntimos sobrantes a quien más perdió al redondear

`repartirPorPesos(importeCentimos, participantes, pesos)` en `src/dominio/gasto.ts`:

1. Para cada participante, con `S` la suma de pesos: parte base `⌊importe × peso / S⌋` y resto `(importe × peso) mod S`. El resto es lo que ha perdido al redondear, en unidades de `1/S` céntimos, así que se compara como entero, sin decimales.
2. Los sobrantes (`importe − suma de bases`, siempre menos que el número de participantes) van de uno en uno a los participantes ordenados por resto de mayor a menor y, si empatan, por `compararNombres`. Cada participante recibe como mucho un céntimo de más.
3. Las partes se devuelven por orden alfabético (`compararNombres`), como `repartirIgual`.

Con pesos todos iguales los restos empatan y el desempate alfabético da exactamente `repartirIgual`, así que `repartirIgual` puede delegar en ella (o se deja y un test comprueba la equivalencia).

Alternativa descartada: sobrantes solo por orden alfabético, como la regla 4. Es más simple, pero puede dar el céntimo a quien menos perdió (10,00 € con `Bea=2,Ana=1` daría Ana 3,34 € y Bea 6,66 €).

**Precisión:** `importe × peso` puede pasar de `Number.MAX_SAFE_INTEGER` con importes o partes enormes. El cálculo se hace con `BigInt` (biblioteca estándar, sigue siendo entero) y el resultado se convierte a `number`, que siempre es ≤ importe y por tanto seguro. Alternativa descartada: limitar los valores de las partes; añade un error artificial.

### 2. Modelo y fichero: campo opcional `reparto`

```ts
interface RepartoDesigual { tipo: "porcentajes" | "partes"; pesos: number[] } // pesos[i] es de participantes[i]
interface Gasto { ...; reparto?: RepartoDesigual }
```

- A partes iguales no se escribe `reparto`: los gastos y ficheros actuales no cambian y los tests existentes siguen valiendo tal cual.
- `pesos` es paralelo a `participantes` (mismo orden, el escrito por el usuario). Alternativa descartada: un objeto `{ "Ana": 50 }`; duplica los nombres y obliga a validar que las claves coinciden con `participantes`.
- Se guarda `tipo` aunque el cálculo solo necesite los pesos: permite validar que los porcentajes suman 100 al leer y mostrar el tipo en futuras órdenes (listar gastos).
- Una función `partesDelGasto(gasto)` decide entre `repartirIgual` y `repartirPorPesos`. La confirmación y las futuras órdenes de saldos la usan, en vez de llamar a `repartirIgual` directamente.

`problemaDelGasto` en `src/almacen.ts` acepta `reparto` ausente; si está, comprueba: objeto, `tipo` válido, `pesos` lista de enteros seguros > 0 con la misma longitud que `participantes` y, para porcentajes, suma 100. Mensaje: `el reparto del gasto <id> no es válido`.

### 3. Reparto de responsabilidades entre orden y dominio

- **Orden** (`gasto-anotar.ts`): la sintaxis de la CLI. Añade `porcentajes` y `partes` a las opciones permitidas, comprueba que no se usa más de una de `--participantes`, `--porcentajes` y `--partes`, separa la lista por comas y cada elemento por el primer `=`, y pasa al dominio `{ tipo, entradas: { nombre, valor }[] }` con los textos tal cual. Un elemento sin `=` es un error de uso.
- **Dominio** (`anotarGasto`): nuevo campo opcional `reparto` en `DatosDelGasto`. Resuelve los nombres con la misma lógica que `resolverParticipantes` (se reutiliza para la lista de nombres), valida cada valor como entero > 0 (`/^\d+$/` tras `trim`, distinto de 0) y la suma de porcentajes. `participantes` y `reparto` en los datos son excluyentes; el dominio lo asume y la orden lo garantiza.

### 4. Mensajes

Errores de uso (con la línea `Uso: ...`):
- `Usa solo una de estas opciones: --participantes, --porcentajes o --partes.`
- `"<elemento>" no tiene la forma Nombre=número en --porcentajes.` (o `--partes`)

Errores de dominio (sin uso):
- `"<nombre>" no es miembro del grupo "<grupo>".` y `<Miembro> aparece más de una vez entre los participantes.` (los actuales)
- `El porcentaje de <Miembro> tiene que ser un número entero mayor que cero.` / `La parte de <Miembro> tiene que ser un número entero mayor que cero.`
- `Los porcentajes suman <n> % y tienen que sumar 100 %.` (por ejemplo, `Los porcentajes suman 90 % y tienen que sumar 100 %.`)

Uso nuevo: `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`. Descripción en la ayuda: «anota un gasto repartido a partes iguales, por porcentajes o por partes».

Orden de validación: primero los errores de uso, luego lectura del grupo, y en el dominio concepto → importe → pagador → reparto, como ahora.

## Risks / Trade-offs

- [Dos criterios para los sobrantes: alfabético en el reparto a partes iguales y por resto en el desigual] → Son compatibles: con pesos iguales los restos empatan y gana el orden alfabético. Un test lo comprueba y `docs/domain-model.md` lo explica.
- [La línea de uso es larga y la ayuda se ensancha] → Aceptable; la ayuda alinea por la columna más ancha y no hay límite de ancho.
- [Ficheros con `reparto` no los entiende una versión anterior] → La versión anterior los leería ignorando el campo y repartiría a partes iguales. No hay despliegue compartido; se acepta.

## Migration Plan

No hace falta migrar: el campo es opcional y su ausencia significa reparto a partes iguales. Para volver atrás basta con revertir el código; los gastos desiguales guardados se leerían como iguales.
