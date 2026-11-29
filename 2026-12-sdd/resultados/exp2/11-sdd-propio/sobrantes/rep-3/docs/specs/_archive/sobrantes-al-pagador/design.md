# Diseño: Céntimos sobrantes al pagador

## Arquitectura

- `src/dominio/gasto.ts`: cambia `repartirIgual`. Sigue siendo una función pura del dominio, sin importar nada de Node ni de otras capas (`ARCHITECTURE.md`).
- `src/ordenes/gasto-anotar.ts`: único llamador actual de `repartirIgual`; pasa el pagador del gasto. No cambia el texto de sus mensajes.
- `src/almacen.ts`: no cambia.
- `docs/domain-model.md`: se reescribe la regla 4.

## Librerías

No se añade ninguna. Solo TypeScript y la biblioteca estándar de Node (`AGENTS.md`).

## Datos

Sin cambios en el formato de los ficheros. Las partes no se guardan y se recalculan con `repartirIgual` (`ARCHITECTURE.md`, sección Datos), así que los gastos ya anotados pasan a usar la regla nueva sin migración (R5).

## Seguridad y restricciones

- Todo el cálculo sigue en céntimos enteros (regla 1).
- Las partes suman exactamente el importe (regla 5) y, como siempre sobran menos céntimos que participantes, nadie recibe más de un céntimo de más.
- El pagador puede no estar entre los participantes (caso límite del modelo de dominio): entonces no tiene parte.

## Decisiones de implementación

- D1. La firma pasa a `repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]`, con `pagador` obligatorio. — Motivo: el reparto depende ahora del pagador y todo gasto tiene uno (`Gasto.pagador`). — Afecta a: R1, R2, R3
- D2. Algoritmo: `base = floor(importe / n)` y `sobrantes = importe % n`. Si `sobrantes > 0` y el pagador está entre los participantes, su parte recibe un céntimo y quedan `sobrantes - 1`. Los que quedan se dan de uno en uno a los demás participantes (sin el pagador si ya recibió el suyo) en el orden de `compararNombres`. — Motivo: respuestas del usuario (un céntimo al pagador, el resto alfabético entre los demás; sin pagador participante, todo alfabético). — Afecta a: R1, R2, R3, R4
- D3. Para saber si el pagador participa se compara con `claveDeNombre`, igual que `compararNombres` y `buscarMiembro`. — Motivo: misma noción de "mismo nombre" que la regla 3. — Afecta a: R1, R3
- D4. Las partes se siguen devolviendo ordenadas por `compararNombres`, con los nombres tal como se reciben. — Motivo: la salida de `gasto anotar` enumera las partes en ese orden y no debe cambiar su formato. — Afecta a: R1, R2, R3
- D5. Se actualizan los tests existentes que fijan la regla antigua (`tests/gasto.test.ts` y los escenarios 1 y 2 de `tests/gasto-anotar.test.ts`) con los valores nuevos, y se añaden los escenarios que faltan. — Motivo: petición del usuario y `AGENTS.md` (las reglas se prueban con tests; la CLI, a través de `ejecutar`). — Afecta a: R1, R2, R3, R4, R5
- D6. Se reescribe la regla 4 de `docs/domain-model.md`. El ejemplo de "Important Scenarios" (paga Ana, que es la primera por orden alfabético) y la regla 13 siguen siendo válidos y no se tocan. — Motivo: petición del usuario. — Afecta a: R6
