# Proposal

## Why

Hoy los céntimos sobrantes de un gasto se reparten por orden alfabético entre los participantes. Por eso un participante que no ha adelantado nada puede acabar pagando un céntimo de más por llamarse "Ana". El pagador es quien ha adelantado el dinero, así que el primer céntimo sobrante le toca a él.

## What Changes

- **BREAKING** (resultado visible): si el pagador está entre los participantes y sobran céntimos, el pagador se lleva uno. Los que sigan sobrando van de uno en uno, por orden alfabético, entre el resto de participantes.
- Si el pagador no participa, los sobrantes se siguen repartiendo de uno en uno entre los participantes por orden alfabético, como hasta ahora.
- Nadie recibe más de un céntimo de más y las partes siguen sumando exactamente el importe.
- Las partes se recalculan al leerse y no se guardan. Por eso los gastos ya anotados también se reparten con la regla nueva, sin migrar datos.
- Cambia la salida de `gasto anotar` cuando sobran céntimos y el pagador participa. Por ejemplo, 10,00 € que paga Carlos entre Ana, Bea y Carlos dan Ana 3,33 €, Bea 3,33 € y Carlos 3,34 €.
- Se actualizan las reglas 4 y 13 y el escenario de la cena en `docs/domain-model.md`.

## Capabilities

### New Capabilities

- `reparto-de-gastos`: cómo se reparte el importe de un gasto entre sus participantes: partes iguales en céntimos, a quién van los céntimos sobrantes y en qué orden, y que las partes suman el importe.

### Modified Capabilities

Ninguna. Todavía no hay specs en `openspec/specs/`.

## Impact

- `src/dominio/gasto.ts`: `repartirIgual` necesita saber quién es el pagador.
- `src/ordenes/gasto-anotar.ts`: le pasa el pagador a `repartirIgual`.
- Tests: `tests/gasto.test.ts` y `tests/gasto-anotar.test.ts`. Hay que cambiar los escenarios que esperaban el céntimo para Ana.
- `docs/domain-model.md`: reglas 4 y 13, y los escenarios importantes.
- No cambia el formato de los ficheros JSON ni hay dependencias nuevas.
