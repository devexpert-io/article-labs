Status: resolved

# 03: El menor número de pagos de verdad

**Qué construir:** que `liquidar` proponga siempre el menor número posible de pagos (regla 10) y, si hay varias formas de lograrlo, siempre la misma (regla 14). Los miembros con saldo distinto de cero se parten en el mayor número posible de subgrupos cuyos saldos suman cero, probando combinaciones. Un subgrupo de k miembros necesita k − 1 pagos. No hay límite de tamaño ni cálculo aproximado. Ver `.scratch/liquidar/spec.md` y `docs/domain-model.md`.

**Bloqueado por:** 02 (Orden `liquidar` de punta a punta, con un solo subgrupo).

**Status:** resolved

- [x] **Elección del subgrupo (regla 14).** Entre las particiones mínimas, se elige el subgrupo del primer miembro en orden alfabético que sea menor comparando sus miembros uno a uno en ese orden. Después se repite con los que quedan.
- [x] **Dentro de cada subgrupo.** Se reparten los pagos como en el ticket 02. Las líneas siguen saliendo en el orden de la regla 15.
- [x] **El mínimo frente al voraz (CLI).** Con Ana, Bea, Carlos, Dani y Eva, Ana paga 6,00 € con participantes Bea y Carlos, y Dani paga 5,00 € con participante Eva. La salida tiene 3 pagos: `Eva paga 5,00 € a Dani`, `Bea paga 3,00 € a Ana` y `Carlos paga 3,00 € a Ana`.
- [x] **Regla 14 (CLI).** Con Ana, Bea, Carlos y Dani, Ana paga 5,00 € con participante Dani y Bea paga 5,00 € con participante Carlos. La salida es `Carlos paga 5,00 € a Ana` y `Dani paga 5,00 € a Bea`.
- [x] **Mínimo frente a fuerza bruta (dominio).** Para muchos conjuntos pequeños de saldos que suman cero, el número de pagos propuestos coincide con el de una búsqueda por fuerza bruta en el test, y los pagos dejan todos los saldos a cero.
- [x] **Saldos a cero (dominio).** Si todos los saldos son cero, la liquidación es una lista vacía.
- [x] **Liquidar y pagar (dominio).** Se convierten los pagos propuestos en pagos y se recalculan los saldos. Todos quedan a cero y una liquidación nueva sale vacía.
- [x] **Sin regresiones.** Los escenarios del ticket 02 siguen pasando. `pnpm typecheck` y `pnpm test` pasan.

## Answer

`partirEnSubgrupos` (`src/dominio/liquidacion.ts`) ordena por nombre a los miembros con saldo distinto de cero y hace programación dinámica sobre subconjuntos: para cada subconjunto calcula su suma y el mayor número de subgrupos que suman cero en que se puede partir. Después reconstruye la partición con la regla 14: entre los subconjuntos de los que quedan que tienen al primer miembro, suman cero y dejan una partición máxima, elige el menor comparando sus miembros uno a uno. Tests: escenarios CLI "mínimo frente al voraz" y "regla 14" en `tests/liquidar.test.ts`; comparación con fuerza bruta (400 conjuntos), saldos a cero y liquidar y pagar en `tests/liquidacion.test.ts`.
