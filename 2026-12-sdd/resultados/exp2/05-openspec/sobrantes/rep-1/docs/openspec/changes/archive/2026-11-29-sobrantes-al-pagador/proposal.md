# Proposal

## Why

Hoy los céntimos sobrantes de un reparto a partes iguales se dan por orden alfabético (regla 4 de `docs/domain-model.md`), así que el céntimo de más puede acabar en un participante que no ha adelantado nada. El pagador es quien ha puesto el dinero, y es más justo que el primer céntimo sobrante sea suyo: así nadie que no haya pagado debe un céntimo más que los demás por culpa del redondeo, salvo cuando sobran varios.

## What Changes

- Si el pagador está entre los participantes y sobra al menos un céntimo, el pagador se lleva **un** céntimo de más (solo uno).
- Los demás céntimos sobrantes van de uno en uno, por orden alfabético (sin distinguir mayúsculas ni tildes, regla 13), entre el resto de participantes, sin contar al pagador.
- Si el pagador no participa en el gasto, no tiene parte y no recibe nada: los sobrantes se reparten por orden alfabético entre los participantes, como hasta ahora.
- Se mantiene que nadie recibe más de un céntimo de más y que las partes suman exactamente el importe.
- El mensaje de `gasto anotar` sigue mostrando las partes por orden alfabético, con las cantidades nuevas.
- **BREAKING** (de comportamiento): las partes no se guardan, se recalculan. Los gastos ya anotados mostrarán el reparto nuevo cada vez que se recalculen (hoy, solo los saldos y listados futuros; ningún fichero cambia).

## Capabilities

### New Capabilities
- `reparto-de-gastos`: cómo se reparte el importe de un gasto en partes iguales entre sus participantes, incluido a quién van los céntimos sobrantes.

### Modified Capabilities
<!-- No hay specs previas en openspec/specs/. -->

## Impact

- `src/dominio/gasto.ts`: `repartirIgual` necesita conocer el pagador.
- `src/ordenes/gasto-anotar.ts`: pasa el pagador al calcular las partes del mensaje.
- Tests: `tests/gasto.test.ts` y `tests/gasto-anotar.test.ts` (escenarios 1 y 2 cambian de resultado).
- Documentación: regla 4, regla 13 y los escenarios de `docs/domain-model.md`; la nota de `ARCHITECTURE.md` sobre `repartirIgual` si cambia su firma.
- Sin cambios en el formato de los ficheros JSON ni en la CLI (órdenes y opciones).
