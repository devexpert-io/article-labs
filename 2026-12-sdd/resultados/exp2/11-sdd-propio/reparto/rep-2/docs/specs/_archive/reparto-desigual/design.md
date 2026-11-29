# Diseño: Reparto desigual de un gasto

## Arquitectura

Se respetan las capas de `ARCHITECTURE.md`. No se crea ninguna orden ni ningún módulo nuevo.

- `src/dominio/gasto.ts`, con las reglas en funciones puras:
  - Nuevo tipo `Reparto = { tipo: "porcentajes" | "partes"; valores: Record<string, number> }`. Las claves son los participantes tal como están guardados en el grupo.
  - `Gasto` gana el campo opcional `reparto?: Reparto`.
  - Nueva función `repartirProporcional(importeCentimos, valores: readonly { miembro: string; valor: number }[]): Parte[]`. Aplica el mayor resto (R3) y devuelve las partes por orden alfabético, con `compararNombres`.
  - Nueva función `partesDelGasto(gasto: Gasto): Parte[]`. Usa `repartirIgual` si el gasto no tiene `reparto`, y `repartirProporcional` si lo tiene. Es la única forma de obtener las partes de un gasto guardado.
  - `DatosDelGasto` gana `porcentajes?: readonly string[]` y `partes?: readonly string[]`. Cada elemento es el texto `Nombre=valor` tal como se escribió.
  - `anotarGasto`:
    - Si recibe `porcentajes` o `partes`, valida la lista (R6, R7, R8), resuelve los nombres con `buscarMiembro` y construye `participantes` en el orden de la lista y `reparto`.
    - Si recibe más de una de `participantes`, `porcentajes` y `partes`, devuelve el error de R9. Es una salvaguarda, porque la orden ya lo comprueba antes.
  - `repartirIgual` no cambia.
- `src/ordenes/gasto-anotar.ts`:
  - Acepta las opciones `porcentajes` y `partes` en `leerArgumentos`.
  - Comprueba la exclusividad de R9 como error de uso, con `falloDeUso`, antes de leer el grupo.
  - Parte las listas por `,` igual que `--participantes` y se las pasa a `anotarGasto`.
  - Redacta la confirmación con `partesDelGasto(gasto)` en lugar de `repartirIgual`. El formato del mensaje no cambia.
  - Actualiza `USO_GASTO_ANOTAR` (R12).
- `src/cli.ts`: cambia la descripción de `gasto anotar` (R12).
- `src/almacen.ts`: `problemaDelGasto` valida el campo `reparto` cuando existe (R11).

## Librerías

No se añade ninguna librería. Solo TypeScript y la biblioteca estándar de Node. Para los cálculos intermedios se usa `BigInt`, que forma parte del lenguaje.

## Datos

- Un gasto anotado con `--porcentajes` o `--partes` se guarda con el campo `reparto`: `{ "tipo": "partes", "valores": { "Ana": 2, "Bea": 1 } }`. Las partes en céntimos se siguen sin guardar y se recalculan con `partesDelGasto`.
- `participantes` se sigue guardando siempre, en el orden de la lista escrita, y contiene exactamente las claves de `reparto.valores`.
- Un gasto a partes iguales no lleva `reparto`, así que su formato no cambia.
- Compatibilidad: los ficheros anteriores no tienen `reparto` en ningún gasto. Se leen como reparto a partes iguales sin cambios, y al guardarlos sus gastos quedan igual.

## Seguridad y restricciones

- Los importes se calculan en céntimos enteros y nunca con decimales (regla 1). Para el reparto proporcional, `importeCentimos * valor` puede pasar de `Number.MAX_SAFE_INTEGER`, así que el producto, el cociente y el resto se calculan con `BigInt`. Cada parte resultante es como mucho el importe, que ya es un entero seguro, y se convierte de vuelta a `number`.
- Valores válidos:
  - Un valor válido cumple `^\d+$`, es mayor que cero y cumple `Number.isSafeInteger` (R7).
  - La comprobación se hace sobre el texto tras quitar los espacios del principio y del final, así que `Ana = 2` es válido.
  - No se aceptan signos, decimales con punto o coma, texto ni valores vacíos.
- Los nombres se resuelven siempre con `buscarMiembro` y se guardan tal como están en el grupo, igual que en `--participantes`. Un nombre escrito nunca llega al disco tal cual.
- Ante cualquier error de validación no se guarda nada. `anotarGasto` no cambia el grupo que recibe.
- Lectura: `problemaDelGasto` rechaza el `reparto` y deja el grupo como `ilegible` en estos casos:
  - No es un objeto.
  - `tipo` no es `"porcentajes"` ni `"partes"`.
  - `valores` no es un objeto cuyas claves sean exactamente los `participantes`.
  - Algún valor no es un entero seguro mayor que cero.
  - Con `tipo: "porcentajes"`, los valores no suman 100.

## Decisiones de implementación

- D1. Mayor resto con desempate alfabético.
  - Qué se hace: con `total = suma de valores`, la parte base de cada participante es `floor(importe * valor / total)` y su resto es `(importe * valor) mod total`. Los céntimos sobrantes (`importe - suma de bases`) van de uno en uno a los participantes ordenados por resto descendente y, si empatan, por `compararNombres`.
  - Motivo: lo pidió el usuario. Como todos los restos comparten el mismo denominador `total`, se comparan como enteros, sin decimales.
  - Afecta a: R1, R2, R3.
- D2. Los porcentajes usan el mismo algoritmo que las partes, con `total = 100`.
  - Qué se hace: `tipo` solo cambia la validación (suma 100) y los mensajes.
  - Motivo: un porcentaje es una parte sobre 100, y así hay un solo cálculo que probar.
  - Afecta a: R1, R6.
- D3. Las partes se muestran por orden alfabético.
  - Qué se hace: `repartirProporcional` devuelve las partes en el mismo orden que `repartirIgual`, y el mensaje se redacta con `enumerar`, como ahora.
  - Motivo: el usuario pidió que el mensaje fuera igual que con el reparto a partes iguales y dejó el orden a nuestra elección.
  - Afecta a: R5.
- D4. La lectura de los elementos `Nombre=valor` vive en el dominio (`anotarGasto`).
  - Qué se hace: cada elemento se parte por el primer `=`. La orden solo parte la lista por `,`, como ya hace con `--participantes`.
  - Motivo: los mensajes de R7 y R8 usan el nombre resuelto del miembro y las reglas de dominio van en funciones puras (`AGENTS.md`).
  - Afecta a: R7, R8.
- D5. El orden de las comprobaciones es fijo.
  - Qué se hace: el orden es el de R8. Por cada elemento se mira el `=`, el nombre vacío, que sea miembro, que no esté repetido y el valor. Al final se comprueba la suma de los porcentajes.
  - Motivo: así hay un único error determinista por entrada, que se puede probar con `toEqual`.
  - Afecta a: R6, R7, R8.
- D6. La exclusividad de las opciones es un error de uso.
  - Qué se hace: la orden la comprueba y añade la línea `Uso:` con `falloDeUso`, antes de leer el grupo.
  - Motivo: es un error en cómo se escribe la orden, igual que "Falta el importe", no en los datos del grupo.
  - Afecta a: R9.
- D7. El formato guardado es `reparto: { tipo, valores }`.
  - Qué se hace: el campo es opcional y su ausencia significa partes iguales. Se mantiene `participantes` para que el resto del código y la validación de la lectura sigan igual.
  - Motivo: lo aprobó el usuario y `ARCHITECTURE.md` exige aceptar los ficheros anteriores.
  - Afecta a: R10, R11.
- D8. Hay un solo punto de entrada para las partes de un gasto.
  - Qué se hace: el mensaje de confirmación y las órdenes futuras (saldos) usan `partesDelGasto`, que elige entre `repartirIgual` y `repartirProporcional`.
  - Motivo: `ARCHITECTURE.md` dice que las partes no se guardan y se recalculan. Con varios tipos de reparto, ese recálculo tiene que estar en un único sitio.
  - Afecta a: R5, R10.
- D9. La documentación se actualiza en esta misma feature.
  - Qué se hace:
    - `docs/domain-model.md`: la regla 4 pasa a "por defecto" y se añaden las reglas 14 (cómo se reparte por porcentajes o partes) y 15 (valores válidos), con su ejemplo y un escenario en "Important Scenarios".
    - `CONTEXT.md`: se añade el término `Reparto`, la forma de repartir un gasto (a partes iguales, por porcentajes o por partes), y se aclara que en `--partes` "partes" es el número de partes de cada participante, mientras que `Parte` sigue siendo el importe que le toca.
    - `ARCHITECTURE.md`: se describe el campo `reparto` y `partesDelGasto`.
  - Motivo: el usuario lo dejó a nuestra elección y `AGENTS.md` toma esos documentos como fuente del dominio.
  - Afecta a: R13.
