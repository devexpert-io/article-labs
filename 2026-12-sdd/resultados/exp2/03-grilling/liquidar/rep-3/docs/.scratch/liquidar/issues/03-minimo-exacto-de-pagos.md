Status: resolved

# 03: Liquidación con el mínimo exacto de pagos

**What to build:** La liquidación cumple la regla 10 al pie de la letra: siempre propone el menor número posible de pagos. Antes de emparejar, se quedan los miembros con saldo distinto de cero en orden alfabético y se busca el mayor número de subgrupos disjuntos cuyos saldos suman cero, con programación dinámica sobre subconjuntos. Dentro de cada subgrupo se empareja como en el ticket 02, así que cada subgrupo de k miembros da k − 1 pagos. No hay límite de tamaño ni algoritmo aproximado de respaldo (ADR `docs/adr/0001-liquidacion-exacta.md`). El formato, el orden de las líneas y los mensajes de la orden no cambian. Spec: `.scratch/liquidar/spec.md`.

**Blocked by:** 02 (Orden `liquidar` de punta a punta, con emparejamiento voraz)

**Status:** resolved

- [x] Con saldos −6, −4, +4, +3 y +3, la liquidación propone 3 pagos, no 4. Se prueba sobre la función de liquidación y a través de `ejecutar`, con gastos que produzcan esos saldos.
- [x] Con muchos grupos pequeños de saldos aleatorios que suman cero, el número de pagos coincide con el mínimo calculado por fuerza bruta en el test, de forma independiente a la implementación. Además, los saldos quedan a cero al aplicar los pagos.
- [x] Las reglas 14 y 15 y el determinismo siguen cumpliéndose, y los tests del ticket 02 pasan sin cambios.
- [x] Un grupo de 15 miembros con saldo distinto de cero se liquida al instante.
- [x] `pnpm typecheck` y `pnpm test` pasan.

## Comments

- liquidar-03: `dividirEnSubgrupos` (`src/dominio/liquidacion.ts`) hace programación dinámica sobre subconjuntos, O(n·2ⁿ): `maximos[s]` es el mayor número de subgrupos que suman cero quitando miembros de uno en uno, y la cadena se reconstruye quitando siempre el primer miembro posible por orden alfabético (determinista). Sin límite de tamaño en el código; en la práctica la memoria (2ⁿ) y las máscaras de 32 bits lo acotan muy por encima de los grupos reales. Tests: el caso −6, −4, +4, +3, +3 en `liquidar` y por `ejecutar`, comparación con un mínimo por fuerza bruta (particiones de los miembros con saldo) en 800 grupos aleatorios, y 15 miembros en menos de 1 s. Los tests del ticket 02 no se han tocado.
