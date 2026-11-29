# Diseño: Céntimos sobrantes al pagador

## Arquitectura

- `src/dominio/gasto.ts`: `repartirIgual` recibe también el pagador y aplica la regla nueva. Sigue siendo una función pura, sin importar módulos de Node ni otras capas.
- `src/ordenes/gasto-anotar.ts`: pasa `gasto.pagador` a `repartirIgual`. No contiene reglas de dominio y el formato del mensaje no cambia.
- No se crean módulos ni órdenes nuevas.

## Librerías

No se añade ninguna librería.

## Datos

No cambia el formato de los ficheros JSON. Las partes no se guardan y se recalculan siempre con `repartirIgual` (`ARCHITECTURE.md`), así que los gastos anotados antes del cambio usan automáticamente la regla nueva. No hace falta migración.

## Seguridad y restricciones

- Todo en céntimos enteros (regla 1): base = `Math.floor(importe / n)` y sobrantes = `importe % n`, como ahora.
- Siempre sobran menos céntimos que participantes, así que cada participante recibe como mucho un céntimo de más.
- El orden alfabético usa `compararNombres` (regla 13).

## Decisiones de implementación

- D1. La firma pasa a ser `repartirIgual(importeCentimos: number, participantes: readonly string[], pagador: string): Parte[]`. El pagador es obligatorio. — Motivo: la regla depende del pagador y el único llamador (`gasto-anotar.ts`) siempre lo tiene. — Afecta a: R1, R2, R3, R5
- D2. El pagador cuenta como participante si alguno de los participantes tiene la misma `claveDeNombre`. — Motivo: así es como se comparan los nombres (regla 3). — Afecta a: R1, R3
- D3. Algoritmo: se ordenan los participantes con `compararNombres`. Si sobran céntimos y el pagador participa, el pagador recibe uno y los que quedan (sobrantes − 1) se dan de uno en uno a los demás participantes en ese orden, saltando al pagador. Si el pagador no participa, los sobrantes se dan de uno en uno en ese orden a todos. — Motivo: respuestas del usuario a las preguntas 1 y 2. — Afecta a: R1, R2, R3, R4
- D4. `repartirIgual` sigue devolviendo las partes por orden alfabético, y la salida de `gasto anotar` las lista en ese orden. — Motivo: el usuario lo dejó a mi criterio; así el formato de salida no cambia y solo cambian los importes. — Afecta a: R1, R2, R3
- D5. Se actualizan los tests que prueban la regla 4: los casos de `repartirIgual` en `tests/gasto.test.ts` y los escenarios 1 y 2 de `tests/gasto-anotar.test.ts`, cuyas salidas cambian. — Motivo: petición del usuario. — Afecta a: R1, R2, R4
- D6. Solo se reescribe la regla 4 de `docs/domain-model.md` (y el comentario de `repartirIgual`). La regla 13, el escenario de la cena que paga Ana y los casos límite siguen siendo correctos con la regla nueva y no se tocan. — Motivo: petición del usuario de cambiar la regla 4. — Afecta a: R6
