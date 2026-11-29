# 03: Saldos calculados con los gastos

**What to build:** `saldos` calcula el saldo real de cada miembro a partir de los gastos del grupo: lo que ha pagado menos sus partes (regla 8, todavía sin pagos). Las líneas van de mayor a menor saldo, con `+` en los positivos y `-` en los negativos. El cálculo es una función pura del dominio que devuelve los saldos ya ordenados. Cuando existan los pagos, entrarán en esa misma función. Spec: `.scratch/saldos/spec.md`.

**Blocked by:** 02 (`saldos` de punta a punta para un grupo sin gastos)

**Status:** resolved

- [x] Cena de 10,00 € que paga Ana entre Ana, Bea y Carlos: la salida es exactamente esta:
  ```
  Ana     +6,66 €
  Bea     -3,33 €
  Carlos  -3,33 €
  ```
- [x] Taxi de 20,00 € que paga Bea solo entre Bea y Carlos: el saldo de Ana no cambia.
- [x] Un pagador que no está entre los participantes suma todo el importe a su favor.
- [x] Un gasto cuyo único participante es el propio pagador no cambia ningún saldo.
- [x] Las líneas van de mayor a menor saldo. Si dos miembros tienen el mismo saldo, van por orden alfabético según la regla 13.
- [x] Los positivos llevan `+`, los negativos `-` y el cero sale como `0,00 €`, sin signo.
- [x] Los céntimos sobrantes cuentan igual que en `gasto anotar` (regla 4), así que cada parte cuadra con las que se mostraron al anotar.
- [x] Tests de dominio de la función de saldos:
  - Con varios gastos y repartos que dejan céntimos sobrantes, los saldos suman cero (regla 9).
  - El orden y el desempate son correctos.
- [x] Los tests de la orden pasan por `ejecutar`, con una carpeta temporal en `CUENTAS_DIR`, y anotan los gastos con `gasto anotar`.
- [x] La función de saldos no importa nada de Node ni de otras capas.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

Resuelto en la rama de integración `saldos` (punta 899f8e8).
