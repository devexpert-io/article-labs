# Diseño: Reparto desigual de un gasto

## Arquitectura

Se siguen las capas de `ARCHITECTURE.md`. No se crea ninguna orden ni ningún módulo nuevo.

- `src/dominio/gasto.ts` (reglas, funciones puras):
  - Tipo nuevo `Reparto = { tipo: "porcentajes" | "partes"; valores: Record<string, number> }` y campo opcional `reparto?: Reparto` en `Gasto`.
  - `repartirPorValores(importeCentimos, valores: readonly { miembro: string; valor: number }[]): Parte[]`: el reparto proporcional por mayor resto (R3). Devuelve las partes por orden alfabético (`compararNombres`).
  - `repartirIgual` pasa a llamar a `repartirPorValores` con valor 1 para cada participante. El resultado es idéntico al de hoy, y lo comprueban los tests que ya existen.
  - `partesDelGasto(gasto: Gasto): Parte[]`: usa `reparto.valores` si hay `reparto` y `repartirIgual` si no lo hay. Es lo único que usan la orden y las features que vengan después.
  - `DatosDelGasto` gana `reparto?: { tipo: "porcentajes" | "partes"; elementos: readonly { nombre: string; valor: string }[] }`. `anotarGasto` valida el reparto (R4–R7) y construye `participantes` y `reparto`.
- `src/ordenes/gasto-anotar.ts`:
  - Acepta las opciones `porcentajes` y `partes` en `leerArgumentos`.
  - Comprueba que no vienen dos formas de reparto a la vez (R8).
  - Parte el texto en elementos `nombre=valor` (R7, la forma). Llama a `anotarGasto`.
  - Redacta el mensaje con `partesDelGasto`.
  - Actualiza `USO_GASTO_ANOTAR`.
- `src/almacen.ts`: `problemaDelGasto` valida `reparto` cuando existe (R9).
- `src/cli.ts`: nueva descripción de `gasto anotar` (R10).
- `CONTEXT.md`: término "Reparto" y aclaración de "partes" en `--partes` (D5).
- `docs/domain-model.md` y `ARCHITECTURE.md`: la regla 4 y la sección "Datos" describen los tres repartos y el campo `reparto`.

## Librerías

No se añade ninguna. Solo TypeScript y la biblioteca estándar de Node (`AGENTS.md`).

## Datos

- Al gasto se le añade el campo opcional `reparto`:
  ```json
  { "id": 1, "concepto": "Hotel", "importeCentimos": 3000, "pagador": "Carlos",
    "participantes": ["Ana", "Bea"], "reparto": { "tipo": "partes", "valores": { "Ana": 2, "Bea": 1 } } }
  ```
- `participantes` se sigue guardando como hoy: los miembros en el orden en que se escribieron. Las claves de `valores` son exactamente esos mismos nombres, tal como están guardados en el grupo.
- Un gasto repartido a partes iguales no lleva `reparto`, así que su formato no cambia. Un gasto sin `reparto` se lee como reparto a partes iguales, lo que mantiene la compatibilidad con los ficheros que ya existen.
- Las partes en céntimos no se guardan: se recalculan con `partesDelGasto`.

## Seguridad y restricciones

- Importes y cálculos en céntimos enteros (regla 1). El reparto no usa decimales: los productos `importeCentimos × valor` se calculan con `BigInt` para no perder precisión, aunque superen `Number.MAX_SAFE_INTEGER`. El resultado de cada parte cabe siempre en un `number`, porque no supera el importe.
- Un valor solo se acepta si, quitando los espacios del principio y del final, cumple `^\d+$`, es mayor que 0 y es un entero seguro (`Number.isSafeInteger`). Si no cumple el patrón o es 0: `El valor de <Miembro> en --<opción> tiene que ser un número entero mayor que cero: "<valor>".`. Si cumple el patrón pero no es un entero seguro: `El valor de <Miembro> en --<opción> es demasiado grande.`
- En `--porcentajes`, la suma de los valores tiene que ser 100 exactos: `Los porcentajes suman <suma> % y tienen que sumar 100 %.`
- `leerGrupo` considera ilegible un `reparto` que no sea un objeto, que tenga un `tipo` distinto de `porcentajes` o `partes`, cuyas claves de `valores` no sean exactamente `participantes`, con algún valor que no sea un entero seguro mayor que 0, o con porcentajes que no sumen 100. El detalle es `el reparto del gasto <id> no es válido`.
- Si hay un error, la orden no escribe nada (como hoy).

## Decisiones de implementación

- D1. Los céntimos sobrantes se reparten por el mayor resto. La parte base de cada participante es `floor(importe × valor / suma)` y el resto es `(importe × valor) mod suma`. Los sobrantes van de uno en uno por resto descendente y, si hay empate, por `compararNombres`. — Motivo: respuesta del usuario (pregunta 1); el ejemplo de 1,00 € con `Ana=1,Bea=2` da 0,33 € y 0,67 €. — Afecta a: R2, R3.
- D2. `repartirIgual` se implementa como `repartirPorValores` con todos los valores a 1. — Motivo: con valores iguales todos los restos empatan y el desempate alfabético reproduce exactamente la regla 4 actual. Así solo hay un algoritmo. — Afecta a: R3.
- D3. Las partes del mensaje salen por orden alfabético, igual que hoy, y no en el orden de la lista. — Motivo: el usuario pidió mostrar las partes "igual que con el reparto a partes iguales" y dejó este punto a mi criterio (pregunta 5). — Afecta a: R4.
- D4. La orden (`gasto-anotar.ts`) parte el texto: separa los elementos por `,`, cada uno por el primer `=`, y quita los espacios de nombre y valor. Un elemento vacío o sin nombre, sin `=` o sin valor es un error de forma. El dominio valida nombres, valores y suma, en este orden y elemento a elemento. El primer error encontrado es el que se muestra. — Motivo: así se parte hoy `--participantes` (`split(",")` en la orden y validación en el dominio). — Afecta a: R4, R5, R6, R7.
- D5. "Parte" conserva su significado del glosario: lo que le toca pagar a cada participante. Los números que se escriben en `--porcentajes` y `--partes` se llaman "valores", en el código (`Reparto.valores`) y en los mensajes ("El valor de Bea en --partes…"). En `CONTEXT.md` se añade el término "Reparto" (la forma de dividir un gasto: a partes iguales, por porcentajes o por partes, con un valor por participante). También se añade una entrada en "Rejected / Ambiguous Terms" que aclara que "partes", en `--partes`, son valores y no Partes. — Motivo: el usuario dejó la decisión a mi criterio; así no se cambia un término que ya usan el código y los mensajes (`Partes: Ana 3,34 €…`). — Afecta a: R6, R7, R9.
- D6. Usar a la vez dos de `--participantes`, `--porcentajes` y `--partes` es un error de uso (`falloDeUso`, con la línea `Uso:`). Los errores de la lista son errores de datos, sin línea de uso, como los de `--participantes`. — Motivo: respuesta del usuario (pregunta 3) y la convención actual de la orden. — Afecta a: R7, R8.
- D7. El campo guardado es `reparto: { tipo, valores }`, con `valores` como objeto `{ miembro: número }`. Los gastos a partes iguales no lo llevan. — Motivo: respuesta del usuario (pregunta 4) y `ARCHITECTURE.md` (los ficheros anteriores se tienen que seguir leyendo). — Afecta a: R9.
- D8. `USO_GASTO_ANOTAR` pasa a ser `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]`, y la descripción pasa a ser "anota un gasto repartido a partes iguales, por porcentajes o por partes". — Motivo: la ayuda sale de la tabla de `src/cli.ts`. — Afecta a: R10.
