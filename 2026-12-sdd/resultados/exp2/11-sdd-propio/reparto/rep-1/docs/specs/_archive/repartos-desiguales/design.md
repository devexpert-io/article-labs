# Diseño: Repartos desiguales

## Arquitectura

Se siguen las capas de `ARCHITECTURE.md`. No se crean órdenes ni módulos nuevos.

- `src/dominio/gasto.ts` (funciones puras):
  - Tipo nuevo `Reparto = { tipo: "porcentajes" | "partes"; valores: Record<string, number> }` y campo opcional `reparto?: Reparto` en `Gasto`.
  - `repartirPorPesos(importeCentimos, pesos: readonly { miembro: string; peso: number }[]): Parte[]` hace el reparto proporcional con la regla de céntimos sobrantes de R3.
  - `partesDelGasto(gasto): Parte[]` usa `repartirIgual` si el gasto no tiene `reparto` y `repartirPorPesos` si lo tiene. En el caso de porcentajes los pesos son los porcentajes, porque suman 100.
  - `DatosDelGasto` gana el campo opcional `reparto?: { tipo: "porcentajes" | "partes"; lista: string }`, con el texto de la opción tal cual. `anotarGasto` lo lee, lo valida (R4–R8) y construye `participantes` y `reparto`.
  - `validarReparto(reparto, participantes): boolean` comprueba un reparto ya guardado (R11). Es pura y la usa el almacén.
- `src/ordenes/gasto-anotar.ts`:
  - Acepta `porcentajes` y `partes` en `leerArgumentos`.
  - Comprueba que no se usa más de una de las tres opciones (R9).
  - Pasa la lista a `anotarGasto` y calcula el mensaje con `partesDelGasto` en lugar de `repartirIgual`.
  - Actualiza `USO_GASTO_ANOTAR`.
- `src/cli.ts`: cambia la descripción de la fila de `gasto anotar` (R9).
- `src/almacen.ts`: `problemaDelGasto` valida el campo opcional `reparto` con `validarReparto` del dominio (R11). Esto amplía lo que `ARCHITECTURE.md` dice hoy ("Del dominio solo usa `claveDeNombre`"), así que la frase se actualiza (D9).
- Documentación:
  - `docs/domain-model.md`: la regla 4 describe los tres repartos y la regla de céntimos sobrantes por mayor resto.
  - `ARCHITECTURE.md`: la sección "Datos" describe el campo `reparto` y la sección "Capas" cita `partesDelGasto`.

## Librerías

No se añade ninguna. Solo TypeScript y la biblioteca estándar de Node, con `BigInt` nativo para los productos intermedios.

## Datos

- Cada gasto del fichero del grupo puede tener un campo nuevo `reparto`, por ejemplo `"reparto": { "tipo": "partes", "valores": { "Ana": 2, "Bea": 1 } }`.
  - Las claves de `valores` son los nombres de los miembros tal como están guardados en el grupo y coinciden exactamente con `participantes`.
  - `participantes` se sigue guardando, en el orden en que se escribieron en la lista.
- Un gasto a partes iguales no lleva el campo `reparto`, como hasta ahora.
- Compatibilidad: un gasto sin `reparto`, incluidos todos los de ficheros anteriores, se reparte a partes iguales. No hace falta migrar nada.
- Las partes siguen sin guardarse: se recalculan con `partesDelGasto`.

## Seguridad y restricciones

- Importes y partes siempre en céntimos enteros (regla 1). `repartirPorPesos` calcula `importe × peso` y la división con `BigInt`. Así no hay desbordamiento aunque las partes sean enteros seguros muy grandes, y nunca se usan decimales.
- Valores admitidos:
  - Un valor es texto que, sin espacios alrededor, cumple `^\d+$` y da un entero seguro (`Number.isSafeInteger`).
  - Un porcentaje, además, está entre 1 y 100.
  - Una parte, además, es mayor que 0.
  - `33.5`, `1,5`, `-1`, `0` o `abc` no son válidos.
- Los nombres de la lista se resuelven con `buscarMiembro`, así que se comparan como en la regla 3. Se guardan con el nombre del grupo, nunca con lo que escribe el usuario.
- Un error del usuario devuelve `codigo: 1` con el mensaje de la spec y no escribe el fichero: se valida todo antes de `guardarGrupo`, como hoy.

## Decisiones de implementación

- D1. Cálculo de `repartirPorPesos` — Motivo: respuesta del usuario (mayor resto con desempate alfabético); con pesos iguales da lo mismo que `repartirIgual` — Afecta a: R2, R3
  - Con `W` = suma de pesos, cada participante recibe primero `floor(importe × peso / W)` y su resto es `(importe × peso) mod W`.
  - Los `importe − suma` céntimos sobrantes van de uno en uno a los participantes ordenados por resto descendente. Si dos restos empatan, decide `compararNombres`.
  - Devuelve las partes por orden alfabético (`compararNombres`), igual que `repartirIgual`.
- D2. Los porcentajes se tratan como pesos con `W = 100`, con la misma función `repartirPorPesos` — Motivo: una sola regla de céntimos sobrantes para los dos tipos — Afecta a: R1, R3
- D3. Lectura de la lista — Motivo: el error se da en el primer elemento que falla, como hace hoy `resolverParticipantes` — Afecta a: R4, R5, R7, R8
  - La lista se separa por `,`. Cada elemento se procesa en orden con estas comprobaciones, y se para en la primera que falla:
    1. El elemento contiene exactamente un `=`. Si no, error de forma. Un elemento vacío también es error de forma, con `""` en el mensaje.
    2. El nombre, normalizado con `normalizarNombre`, no está vacío.
    3. El nombre es miembro del grupo.
    4. El miembro no está ya en la lista.
    5. El valor es válido para el tipo (R5 o R7).
  - La suma de porcentajes (R6) se comprueba al final, con todos los elementos válidos.
  - El nombre del mensaje de R5 y R7 es el del miembro tal como está en el grupo.
- D4. Orden de validación en `anotarGasto`: concepto, importe, pagador y después el reparto — Motivo: mantiene el orden actual de los errores y añade el reparto donde hoy se validan los participantes — Afecta a: R4–R8
- D5. La exclusión entre `--participantes`, `--porcentajes` y `--partes` se comprueba en la orden, junto a los demás errores de uso y antes de leer el grupo. El error se devuelve con `falloDeUso`, que añade la línea de uso — Motivo: es un error de uso de opciones, no una regla de dominio — Afecta a: R9
- D6. `USO_GASTO_ANOTAR` pasa a ser `gasto anotar "<grupo>" "<concepto>" --importe 12,50 --pagador Ana [--participantes Ana,Bea | --porcentajes Ana=60,Bea=40 | --partes Ana=2,Bea=1]` y la descripción de la ayuda pasa a ser `anota un gasto repartido a partes iguales, por porcentajes o por partes` — Motivo: la ayuda sale de la tabla de `src/cli.ts` — Afecta a: R9
- D7. El gasto guardado lleva `reparto` solo si se usó `--porcentajes` o `--partes`. Las claves de `valores` se escriben en el orden de la lista — Motivo: los ficheros de los gastos a partes iguales no cambian y siguen siendo compatibles — Afecta a: R10
- D8. `validarReparto` acepta un reparto solo si se cumple todo esto; si algo falla, `problemaDelGasto` devuelve `el reparto del gasto <id> no es válido` — Motivo: `leerGrupo` ya valida cada campo del gasto y nunca lanza — Afecta a: R11
  - `tipo` es `porcentajes` o `partes`.
  - Las claves de `valores` son exactamente los `participantes`, en cualquier orden.
  - Cada valor es un entero seguro mayor que 0.
  - Si el tipo es `porcentajes`, cada valor es como mucho 100 y la suma es 100.
- D9. `ARCHITECTURE.md` pasa a decir que `src/almacen.ts` usa del dominio `claveDeNombre` y `validarReparto` — Motivo: la regla de qué reparto es válido es de dominio y no debe duplicarse en el almacén — Afecta a: R11
