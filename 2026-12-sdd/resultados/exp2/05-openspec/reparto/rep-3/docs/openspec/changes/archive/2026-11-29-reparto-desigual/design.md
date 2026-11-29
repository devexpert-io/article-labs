# Design

## Context

- `src/dominio/gasto.ts` tiene `repartirIgual(importeCentimos, participantes)`, que ordena a los participantes con `compararNombres` y reparte los sobrantes de uno en uno. `anotarGasto` valida concepto, importe, pagador y participantes (`resolverParticipantes`) y devuelve el grupo con el gasto nuevo.
- `src/ordenes/gasto-anotar.ts` lee `--importe`, `--pagador` y `--participantes` (separados por comas), llama a `anotarGasto`, guarda y redacta el mensaje con `repartirIgual` + `enumerar`.
- El fichero del grupo guarda por gasto `id`, `concepto`, `importeCentimos`, `pagador` y `participantes`; las partes no se guardan, se recalculan. `leerGrupo` valida cada gasto en `problemaDelGasto`.
- Restricciones: céntimos enteros, dominio puro, sin dependencias, todo en español, ficheros antiguos tienen que seguir leyéndose (`ARCHITECTURE.md`).

Requisitos en `specs/reparto-de-gastos/spec.md`.

## Goals / Non-Goals

**Goals:**
- Un único algoritmo de reparto ponderado del que el reparto a partes iguales es el caso de pesos 1.
- Una función que da las partes de cualquier gasto guardado, para que el mensaje y las órdenes futuras (saldos, liquidación) no tengan que saber qué tipo de reparto tiene.
- Ficheros antiguos y gastos a partes iguales nuevos con exactamente el mismo formato que hoy.

**Non-Goals:**
- Porcentajes con decimales o partes fraccionarias.
- Repartir por importes fijos (`Ana=12,50`).
- Mezclar `--participantes` con pesos, o dar pesos a solo algunos participantes.
- Órdenes de saldos o listados: no existen todavía.

## Decisions

### 1. Modelo: campo opcional `reparto` en el gasto

```ts
interface Gasto {
  id: number; concepto: string; importeCentimos: number; pagador: string;
  participantes: string[];                       // sigue existiendo siempre
  reparto?: { tipo: "porcentajes" | "partes"; pesos: Record<string, number> };
}
```

- Sin `reparto` = a partes iguales. Así los ficheros antiguos y los gastos iguales nuevos no cambian, y no hace falta migrar.
- `participantes` se mantiene con los nombres de la lista, en el orden escrito, para que todo lo que ya lo usa (validación de miembros) siga valiendo. `pesos` va indexado por el nombre del miembro tal como está en el grupo; sus claves son exactamente `participantes`.
- Se guarda `tipo` aunque el cálculo sea el mismo, para poder mostrar en el futuro "por porcentajes" o "por partes" y validar que los porcentajes suman 100 al leer.
- Alternativas descartadas: guardar las partes en céntimos (duplica datos que se pueden recalcular, en contra de lo que dice `ARCHITECTURE.md`); un array de pesos alineado con `participantes` (frágil si alguien reordena); guardar `tipo: "iguales"` explícito (cambiaría el formato de los gastos iguales sin necesidad).

### 2. Reparto ponderado con sobrantes por mayor resto

`repartirPorPesos(importeCentimos, pesos: { miembro, peso }[]): Parte[]`:
1. Para cada participante, con `BigInt` para que el producto no pierda precisión con importes grandes: parte base = `(importe × peso) / sumaDePesos` (división entera) y resto = `(importe × peso) mod sumaDePesos`. Sin decimales en ningún paso (regla 1).
2. Como todos los restos comparten denominador (`sumaDePesos`), se comparan directamente como enteros: el resto mayor es quien más ha perdido al redondear.
3. Los céntimos que faltan para llegar al importe (siempre menos que el número de participantes) se dan de uno en uno por resto descendente; a igual resto, por `compararNombres`.
4. Devuelve las partes ordenadas por `compararNombres`, que es el orden del mensaje.

`repartirIgual` pasa a ser `repartirPorPesos` con peso 1 para todos: los restos empatan siempre, así que los sobrantes van por orden alfabético y el resultado es el de la regla 4 (los tests actuales lo cubren).

- Por qué mayor resto: es más justo céntimo a céntimo (con `Bea=2,Ana=1` sobre 10,00 € el céntimo va a Bea, 6,67 €, que es quien más perdió) y, con pesos iguales, coincide con la regla 4. Sigue cumpliéndose que nadie recibe más de un céntimo por encima de su parte exacta.
- Alternativa descartada: dar los sobrantes solo por orden alfabético. Es más simple, pero puede dar el céntimo a quien menos ha perdido al redondear.

### 3. `partesDelGasto(gasto): Parte[]`

Función pura en `gasto.ts` que llama a `repartirIgual` o a `repartirPorPesos` según `reparto`. La orden la usa para el mensaje y será el punto de entrada de los saldos.

### 4. Dónde se lee y dónde se valida

- **Orden** (`gasto-anotar.ts`): admite las opciones `porcentajes` y `partes` en `leerArgumentos`. Si hay más de una de `participantes`/`porcentajes`/`partes` → error de uso (con `Uso:`): `Usa solo una de --participantes, --porcentajes y --partes.` Trocea la lista por comas y cada elemento por el primer `=` en `{ nombre, valor }` (texto). Un elemento sin `=` → `"Ana" no tiene valor. Escribe la lista como Ana=2,Bea=1.` (con el ejemplo de la opción usada). No es error de uso: el usuario ya sabe qué opción usa.
- **Dominio** (`anotarGasto`): `DatosDelGasto` gana `reparto?: { tipo; valores: { nombre: string; valor: string }[] }`, excluyente con `participantes`. Una función `resolverReparto` reutiliza la lógica de `resolverParticipantes` para nombres (vacío, no miembro, repetido: mismos mensajes que hoy) y valida los valores:
  - `^\d+$` y > 0, si no: `El porcentaje de Ana tiene que ser un número entero mayor que cero.` / `Las partes de Ana tienen que ser un número entero mayor que cero.`
  - Porcentajes: `Los porcentajes suman 80 % y tienen que sumar 100 %.`
  - Partes: que la suma sea un entero seguro (si no, `Las partes son demasiado grandes.`).
- Por qué la validación de valores va en el dominio: "entero > 0" y "suma 100" son reglas de dominio que se documentan y prueban como tales; trocear el texto `Nombre=valor` es formato de la CLI, igual que hoy el `split(",")` de `--participantes`.

### 5. Almacén

`problemaDelGasto` acepta `reparto` ausente; si está, exige `tipo` válido, `pesos` objeto cuyas claves son exactamente `participantes` y valores enteros seguros > 0, y, con `porcentajes`, que sumen 100. Si no: `el reparto del gasto N no es válido`. `guardarGrupo` no cambia: `JSON.stringify` omite `reparto` cuando es `undefined`, así que los gastos iguales se guardan como hoy (hay que construir el gasto sin la clave, no con `reparto: undefined`, para que `toEqual` de los tests actuales siga pasando).

### 6. Documentación

- `docs/domain-model.md`: la regla 4 pasa a decir "por defecto"; reglas nuevas para porcentajes (enteros > 0 que suman 100), partes (enteros > 0) y sobrantes del reparto desigual (abajo + uno en uno por mayor resto, con empates por orden alfabético); escenarios y casos límite nuevos.
- `CONTEXT.md`: términos **Reparto** (cómo se divide un gasto: a partes iguales, por porcentajes o por partes) y **Porcentaje**. Ojo: "Parte" ya significa "lo que le toca a cada participante"; para `--partes` se usa en el glosario "número de partes" / "peso" para evitar la ambigüedad.
- `ARCHITECTURE.md`: campo `reparto` en el formato del fichero.
- Ayuda: `USO_GASTO_ANOTAR` con `[--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]` y descripción "anota un gasto repartido a partes iguales, por porcentajes o por partes".

## Risks / Trade-offs

- [El término "partes" se solapa con "Parte" del glosario] → Documentarlo en `CONTEXT.md` y usar `peso` en los identificadores (`pesos`, `repartirPorPesos`).
- [Dos criterios de orden (resto y nombre) en el mismo reparto] → Tests del caso de empate (1/1/1) y de restos distintos (`Bea=2,Ana=1`, 1,00 € con `Ana=1,Bea=2`), y los de `repartirIgual` como garantía de que con pesos iguales no cambia nada.
- [Desbordamiento de `importe × peso`] → Producto con `BigInt`; suma de pesos acotada a entero seguro.
- [Un fichero editado a mano con `pesos` que no casan con `participantes`] → `leerGrupo` lo devuelve como `ilegible` con el motivo, como el resto de datos imposibles.

## Migration Plan

No hace falta migración: `reparto` es opcional y su ausencia significa "a partes iguales". Volver atrás deja ficheros con `reparto` que la versión anterior leería ignorando el campo (repartiría a partes iguales), así que conviene no volver atrás con gastos desiguales anotados.
