# Propuesta: los céntimos sobrantes empiezan por el pagador

## Why

Ahora, cuando un gasto no se divide exacto, los céntimos sobrantes van por orden alfabético (regla 4 de `docs/domain-model.md`). Así, un participante que no ha pagado puede acabar asumiendo el redondeo de un gasto que adelantó otro. El pagador es quien ha adelantado el dinero, así que lo justo es que el primer céntimo sobrante sea para él.

## What Changes

- **BREAKING** (de comportamiento): si el pagador está entre los participantes y sobran céntimos, el pagador se lleva **un** céntimo sobrante. Los demás sobrantes se reparten de uno en uno, por orden alfabético, entre el resto de participantes.
- Si el pagador no está entre los participantes, no tiene parte y no recibe nada. Los sobrantes se reparten por orden alfabético, como hasta ahora.
- Nadie recibe más de un céntimo de más, y las partes siguen sumando exactamente el importe.
- El orden alfabético sigue sin distinguir mayúsculas ni tildes (regla 13). Las partes se siguen mostrando por orden alfabético.
- Cambia la salida de `gasto anotar` cuando el pagador participa y no es el primero por orden alfabético. Ejemplo: Carlos paga 10,00 € entre Ana, Bea y Carlos y le tocan 3,34 €, cuando antes le tocaban a Ana.
- Se actualizan la regla 4, el ejemplo y los escenarios de `docs/domain-model.md`.

## Capabilities

### New Capabilities

- `reparto-de-gastos`: cómo se reparte el importe de un gasto en partes entre sus participantes y a quién van los céntimos sobrantes.

### Modified Capabilities

Ninguna. No existen specs previas en `openspec/specs/`.

## Impact

- `src/dominio/gasto.ts`: `repartirIgual` necesita saber quién es el pagador.
- `src/ordenes/gasto-anotar.ts`: le pasa el pagador al reparto.
- Tests: `tests/gasto.test.ts` y `tests/gasto-anotar.test.ts` (escenarios 1 y 2).
- Documentación: `docs/domain-model.md` (regla 4, ejemplo de la regla 4 y escenarios importantes). `CONTEXT.md` solo si hace falta precisar "Céntimos sobrantes".
- Datos: el formato del fichero no cambia, porque las partes no se guardan. Los gastos ya anotados se recalculan con la regla nueva.
