# Design

## Context

`repartirIgual(importeCentimos, participantes)` en `src/dominio/gasto.ts` ordena a los participantes con `compararNombres` y da un céntimo de más a los `importe % n` primeros. No conoce al pagador. La usa `src/ordenes/gasto-anotar.ts` para el mensaje, y las partes nunca se guardan (`ARCHITECTURE.md`, Datos). El comportamiento esperado está en `specs/reparto-de-gastos/spec.md`; el motivo, en proposal.md.

## Goals / Non-Goals

**Goals:**
- Que el reparto dependa del pagador sin perder que sea una función pura y determinista.
- Mantener el orden alfabético de las partes devueltas, del que depende el mensaje de la CLI.

**Non-Goals:**
- Repartos que no sean a partes iguales (porcentajes, importes fijos).
- Guardar las partes en el fichero o migrar gastos ya anotados.

## Decisions

- **Firma `repartirIgual(importeCentimos, participantes, pagador)`.** Se añade el pagador como tercer parámetro obligatorio en lugar de pasar el `Gasto` entero: la función sigue sirviendo para un importe suelto y los tests quedan legibles. Alternativa descartada: parámetro opcional, porque permitiría olvidarlo y volver al reparto antiguo sin que el compilador avise.
- **Algoritmo.** `base = floor(importe / n)`, `sobrantes = importe % n`. Si `sobrantes > 0` y algún participante tiene la misma `claveDeNombre` que el pagador, ese participante recibe `+1` y `sobrantes` baja en uno. Los sobrantes que quedan se dan de uno en uno al resto de participantes en orden alfabético (`compararNombres`), saltando al pagador. Como `sobrantes < n`, quedan como mucho `n − 1` céntimos para `n − 1` participantes: nadie recibe más de uno.
- **Comparar el pagador por clave.** `anotarGasto` ya guarda pagador y participantes con el nombre del grupo, pero se compara con `claveDeNombre` por coherencia con la regla 3 y para no depender de esa normalización.
- **Salida en orden alfabético.** Las partes se devuelven ordenadas igual que ahora; solo cambian las cantidades.

## Risks / Trade-offs

- [Los gastos ya anotados cambian de reparto al recalcularse] → Es lo esperado (las partes no se guardan) y hoy solo se ven en el mensaje de anotar. Se documenta en la regla 4.
- [Documentación y tests con el ejemplo antiguo] → Se actualizan en el mismo grupo de tareas que el código: regla 4, regla 13, escenarios de `docs/domain-model.md` y escenarios 1 y 2 de `tests/gasto-anotar.test.ts`.
