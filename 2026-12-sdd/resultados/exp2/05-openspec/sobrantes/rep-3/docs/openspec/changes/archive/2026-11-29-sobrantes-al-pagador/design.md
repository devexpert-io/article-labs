# Design

## Context

`repartirIgual(importeCentimos, participantes)` (`src/dominio/gasto.ts`) ordena los participantes con `compararNombres` y reparte los `importe % n` sobrantes a los primeros de esa lista. No sabe quién paga. Solo lo usa `src/ordenes/gasto-anotar.ts` para redactar la salida. Las partes no se guardan, así que cualquier lectura futura (saldos, liquidación) las recalculará con la misma función (`ARCHITECTURE.md`, sección Datos).

Las reglas que se buscan están en `specs/reparto-de-gastos/spec.md`.

## Goals / Non-Goals

**Goals:**
- Un único punto de verdad para el reparto: la función pura del dominio, que ahora recibe también al pagador.
- Mantener las garantías existentes: suma exacta, diferencia máxima de un céntimo y salida ordenada alfabéticamente.

**Non-Goals:**
- No cambiar el formato del fichero del grupo ni guardar las partes.
- No añadir opciones a la CLI para elegir otra política de sobrantes.

## Decisions

1. **Firma `repartirIgual(importeCentimos, participantes, pagador)`.** El pagador es un parámetro obligatorio, no opcional. Así ninguna llamada se olvida de él y el compilador señala todas las que hay que cambiar. Alternativa descartada: pasar el `Gasto` entero. Acoplaría el reparto a la estructura guardada y complicaría los tests de la función.
2. **Algoritmo.** `base = floor(importe / n)` y `sobrantes = importe % n`. Si `sobrantes > 0` y el pagador está entre los participantes (comparando con `claveDeNombre`, como el resto del dominio), el pagador recibe `+1` y quedan `sobrantes - 1`. Esos se reparten de uno en uno entre los demás participantes por orden de `compararNombres`. Si el pagador no participa, todos los sobrantes van por orden alfabético, como ahora. Como `sobrantes < n`, nadie recibe más de un céntimo de más.
3. **Orden de la salida.** La función sigue devolviendo las partes ordenadas por `compararNombres`, sea cual sea el pagador. La salida de `gasto anotar` y sus tests no dependen de quién paga para el orden.
4. **Comparación del pagador.** `anotarGasto` ya resuelve el pagador y los participantes a los nombres guardados del grupo, así que bastaría con comparar por igualdad exacta. Aun así, se compara con `claveDeNombre` para que la función pura sea robusta si recibe nombres sin resolver (por ejemplo, desde ficheros editados a mano que `leerGrupo` ya valida).

## Risks / Trade-offs

- [Gastos anotados antes del cambio se recalculan con la regla nueva] → Es aceptable: las partes nunca se guardaron y todavía no hay saldos ni liquidación que muestren cifras antiguas. Se documenta en la regla 4.
- [Tests y documentación con el ejemplo "3,34 € para Ana" aunque pague Carlos] → Se actualizan en la misma tarea que la función (escenarios 1 y 2 de `tests/gasto-anotar.test.ts`, regla 4 y escenarios de `docs/domain-model.md`).
