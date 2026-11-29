# Build Brief: céntimos sobrantes al pagador

Feature `sobrantes-al-pagador` de `feature_list.json`. Las reglas están en `docs/domain-model.md` (reglas 4 y 14); aquí solo va el porqué y el alcance.

## Problema

Cuando un importe no se divide exacto, los céntimos sobrantes van hoy por orden alfabético. Puede tocarle pagar un céntimo de más a un participante que no ha adelantado nada, mientras que el pagador, que sí ha puesto el dinero, se queda con la parte justa.

## Situación actual

`repartirIgual` (`src/dominio/gasto.ts`) ordena a los participantes y da un céntimo a cada uno de los primeros. No sabe quién es el pagador.

## Usuarios

Los miembros de un grupo que anotan gastos con la CLI. No hay roles ni permisos: el cambio no afecta al acceso.

## Objetivos

- Si el pagador participa en el gasto y sobran céntimos, se lleva uno. Los demás van de uno en uno, por orden alfabético, al resto de participantes.
- Si el pagador no participa, no se lleva nada y los sobrantes siguen yendo por orden alfabético entre los participantes, como hasta ahora.
- Nadie recibe más de un céntimo de más.
- Las partes siguen sumando exactamente el importe (regla 5) y los saldos siguen sumando cero (regla 9).

## Fuera de alcance

- Cambiar el formato de los ficheros del grupo o guardar las partes.
- Mantener la regla antigua para los gastos ya anotados: la regla nueva vale para todos (regla 14).
- Cambiar el formato de la salida de `gasto anotar`: las partes se siguen listando por orden alfabético, solo cambian los importes.
- Otros modos de reparto (porcentajes, partes desiguales) o elegir quién se lleva los sobrantes.

## Alcance

- Regla de dominio: `repartirIgual` necesita saber quién es el pagador.
- Todos los sitios donde se calculan partes (de momento, la salida de `gasto anotar`) usan la regla nueva.
- Tests: actualizar los que suponen la regla antigua (`tests/gasto.test.ts` y los escenarios 1 y 2 de `tests/gasto-anotar.test.ts`) y añadir casos para:
  - el pagador participa y no es el primero por orden alfabético;
  - sobran varios céntimos: el pagador se lleva uno y el resto va por orden alfabético a los demás, sin repetir (10,02 € que paga Dani entre Ángel, Bea, Carlos y Dani);
  - el pagador no participa y los sobrantes van por orden alfabético;
  - el importe se divide exacto y no hay sobrantes;
  - un gasto que ya estaba en el fichero sale con las partes nuevas.

## Validación

- Los ejemplos de la regla 4 y el escenario "Cena de 10,00 € que paga Carlos" de `docs/domain-model.md` pasan como tests.
- A mano, con `CUENTAS_DIR` en una carpeta temporal: `pnpm cuentas gasto anotar ... --pagador Carlos` muestra a Carlos con el céntimo que sobra.

## Criterios de éxito

Las cuatro situaciones (pagador que participa, pagador que no participa, varios sobrantes, división exacta) están cubiertas por tests y pasan `pnpm typecheck` y `pnpm test`.

## Base de calidad del código

- Lint: ninguno de momento. El proyecto no tiene linter configurado y esta feature no lo necesita.
- Comprobación de formato: ninguna de momento, por el mismo motivo.
- Tipos: `pnpm typecheck` (`tsc --noEmit`, TypeScript estricto).
- Tests: `pnpm test` (vitest).
- Quién lo exige: la `verification` de la feature en `feature_list.json`. No hay CI ni pre-commit.
