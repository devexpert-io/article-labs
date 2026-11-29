Status: resolved

# 03: Liquidación con el mínimo exacto de pagos propuestos

**What to build:** la liquidación propone siempre el menor número posible de pagos (regla 10), no solo una lista corta. Por ejemplo, con saldos +5,00 €, +5,00 €, −5,00 € y −5,00 € salen 2 pagos propuestos, nunca 3. El formato y el orden de las líneas no cambian respecto al 02.

**Blocked by:** 02 (`liquidar` de principio a fin, con saldos y orden de salida).

**Status:** resolved

Especificación: `.scratch/liquidar/spec.md` (sección de algoritmo en Implementation Decisions).

- [ ] La función de liquidación parte los miembros con saldo distinto de cero en el mayor número posible de subgrupos disjuntos que suman cero, probando combinaciones (por ejemplo, programación dinámica sobre subconjuntos), sin límite de tamaño ni aproximación voraz de reserva.
- [ ] Dentro de cada subgrupo, el que más debe paga al que más le deben hasta dejarlo a cero; los empates se deshacen por la regla 13.
- [ ] El resultado es determinista: mismos saldos, mismos pagos propuestos.
- [ ] Escenario 2 de la especificación a través de `ejecutar`: 2 pagos propuestos.
- [ ] Prueba de propiedad sobre la función pura con muchos saldos pequeños generados: los pagos dejan todo a cero, cada uno es mayor que cero y va entre miembros distintos, vienen ordenados por la regla 14, y una búsqueda por fuerza bruta no encuentra ninguna lista válida más corta.
- [ ] Los tests del 02 siguen pasando sin cambios.
- [ ] `pnpm typecheck` y `pnpm test` en verde.
