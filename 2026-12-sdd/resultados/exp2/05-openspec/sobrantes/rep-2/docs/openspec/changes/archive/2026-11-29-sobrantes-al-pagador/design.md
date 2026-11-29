# Design

## Context

`repartirIgual(importeCentimos, participantes)` en `src/dominio/gasto.ts` ordena los participantes con `compararNombres` y da un céntimo más a los `importe % n` primeros. Solo la usa `src/ordenes/gasto-anotar.ts` para redactar la salida. Las partes no se guardan en el JSON (ver `ARCHITECTURE.md`, Datos), así que cualquier lector futuro (saldos, liquidación) tendrá que llamar a la misma función. El motivo del cambio está en proposal.md (Why) y los casos en `specs/reparto-de-gastos/spec.md`.

## Goals / Non-Goals

**Goals:**
- Una sola función pura con la regla, de la que salgan las partes para cualquier gasto, anotado antes o después del cambio.

**Non-Goals:**
- Guardar las partes en el fichero o versionar la regla de reparto.
- Repartos que no sean a partes iguales (por porcentajes o importes fijos).

## Decisions

1. **`repartirIgual` recibe el pagador como tercer parámetro obligatorio**: `repartirIgual(importeCentimos, participantes, pagador)`. Un parámetro obligatorio obliga a revisar en tiempo de compilación cada sitio que la llama, para que ninguno se quede con la regla vieja sin que se note. Alternativa descartada: pasar el `Gasto` entero. Acopla la función al tipo guardado y cuesta más probarla con datos sueltos.

2. **Algoritmo**: `base = floor(importe / n)` y `sobrantes = importe % n`. Si `sobrantes > 0` y el pagador está entre los participantes, el pagador recibe `base + 1` y quedan `sobrantes - 1`, que se dan por orden alfabético a los demás participantes, saltándose al pagador. Si no participa, se dan por orden alfabético a todos los participantes, como ahora. Como `sobrantes < n`, a cada participante le toca como mucho un céntimo de más y se mantiene ese caso límite.

3. **Comparación de miembros**: el pagador ya viene resuelto al nombre guardado del grupo (`buscarMiembro`) y los participantes también. Aun así se compara con `claveDeNombre`, igual que en el resto del dominio, para no depender de que el nombre esté escrito exactamente igual.

4. **La salida sigue en orden alfabético**: `repartirIgual` sigue devolviendo las partes ordenadas con `compararNombres`, así que el formato de `gasto anotar` no cambia. Solo cambian las cifras.

5. **Documentación**: la regla 4 de `docs/domain-model.md` se reescribe con la regla nueva y un ejemplo con el pagador. La regla 13 sigue valiendo para el orden de los demás participantes. El escenario de la cena que paga Ana no cambia de cifras, porque Ana es pagadora y además la primera por orden alfabético. Se añade un ejemplo en el que paga otro participante. El caso límite "nadie recibe más de un céntimo de más" se mantiene. `CONTEXT.md` ("Céntimos sobrantes") no necesita cambios.

## Risks / Trade-offs

- [Los gastos ya anotados muestran partes distintas de las que vio el usuario al anotarlos] → Es lo que se ha decidido (ver la spec). Hoy no hay ninguna orden que vuelva a mostrar las partes, así que el efecto se notará cuando lleguen los saldos.
- [Tests que fijan la regla vieja] → Se actualizan los escenarios de `tests/gasto.test.ts` y `tests/gasto-anotar.test.ts` que esperaban el céntimo para Ana. Se mantiene la prueba exhaustiva de suma y diferencia ≤ 1, ahora variando también el pagador.

## Migration Plan

No hay migración de datos: el formato JSON no cambia y las partes se recalculan. Para volver atrás basta con revertir el commit.
